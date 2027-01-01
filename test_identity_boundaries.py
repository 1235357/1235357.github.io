"""Structural and rendered-output contracts for the Internship vs. GitHub Organization Project boundary."""
from __future__ import annotations

from html.parser import HTMLParser
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import build
from publish_resume import compose
from visual_resume import (
    BACKGROUND_ENTRIES,
    BackgroundEntry,
    partition_background_entries,
)

ROOT = Path(__file__).resolve().parent

FORBIDDEN_IN_EMPLOYMENT = (
    'Spartina Studio',
    'Agent Continue',
    'Heterogeneous Systems',
    'WeFlow-Harness',
    'Universal Email MCP',
    'Spartina-Technology',
    'Spartina Technology',
    'spartina',
)


class _GroupExtractor(HTMLParser):
    """Extract raw inner HTML, plain text, and entry elements of elements with data-background-group."""

    def __init__(self, html: str) -> None:
        super().__init__()
        self.groups: dict[str, dict[str, object]] = {}
        self._active_group: str | None = None
        self._depth = 0
        self._buf: list[str] = []
        self._entry_kinds: list[str] = []
        self._exp_rows: int = 0
        self._hrefs: list[str] = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if self._active_group is None:
            group = attr_map.get('data-background-group')
            if group is not None:
                self._active_group = group
                self._depth = 1
                self._buf = []
                self._entry_kinds = []
                self._exp_rows = 0
                self._hrefs = []
            return
        if tag not in {'br', 'img', 'hr', 'input', 'meta', 'link'}:
            self._depth += 1
        if 'data-entry-kind' in attr_map and attr_map['data-entry-kind']:
            self._entry_kinds.append(attr_map['data-entry-kind'])
        classes = (attr_map.get('class') or '').split()
        if 'exp-row' in classes:
            self._exp_rows += 1
        if tag == 'a' and attr_map.get('href'):
            self._hrefs.append(attr_map['href'])

    def handle_endtag(self, tag: str) -> None:
        if self._active_group is None:
            return
        if tag not in {'br', 'img', 'hr', 'input', 'meta', 'link'}:
            self._depth -= 1
            if self._depth == 0:
                self.groups[self._active_group] = {
                    'text': ' '.join(''.join(self._buf).split()),
                    'entry_kinds': list(self._entry_kinds),
                    'exp_rows': self._exp_rows,
                    'hrefs': list(self._hrefs),
                }
                self._active_group = None

    def handle_data(self, data: str) -> None:
        if self._active_group is not None:
            self._buf.append(data)


def _extract_availability_role(html: str) -> str:
    match = re.search(r'<p class="availability"><strong>([^<]+)</strong>', html)
    if not match:
        raise AssertionError('Missing <p class="availability"><strong>...</strong> role metadata')
    return match.group(1)


class IdentityBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        temp = TemporaryDirectory(prefix='.dist-stage-identity-', dir=build.ROOT)
        cls.addClassCleanup(temp.cleanup)
        cls.stage = Path(temp.name)

        def laboratory_fixture(root: Path, output: Path, **kwargs) -> None:
            lab = output / 'browser-rag'
            lab.mkdir()
            for name in ('inspector', 'notebook', 'systems-lab'):
                source = root / 'browser-rag' / (name + '.html')
                (lab / source.name).write_bytes(source.read_bytes())

        with patch.object(build, 'copy_browser_assets', laboratory_fixture):
            build.render_site(build.ROOT, cls.stage, public_release=True)
        compose(build.ROOT, cls.stage, build.guard_path)

    def _roots_to_check(self) -> list[tuple[str, Path]]:
        roots = [('staged', self.stage)]
        dist_dir = ROOT / 'dist'
        if (dist_dir / 'index.html').is_file() and (dist_dir / 'projects' / 'spartina-studio.html').is_file():
            roots.append(('dist', dist_dir))
        return roots

    def test_typed_background_domain_model_rejects_boundary_violations(self) -> None:
        internship_edu, org_projects = partition_background_entries(BACKGROUND_ENTRIES)
        self.assertEqual([e.id for e in internship_edu], ['artisk-agent-product', 'education'])
        self.assertEqual([e.kind for e in internship_edu], ['internship', 'education'])
        self.assertEqual([e.id for e in org_projects], ['agent-continue', 'spartina-studio', 'heterogeneous-systems'])
        self.assertTrue(all(e.kind == 'org_project' for e in org_projects))

        with self.assertRaises(ValueError):
            partition_background_entries((
                BackgroundEntry(
                    id='bad-internship',
                    kind='internship',
                    kicker='Spartina Technology · Contributor',
                    title='Spartina Studio',
                    summary='Should never live inside internship-education.',
                ),
            ))

        with self.assertRaises(ValueError):
            partition_background_entries((
                BackgroundEntry(
                    id='missing-org-label',
                    kind='org_project',
                    kicker='Spartina Technology · Contributor',
                    title='Spartina Studio',
                    summary='Must explicitly label GitHub org project.',
                ),
            ))

        with self.assertRaises(ValueError):
            partition_background_entries((
                BackgroundEntry(
                    id='unknown-kind',
                    kind='employment',  # type: ignore[arg-type]
                    kicker='Invalid',
                    title='Invalid',
                    summary='Must reject unknown kinds.',
                ),
            ))

    def test_index_html_separates_internship_education_from_org_projects(self) -> None:
        for label, site_root in self._roots_to_check():
            with self.subTest(target=label):
                html = (site_root / 'index.html').read_text(encoding='utf8')
                extractor = _GroupExtractor(html)
                self.assertIn('internship-education', extractor.groups)
                self.assertIn('org-projects', extractor.groups)

                emp = extractor.groups['internship-education']
                emp_text = str(emp['text'])
                emp_low = emp_text.casefold()
                self.assertIn('Internship & education', emp_text)
                self.assertIn('Artisk Inc.', emp_text)
                self.assertIn('Summer 2026', emp_text)
                self.assertIn('Software Engineering Intern', emp_text)
                self.assertIn('Northwestern University', emp_text)
                self.assertIn('Wenzhou-Kean University', emp_text)
                self.assertEqual(emp['entry_kinds'], ['internship', 'education'])
                self.assertEqual(emp['exp_rows'], 1)
                self.assertEqual(emp['hrefs'], ['projects/artisk-agent-product.html'])
                for forbidden in FORBIDDEN_IN_EMPLOYMENT:
                    self.assertNotIn(
                        forbidden.casefold(),
                        emp_low,
                        f'Forbidden Spartina/org token {forbidden!r} leaked into internship-education ({label})',
                    )

                org = extractor.groups['org-projects']
                org_text = str(org['text'])
                self.assertIn('Open-source & GitHub organization projects', org_text)
                self.assertIn('Spartina-Technology GitHub organization, separate from employment', org_text)
                self.assertIn('Agent Continue', org_text)
                self.assertIn('Spartina Studio', org_text)
                self.assertIn('Heterogeneous Systems', org_text)
                self.assertIn('Running a local model for agents', org_text)
                self.assertIn('PRs #97, #109–#110, commits in #98–#99, open PR #170', org_text)
                self.assertIn('not yet merged', org_text)
                self.assertEqual(org['entry_kinds'], ['org_project', 'org_project', 'org_project'])
                self.assertNotIn('Artisk Inc.', org_text)

    def test_spartina_case_pages_label_github_org_project_and_open_pr_170(self) -> None:
        for label, site_root in self._roots_to_check():
            with self.subTest(target=label):
                studio = (site_root / 'projects' / 'spartina-studio.html').read_text(encoding='utf8')
                studio_role = _extract_availability_role(studio)
                self.assertIn('GitHub organization project', studio_role)
                self.assertNotIn('Intern', studio_role)
                self.assertNotIn('Open-source contributor', studio_role)
                self.assertIn('private repository', studio)
                for obsolete in ('469 DPI · Pass', 'Y 0 → 14%', 'four live Studio'):
                    self.assertNotIn(obsolete, studio)
                self.assertIn('open PR #170', studio)
                self.assertIn('not yet merged', studio)
                self.assertIn('PRs #97, #109–#110', studio)
                self.assertIn('commits in #98–#99', studio)
                self.assertIn('Post #19 EN/ZH', studio)
                self.assertNotIn('Post #18 EN/ZH', studio)
                for craft_token in (
                    'data-ink="screen"', 'data-ink="case"', 'data-ink="shift"',
                    '469 DPI', '48 fps', 'BiRefNet', 'museum films',
                    'Avoid Camera Cutout',
                    '100%',
                    '115%',
                    'Galaxy S25', 'iPhone 16 Pro', '19%', '16%',
                    'data-start="519" data-end="451" data-down="19">Galaxy S25',
                    'data-start="512" data-end="445" data-down="16">iPhone 16 Pro',
                    'Art-to-Product',
                    'Dream Among Lotuses',
                    'Solitude in Snow',
                    'BiRefNet',
                    'EN/ES/ZH',
                ):
                    self.assertIn(craft_token, studio)
                self.assertNotIn('\u2014', studio)

                ac = (site_root / 'projects' / 'agent-continue.html').read_text(encoding='utf8')
                ac_role = _extract_availability_role(ac)
                self.assertIn('GitHub organization project', ac_role)
                self.assertNotIn('Intern', ac_role)

                het = (site_root / 'projects' / 'heterogeneous-systems.html').read_text(encoding='utf8')
                het_role = _extract_availability_role(het)
                self.assertIn('GitHub organization project', het_role)
                self.assertNotIn('At Spartina,', het)
                self.assertNotIn('Intern', het_role)

    def test_portfolio_json_labels_spartina_org_projects_explicitly(self) -> None:
        data = json.loads((ROOT / 'portfolio.json').read_text(encoding='utf8'))
        by_id = {proj['id']: proj for proj in data['projects']}
        for pid in ('agent-continue', 'universal-email-mcp'):
            with self.subTest(project=pid):
                role = by_id[pid]['role']
                self.assertIn('GitHub organization project', role)
                self.assertIn('Spartina-Technology', role)
                self.assertNotIn('\u2014', role)

    def test_agents_md_records_identity_employment_boundary_contract(self) -> None:
        agents_md = (ROOT / 'AGENTS.md').read_text(encoding='utf8')
        self.assertIn('Identity & Employment Boundary Contract', agents_md)
        self.assertIn('Artisk Inc.', agents_md)
        self.assertIn('Spartina-Technology', agents_md)
        self.assertIn('GitHub organization project', agents_md)
        self.assertIn('test_identity_boundaries.py', agents_md)
        self.assertIn('#170', agents_md)


if __name__ == '__main__':
    unittest.main()
