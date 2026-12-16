import unittest
import tempfile
import hashlib
import io
import json
import os
import re
import stat
from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import patch
import xml.etree.ElementTree as ET
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import build


def file_snapshot(root):
    return {str(path.relative_to(root)): independent_fingerprint(path)
            for path in root.rglob('*') if path.is_file()}


def independent_fingerprint(path):
    """Test oracle: stream independently of the build's block size and helpers."""
    digest = hashlib.sha256()
    count = 0
    with path.open('rb') as stream:
        while block := stream.read(65536):
            count += len(block)
            digest.update(block)
    return count, digest.hexdigest()


def write_multiblock_fixture(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('wb') as stream:
        stream.write(bytes(range(256)) * 4096)
        stream.write(bytes(reversed(range(256))) * 4096)
        stream.write(b'non-aligned tail\x00\xff' * 19)
    return independent_fingerprint(path)


def reparse_stat(details):
    values = {name: getattr(details, name) for name in dir(details) if name.startswith('st_')}
    values['st_file_attributes'] = values.get('st_file_attributes', 0) | stat.FILE_ATTRIBUTE_REPARSE_POINT
    return SimpleNamespace(**values)


class BoundedBinaryReader:
    """Fail on full-file or oversized reads while retaining real I/O semantics."""
    def __init__(self, stream):
        self.stream = stream

    def __enter__(self):
        self.stream.__enter__()
        return self

    def __exit__(self, *args):
        return self.stream.__exit__(*args)

    def __getattr__(self, name):
        return getattr(self.stream, name)

    def read(self, size=-1):
        if type(size) is not int or not 0 < size <= 1048576:
            raise AssertionError(f'Binary reads must be bounded: {size}')
        return self.stream.read(size)


@contextmanager
def bounded_binary_reads(selected=lambda path: True):
    real_open = Path.open

    def open_bounded(path, mode='r', *args, **kwargs):
        stream = real_open(path, mode, *args, **kwargs)
        return BoundedBinaryReader(stream) if mode == 'rb' and selected(path) else stream

    with patch.object(Path, 'open', open_bounded):
        yield


class FileFingerprintTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='rag-fingerprint-test-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def test_manifest_uses_length_and_digest_for_multiblock_files_and_none_for_directories(self):
        source = self.root / 'nested' / 'large.bin'
        expected = write_multiblock_fixture(source)
        (self.root / 'empty.bin').touch()
        (self.root / 'empty-directory').mkdir()
        with bounded_binary_reads():
            actual = build.manifest(self.root, self.root)
        self.assertEqual(actual, {
            'nested': None, str(Path('nested') / 'large.bin'): expected,
            'empty.bin': (0, hashlib.sha256(b'').hexdigest()),
            'empty-directory': None,
        })

    def test_fingerprint_counts_actual_multiblock_stream_and_accepts_empty_file(self):
        self.assertTrue(callable(getattr(build, 'file_fingerprint', None)),
                        'Build needs a streaming file fingerprint function')
        source = self.root / 'large.bin'
        expected = write_multiblock_fixture(source)
        empty = self.root / 'empty.bin'
        empty.touch()
        with bounded_binary_reads():
            self.assertEqual(build.file_fingerprint(source), expected)
            self.assertEqual(build.file_fingerprint(empty), (0, hashlib.sha256(b'').hexdigest()))

    def test_manifest_guards_empty_directory_before_walking_it(self):
        real_lstat = Path.lstat

        def reparse_directory(path, *args, **kwargs):
            if path == self.root:
                return reparse_stat(real_lstat(path, *args, **kwargs))
            return real_lstat(path, *args, **kwargs)

        with patch.object(Path, 'lstat', reparse_directory):
            with self.assertRaisesRegex(ValueError, 'reparse'):
                build.manifest(self.root, self.root)


class VerifiedAssetCopyTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='rag-verified-copy-test-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / 'source.bin'
        self.expected = write_multiblock_fixture(self.source)
        self.destination = self.root / '.dist-stage-test' / 'nested' / 'asset.bin'

    def copy(self, size=None, digest=None, destination=None):
        self.assertTrue(callable(getattr(build, 'copy_verified_asset', None)),
                        'Build needs a streaming verified asset copy function')
        return build.copy_verified_asset(
            self.source, destination or self.destination,
            self.expected[0] if size is None else size,
            self.expected[1] if digest is None else digest,
            self.root, 'fixture asset')

    def test_verified_multiblock_copy_returns_fingerprint_of_exact_written_bytes(self):
        opened = []
        real_open = Path.open

        def record_open(path, mode='r', *args, **kwargs):
            stream = real_open(path, mode, *args, **kwargs)
            if path in (self.source, self.destination):
                opened.append((path, mode, stream))
            return BoundedBinaryReader(stream) if mode == 'rb' else stream

        with patch.object(Path, 'open', record_open):
            result = self.copy(digest=self.expected[1].upper())
        self.assertEqual(result, self.expected)
        self.assertEqual(independent_fingerprint(self.destination), self.expected)
        self.assertEqual([(path, mode) for path, mode, stream in opened],
                         [(self.source, 'rb'), (self.destination, 'xb')])
        self.assertTrue(all(stream.closed for path, mode, stream in opened))

    def test_invalid_expected_metadata_refuses_before_creating_destination(self):
        for size in (0, -1, True, 1.0, '1'):
            with self.subTest(size=size):
                with self.assertRaisesRegex(ValueError, 'metadata|bytes'):
                    self.copy(size=size)
                self.assertFalse(self.destination.exists())
        for digest in ('z' * 64, '0' * 63, 1):
            with self.subTest(digest=digest):
                with self.assertRaisesRegex(ValueError, 'metadata|hash'):
                    self.copy(digest=digest)
                self.assertFalse(self.destination.exists())
        with self.assertRaisesRegex(ValueError, 'metadata|hash'):
            build.copy_verified_asset(self.source, self.destination, self.expected[0], None,
                                      self.root, 'fixture asset')
        self.assertFalse(self.destination.exists())

    def test_existing_destination_and_source_aliases_preserve_all_existing_bytes(self):
        self.destination.parent.mkdir(parents=True)
        self.destination.write_bytes(b'KEEP DESTINATION')
        with self.assertRaises(FileExistsError):
            self.copy()
        self.assertEqual(self.destination.read_bytes(), b'KEEP DESTINATION')
        before = independent_fingerprint(self.source)
        with self.assertRaisesRegex(ValueError, 'same|identical|alias'):
            self.copy(destination=self.source)
        with self.assertRaisesRegex(ValueError, 'same|identical|alias'):
            self.copy(destination=self.root / 'unused' / '..' / self.source.name)
        alias = self.root / 'hardlink.bin'
        os.link(self.source, alias)
        with self.assertRaisesRegex(ValueError, 'same|identical|alias'):
            self.copy(destination=alias)
        self.assertEqual(independent_fingerprint(self.source), before)
        self.assertEqual(independent_fingerprint(alias), before)

    def test_source_must_be_a_file_and_both_paths_must_stay_inside_root(self):
        self.source.unlink()
        self.source.mkdir()
        with self.assertRaisesRegex(ValueError, 'missing|file'):
            self.copy()
        self.assertFalse(self.destination.exists())
        self.source.rmdir()
        write_multiblock_fixture(self.source)
        outside = self.root.parent / (self.root.name + '-outside.bin')
        with self.assertRaisesRegex(ValueError, 'escapes'):
            self.copy(destination=outside)
        with self.assertRaisesRegex(ValueError, 'escapes'):
            build.copy_verified_asset(outside, self.destination, *self.expected,
                                      self.root, 'fixture asset')
        self.assertFalse(self.destination.exists())
        self.assertFalse(outside.exists())

    def test_reparse_source_or_destination_parent_refuses_before_writing(self):
        self.destination.parent.mkdir(parents=True)
        real_lstat = Path.lstat
        for blocked in (self.source, self.destination.parent):
            def reparse_path(path, *args, **kwargs):
                if path == blocked:
                    return reparse_stat(real_lstat(path, *args, **kwargs))
                return real_lstat(path, *args, **kwargs)

            with self.subTest(blocked=blocked), patch.object(Path, 'lstat', reparse_path):
                with self.assertRaisesRegex(ValueError, 'reparse'):
                    self.copy()
                self.assertFalse(self.destination.exists())

    def test_actual_short_overlong_and_wrong_hash_streams_are_rejected(self):
        original = self.source.read_bytes()  # Small synthetic fixture, independent oracle above.
        real_open = Path.open
        cases = (('short', original[:-1], 'bytes'),
                 ('overlong', original + b'!', 'bytes'),
                 ('wrong hash', bytes([original[0] ^ 1]) + original[1:], 'hash'))
        for name, actual, error in cases:
            destination = self.destination.with_name(name + '.bin')

            def different_source_stream(path, mode='r', *args, **kwargs):
                if path == self.source and mode == 'rb':
                    return BoundedBinaryReader(io.BytesIO(actual))
                return real_open(path, mode, *args, **kwargs)

            with self.subTest(case=name), patch.object(Path, 'open', different_source_stream):
                with self.assertRaisesRegex(ValueError, error):
                    self.copy(destination=destination)
            if name == 'overlong':
                # The third block would exceed the promised length; none of it is written.
                self.assertTrue(destination.is_file())
                self.assertEqual(destination.stat().st_size, 2097152)

    def test_new_destination_parent_is_rechecked_for_reparse_before_opening_files(self):
        real_mkdir = Path.mkdir
        real_lstat = Path.lstat
        real_open = Path.open
        parent_created = False

        def create_reparse_parent(path, *args, **kwargs):
            nonlocal parent_created
            result = real_mkdir(path, *args, **kwargs)
            if path == self.destination.parent:
                parent_created = True
            return result

        def newly_reparse_parent(path, *args, **kwargs):
            details = real_lstat(path, *args, **kwargs)
            return reparse_stat(details) if parent_created and path == self.destination.parent else details

        def refuse_file_open(path, mode='r', *args, **kwargs):
            if path in (self.source, self.destination) and mode in ('rb', 'xb'):
                raise AssertionError('Reparse refusal must happen before either file is opened')
            return real_open(path, mode, *args, **kwargs)

        with patch.object(Path, 'mkdir', create_reparse_parent), \
                patch.object(Path, 'lstat', newly_reparse_parent), \
                patch.object(Path, 'open', refuse_file_open):
            with self.assertRaisesRegex(ValueError, 'reparse'):
                self.copy()
        self.assertTrue(parent_created)
        self.assertFalse(self.destination.exists())
        self.assertEqual(independent_fingerprint(self.source), self.expected)


class FreshBuildTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='rag-site-build-test-')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / 'articles').mkdir()
        (self.root / 'figures').mkdir()
        (self.root / 'articles' / '01-test.md').write_text('# Test\n\nA source.\n', encoding='utf-8')
        (self.root / 'style.css').write_text('body { color: white; }', encoding='utf-8')
        portrait = self.root / 'assets' / 'portrait'
        portrait.mkdir(parents=True)
        from site_portrait_assets import PORTRAIT_FILES
        for name in PORTRAIT_FILES:
            (portrait / name).write_bytes((Path(__file__).parent / 'assets' / 'portrait' / name).read_bytes())
        self.root_patch = patch.object(build, 'ROOT', self.root)
        self.root_patch.start()
        self.addCleanup(self.root_patch.stop)

    def test_every_reading_page_versions_shared_css_when_its_body_changes(self):
        (self.root / 'portfolio.json').write_bytes(Path(__file__).with_name('portfolio.json').read_bytes())
        (self.root / 'portfolio-demo.mjs').write_text('export {};', encoding='utf-8')
        styles = self.root / 'style.css'
        observed = []
        for ordinal, body in enumerate((b':root{color-scheme:light;}\n',
                                       b':root{color-scheme:light;}\r\n',
                                       b':root{color-scheme:light;--paper:#f7f8fa;}\n')):
            styles.write_bytes(body)
            output = self.root / f'theme-{ordinal}'
            output.mkdir()
            build.render_site(self.root, output)
            expected = 'style.css?v=' + hashlib.sha256(body.replace(b'\r\n', b'\n')).hexdigest()[:16]
            for name in ('index.html', 'blog.html', 'journal.html', '01-test.html'):
                page = (output / name).read_text(encoding='utf-8')
                self.assertIn(f'href="{expected}"', page, name)
                if name != 'index.html':
                    self.assertIn('<meta name="color-scheme" content="light">', page)
            observed.append(expected)
        self.assertEqual(observed[0], observed[1])
        self.assertNotEqual(observed[0], observed[2])

    def test_homepage_script_url_changes_with_content_and_is_stable_across_line_endings(self):
        # A returning browser must not reuse an older UI script for new markup.
        (self.root / 'portfolio.json').write_bytes(Path(__file__).with_name('portfolio.json').read_bytes())
        script = self.root / 'portfolio-demo.mjs'
        def render(name, body):
            script.write_bytes(body)
            output = self.root / name
            output.mkdir()
            build.render_site(self.root, output)
            class Modules(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.urls = []
                def handle_starttag(self, tag, attrs):
                    values = dict(attrs)
                    if tag == 'script' and values.get('type') == 'module':
                        self.urls.append(values['src'])
            parsed = Modules()
            parsed.feed((output / 'index.html').read_text(encoding='utf-8'))
            self.assertEqual(len(parsed.urls), 1)
            url = urlsplit(parsed.urls[0])
            self.assertEqual(url.path, 'portfolio-demo.mjs')
            self.assertRegex(url.query, r'^v=[0-9a-f]{16}$')
            self.assertEqual((output / url.path).read_bytes(), body)
            return parsed.urls[0]
        first = render('first', b'const state = "one";\n')
        changed = render('changed', b'const state = "two";\n')
        normalized = render('normalized', b'const state = "two";\r\n')
        self.assertNotEqual(first, changed)
        self.assertEqual(changed, normalized)

    def test_stale_asset_cannot_rescue_missing_source(self):
        # A reused dist would accept a link whose source has disappeared.
        (self.root / 'dist' / 'figures').mkdir(parents=True)
        (self.root / 'dist' / 'figures' / 'missing.svg').write_bytes(b'OLD SVG')
        (self.root / 'dist' / 'index.html').write_bytes(b'LAST GOOD INDEX')
        before = file_snapshot(self.root / 'dist')
        (self.root / 'articles' / '01-test.md').write_text(
            '# Test\n\n![Missing](figures/missing.svg)\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'missing.svg'):
            build.build()
        self.assertEqual(file_snapshot(self.root / 'dist'), before)

    def test_successful_rebuild_contains_only_current_assets_and_retains_recovery(self):
        # Old output must not ship arbitrary receipts or obsolete pages.
        (self.root / 'dist' / 'figures').mkdir(parents=True)
        (self.root / 'dist' / 'obsolete.html').write_bytes(b'OLD PAGE')
        (self.root / 'dist' / 'figures' / 'old.archify.delivery.json').write_bytes(b'PRIVATE')
        (self.root / 'dist' / 'figures' / 'old.svg').write_bytes(b'OLD FIGURE')
        before = file_snapshot(self.root / 'dist')
        source_before = file_snapshot(self.root / 'articles')
        result = build.build()
        self.assertEqual(set(file_snapshot(self.root / 'dist')),
                         {'index.html', '01-test.html', 'style.css'})
        self.assertEqual(file_snapshot(result['recovery_path']), before)
        self.assertEqual(file_snapshot(self.root / 'articles'), source_before)

    def test_failed_render_preserves_last_good_output(self):
        # Reading a malformed article must not mutate the old public directory.
        (self.root / 'articles' / '02-later.md').write_text('# Later\n\nOriginal.', encoding='utf-8')
        build.build()
        before = file_snapshot(self.root / 'dist')
        (self.root / 'articles' / '01-test.md').write_text('# Test\n\nChanged.', encoding='utf-8')
        (self.root / 'articles' / '02-later.md').write_text('No title heading', encoding='utf-8')
        with self.assertRaises(Exception) as captured:
            build.build()
        self.assertIsInstance(captured.exception, ValueError)
        self.assertEqual(file_snapshot(self.root / 'dist'), before)

    def test_nested_html_reference_is_validated_before_promotion(self):
        (self.root / 'figures' / 'test.archify.html').write_text(
            '<img src="missing.svg">', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'missing.svg'):
            build.build()
        self.assertFalse((self.root / 'dist').exists())

    def test_unchanged_build_does_not_accumulate_recovery_copies(self):
        build.build()
        result = build.build()
        self.assertIsInstance(result, dict)
        self.assertEqual(result['status'], 'unchanged')
        self.assertIsNone(result['recovery_path'])
        self.assertFalse((self.root / '.build-recovery').exists())

    def test_multiblock_unchanged_bytes_and_same_size_change_control_promotion(self):
        figure = self.root / 'figures' / 'large.png'
        write_multiblock_fixture(figure)
        with bounded_binary_reads():
            build.build()
            result = build.build()
        self.assertEqual(result['status'], 'unchanged')
        self.assertIsNone(result['recovery_path'])
        self.assertFalse((self.root / '.build-recovery').exists())
        self.assertEqual(list(self.root.glob('.dist-stage-*')), [])
        before = file_snapshot(self.root / 'dist')
        with figure.open('r+b') as stream:
            stream.seek(1048576 + 7)
            stream.write(b'!')
        with bounded_binary_reads():
            changed = build.build()
        self.assertEqual(changed['status'], 'built')
        self.assertEqual(file_snapshot(changed['recovery_path']), before)
        self.assertEqual(independent_fingerprint(self.root / 'dist' / 'figures' / figure.name),
                         independent_fingerprint(figure))
        self.assertEqual(list(self.root.glob('.dist-stage-*')), [])

    def test_empty_directory_changes_are_not_treated_as_unchanged_output(self):
        build.build()
        (self.root / 'dist' / 'obsolete-empty-directory').mkdir()
        result = build.build()
        self.assertEqual(result['status'], 'built')
        self.assertTrue((result['recovery_path'] / 'obsolete-empty-directory').is_dir())
        self.assertFalse((self.root / 'dist' / 'obsolete-empty-directory').exists())

    def test_failed_promotion_restores_previous_output(self):
        build.build()
        before = file_snapshot(self.root / 'dist')
        (self.root / 'articles' / '01-test.md').write_text('# Test\n\nChanged.', encoding='utf-8')
        real_rename = Path.rename

        def rename_with_blocked_promotion(path, target):
            if path.name.startswith('.dist-stage-') and Path(target) == self.root / 'dist':
                raise OSError('simulated Windows promotion lock')
            return real_rename(path, target)

        with patch.object(Path, 'rename', rename_with_blocked_promotion):
            with self.assertRaisesRegex(OSError, 'promotion lock'):
                build.build()
        self.assertEqual(file_snapshot(self.root / 'dist'), before)


class PageReferences(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if 'id' in attributes:
            self.ids.add(attributes['id'])
        for key in ('href', 'src'):
            if key in attributes:
                self.targets.append(attributes[key])


class StageStructure(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.figure_parents = []
        self.heading_parents = []

    def handle_starttag(self, tag, attrs):
        if tag == 'figure':
            self.figure_parents.append(tuple(self.stack))
        if tag in ('h1', 'h2'):
            self.heading_parents.append(tuple(self.stack))
        if tag not in ('meta', 'link', 'br', 'img', 'input', 'hr'):
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.stack:
            self.stack = self.stack[:len(self.stack) - 1 - self.stack[::-1].index(tag)]


class NavigationTest(unittest.TestCase):
    def test_lifecycles_opens_with_question_and_answer_status_before_architecture(self):
        build.build()
        article = (build.ROOT / 'dist' / '01-two-lifecycles.html').read_text(encoding='utf-8')
        architecture_at = article.index('id="current-architecture"')
        opening = article[:architecture_at]
        question = "What was NVIDIA's annual revenue in FY2025?"
        status = 'Current answer status'
        self.assertIn(question, opening)
        self.assertIn(status, opening)
        self.assertLess(opening.index(question), opening.index(status))
        self.assertIn('Generation is <strong>OFF</strong>', opening)
        self.assertIn('candidate evidence, not a generated revenue answer', opening)
        self.assertIn('2026-10-04', opening)
        self.assertIn('<strong>REFUSE</strong>', opening)
        self.assertIn('<strong>no answer released</strong>', opening)
        self.assertIn('href="#a-real-failure-at-the-generation-boundary"', opening)

    def test_architecture_stage_is_not_squeezed_inside_the_reading_column(self):
        content = ('<h1>Test</h1><p>Before</p>'
                   '<figure class="architecture-figure"><iframe title="Diagram"></iframe>'
                   '<figcaption>Current implementation</figcaption></figure>'
                   '<h2 id="after">After</h2><p>Explanation</p>')
        parsed = StageStructure()
        parsed.feed(build.render_page('Test', content))
        self.assertEqual(len(parsed.figure_parents), 1)
        self.assertIn('main', parsed.figure_parents[0])
        self.assertNotIn('article', parsed.figure_parents[0])
        self.assertEqual(len(parsed.heading_parents), 2)
        for parents in parsed.heading_parents:
            self.assertIn('article', parents)
    def test_local_links_and_fragments_resolve(self):
        build.build()
        output = build.ROOT / 'dist'
        pages = {}
        for path in output.glob('*.html'):
            parsed = PageReferences()
            parsed.feed(path.read_text(encoding='utf-8'))
            pages[path.resolve()] = parsed
        for path, page in pages.items():
            for reference in page.targets:
                url = urlsplit(reference)
                if url.scheme or url.netloc:
                    continue  # Network URLs require separate live verification.
                target = (path.parent / unquote(url.path)).resolve() if url.path else path
                with self.subTest(page=path.name, reference=reference):
                    self.assertTrue(target.is_relative_to(output.resolve()), reference)
                    self.assertTrue(target.is_file(), reference)
                    if url.fragment and target in pages:
                        self.assertIn(unquote(url.fragment), pages[target].ids, reference)

    def test_editable_figure_sources_are_distributed_unchanged(self):
        build.build()
        for source in (build.ROOT / 'figures').iterdir():
            if source.suffix not in {'.drawio', '.puml', '.svg', '.png'}:
                continue
            name = source.name
            self.assertEqual((build.ROOT / 'figures' / name).read_bytes(),
                             (build.ROOT / 'dist' / 'figures' / name).read_bytes())
        article = (build.ROOT / 'dist' / '01-two-lifecycles.html').read_text(encoding='utf-8')
        self.assertIn('href="figures/two-lifecycles.drawio"', article)
        self.assertIn('href="figures/two-lifecycles.puml"', article)

    def test_interactive_figures_and_license_notices_reach_the_static_site(self):
        # Dropping the viewer/spec or its bundled notices breaks local inspection.
        # Only named Archify outputs are public assets, not arbitrary JSON files.
        build.build()
        names = [
            'two-lifecycles.archify.json', 'two-lifecycles.archify.html',
            'browser-native.archify.json', 'browser-native.archify.html',
            'browser-operation.archify.json', 'browser-operation.archify.html',
            'ARCHIFY-LICENSE.txt', 'ARCHIFY-THIRD-PARTY-NOTICES.txt',
            'JetBrainsMono-OFL.txt',
        ]
        for name in names:
            with self.subTest(asset=name):
                source = build.ROOT / 'figures' / name
                target = build.ROOT / 'dist' / 'figures' / name
                self.assertTrue(target.is_file(), name)
                self.assertEqual(source.read_bytes(), target.read_bytes())
        for stem in ('two-lifecycles', 'browser-native', 'browser-operation'):
            with self.subTest(private_receipt=stem):
                self.assertFalse((build.ROOT / 'dist' / 'figures' /
                                  f'{stem}.archify.delivery.json').exists())
        article = (build.ROOT / 'dist' / '02-contracts-before-services.html').read_text(encoding='utf-8')
        self.assertIn('src="figures/browser-operation.archify.html?theme=light&amp;embed=1"', article)
        self.assertIn('href="figures/browser-operation.archify.json"', article)
        self.assertIn('not repository-provenance validation or PDF/model execution', article)

    def test_evidence_diagram_keeps_implemented_and_proposed_edges_separate(self):
        # Structural acceptance only; this does not invoke a graphical renderer.
        root = ET.parse(build.ROOT / 'figures' / '04-evidence-to-calculation.drawio')
        cells = root.findall('.//mxCell')
        identifiers = [cell.attrib['id'] for cell in cells]
        self.assertEqual(len(identifiers), len(set(identifiers)))
        vertices = {cell.attrib['id'] for cell in cells if cell.get('vertex') == '1'}
        edges = [cell for cell in cells if cell.get('edge') == '1']
        expected = {
            ('report', 'extract'): False, ('extract', 'retrieve'): False,
            ('retrieve', 'review'): True, ('review', 'accept'): True,
            ('accept', 'calculate'): True, ('review', 'hold'): True,
        }
        actual = {}
        for edge in edges:
            source, target = edge.get('source'), edge.get('target')
            self.assertIn(source, vertices)
            self.assertIn(target, vertices)
            pair = (source, target)
            self.assertNotIn(pair, actual)
            actual[pair] = 'dashed=1;' in edge.get('style', '')
        self.assertEqual(actual, expected)

    def test_article_uses_its_filename_number(self):
        build.build()
        for source in (build.ROOT / 'articles').glob('*.md'):
            number = source.stem.split('-', 1)[0]
            output = (build.ROOT / 'dist' / (source.stem + '.html')).read_text(encoding='utf-8')
            self.assertIn(f'data-reading-section="{number}"', output)

    def test_generated_reading_links_use_supported_font_glyphs(self):
        # Manrope bundles U+2192, not U+2197. Cover the blog hub, journal mirror, and article template.
        build.build()
        for hub_name in ('blog.html', 'journal.html'):
            hub = (build.ROOT / 'dist' / hub_name).read_text(encoding='utf-8')
            for label in ('Open the lab', 'Read the API decisions', 'Read the execution-contract chapter'):
                self.assertIn(label + ' →</a>', hub)
                self.assertNotIn(label + ' ↗', hub)
        for source in (build.ROOT / 'articles').glob('*.md'):
            article = (build.ROOT / 'dist' / (source.stem + '.html')).read_text(encoding='utf-8')
            self.assertIn('href="blog.html">Reading library</a>', article)
            self.assertNotIn('Series index ↗', article)

    def test_personal_entry_preserves_complete_journal_and_project_access(self):
        build.build()
        output = (build.ROOT / 'dist' / 'index.html').read_text(encoding='utf-8')
        self.assertIn('id="personal-title"', output)
        for project in (
            'nvidia-rag', 'agent-continue', 'weflow-harness', 'osef',
            'forge-docs', 'cs496-evidence-agent', 'debate-engine',
            'reviewreceipt-deepspace', 'llava-gi', 'universal-email-mcp',
            'newspulse-cs310-demo', 'research-english-academic-paper-writing-guide',
        ):
            self.assertIn(f'id="{project}"', output)
        self.assertIn('href="browser-rag/inspector.html"', output)
        self.assertIn('href="blog.html"', output)
        self.assertIn('id="demo"', output)
        self.assertIn('id="project-demo"', output)
        self.assertIn('src="browser-rag/systems-lab.html?embed=1" loading="lazy"', output)
        self.assertIn('https://www.linkedin.com/in/tony-zhentong-ye/', output)
        self.assertNotIn('media.licdn.com', output)
        self.assertIn('class="portrait-photo" src="assets/portrait/zhentong-ye.jpg"', output)
        self.assertNotIn('portrait-monogram', output)
        self.assertEqual((build.ROOT / 'dist' / 'assets' / 'portrait' / 'zhentong-ye.jpg').read_bytes(),
                         (build.ROOT / 'assets' / 'portrait' / 'zhentong-ye.jpg').read_bytes())
        self.assertTrue((build.ROOT / 'dist' / 'assets' / 'portrait' / 'NOTICE.txt').is_file())
        self.assertTrue((build.ROOT / 'dist' / 'portfolio-demo.mjs').is_file())
        blog_hub = (build.ROOT / 'dist' / 'blog.html').read_text(encoding='utf-8')
        journal = (build.ROOT / 'dist' / 'journal.html').read_text(encoding='utf-8')
        self.assertIn('data-reading-section="SERIES"', blog_hub)
        self.assertIn('<link rel="canonical" href="blog.html">', journal)
        expected_cards = (
            len(list((build.ROOT / 'articles').glob('*.md')))
            + len(list((build.ROOT / 'project_blogs').glob('*.md')))
            + (1 if (build.ROOT / 'agent-continue-blog.md').is_file() else 0)
        )
        self.assertEqual(blog_hub.count('class="blog-post-card"'), expected_cards)
        self.assertTrue((build.ROOT / 'dist' / 'atlas.html').is_file())
        atlas_html = (build.ROOT / 'dist' / 'atlas.html').read_text(encoding='utf-8')
        self.assertIn('data-atlas-root', atlas_html)
        self.assertNotIn('Qwen2.5-3B Serving', blog_hub)
        self.assertIn('aria-label="Explore the portfolio"', output)
        self.assertNotIn('class="series-list"', blog_hub)
        self.assertNotIn('class="home-quick-nav"', output)
        self.assertIn('href="browser-rag/index.html#rag-vs-finetuning-longcontext-figure"', blog_hub)
        self.assertNotIn('src="figures/00-rag-vs-finetuning-longcontext.svg"', blog_hub)
        for source in (build.ROOT / 'articles').glob('*.md'):
            self.assertIn(f'href="{source.stem}.html"', blog_hub)
            self.assertIn(f'href="{source.stem}.html"', journal)
            article = (build.ROOT / 'dist' / (source.stem + '.html')).read_text(encoding='utf-8')
            self.assertIn('href="blog.html">Reading library</a>', article)

    def test_article_has_generated_section_navigation(self):
        # Removing the generated outline should fail even if headings still render.
        build.build()
        article = (build.ROOT / 'dist' / '02-contracts-before-services.html').read_text(encoding='utf-8')
        self.assertIn('aria-label="Article sections"', article)
        self.assertIn('href="#follow-one-http-request"', article)
        mobile_summary = '<summary>On this page<span class="mobile-outline-location"'
        self.assertIn(mobile_summary, article)
        self.assertLess(article.index('</h1>'), article.index(mobile_summary))
        self.assertRegex(
            article,
            r'(?s)<div class="mobile-reading-nav"><details class="mobile-outline">.*?'
            r'</nav></details><details class="mobile-project-nav"><summary>Project chapters</summary>',
        )
        self.assertIn('name="mobile-reading-project"', article)
        self.assertIn('name="reading-project"', article)
        index = (build.ROOT / 'dist' / 'index.html').read_text(encoding='utf-8')
        self.assertNotIn('aria-label="Article sections"', index)


class LabNavigationTest(unittest.TestCase):
    """Reading documentation must not replace a live embedded PDF session."""

    def setUp(self):
        class Links(HTMLParser):
            def __init__(self):
                super().__init__()
                self.anchors = []

            def handle_starttag(self, tag, attrs):
                if tag == 'a':
                    self.anchors.append(dict(attrs))

        parser = Links()
        parser.feed((build.ROOT / 'browser-rag/inspector.html').read_text(encoding='utf-8'))
        self.links = parser.anchors

    def test_documentation_opens_separately_without_replacing_the_lab(self):
        documents = [link for link in self.links
                     if not link.get('href', '').startswith('#')
                     and link.get('href') != '../index.html']
        self.assertGreaterEqual(len(documents), 2)
        for link in documents:
            with self.subTest(href=link['href']):
                self.assertEqual(link.get('target'), '_blank')
                self.assertTrue({'noopener', 'noreferrer'} <= set(link.get('rel', '').split()))
                self.assertIn('new tab', link.get('aria-label', ''))

    def test_workspace_and_notebook_fragments_keep_native_in_frame_navigation(self):
        fragments = [link for link in self.links if link.get('href', '').startswith('#')]
        self.assertTrue({'#lab-workspace', '#computation-notebook', '#notebook-chunks'}
                        <= {link['href'] for link in fragments})
        for link in fragments:
            self.assertIn(link.get('target', '_self'), ('', '_self'))

    def test_explicit_profile_exit_targets_the_full_page(self):
        profiles = [link for link in self.links if link.get('href') == '../index.html']
        self.assertTrue(profiles)
        self.assertTrue(all(link.get('target') == '_top' for link in profiles))


class ProfileHierarchyTest(unittest.TestCase):
    """Reader-facing hierarchy without discarding the complete CV project record."""

    def setUp(self):
        self.profile = json.loads(Path(__file__).with_name('portfolio.json').read_text(encoding='utf-8'))
        self.output = build.render_home(self.profile, public_release=True)

        class Structure(HTMLParser):
            def __init__(self):
                super().__init__()
                self.stack = []
                self.elements = []
                self.void = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
                             'link', 'meta', 'param', 'source', 'track', 'wbr'}

            def handle_starttag(self, tag, attrs):
                values = dict(attrs)
                element = {'tag': tag, 'attrs': values, 'text': [],
                           'ancestors': tuple(self.stack)}
                self.elements.append(element)
                if tag not in self.void:
                    self.stack.append(element)

            def handle_endtag(self, tag):
                for index in range(len(self.stack) - 1, -1, -1):
                    if self.stack[index]['tag'] == tag:
                        del self.stack[index:]
                        break

            def handle_data(self, data):
                for element in self.stack:
                    element['text'].append(data)

        self.dom = Structure()
        self.dom.feed(self.output)

    def test_home_lists_four_selected_projects_and_archive_before_the_lab(self):
        cards = [element for element in self.dom.elements
                 if element['tag'] == 'article' and element['attrs'].get('class') == 'portfolio-project']
        rows = [element for element in self.dom.elements
                if element['tag'] == 'li' and element['attrs'].get('class') == 'archive-row']
        visible = []
        for card in cards:
            self.assertFalse(any(ancestor['tag'] == 'details' for ancestor in card['ancestors']))
            visible.append(card['attrs']['id'])
        folded = []
        for row in rows:
            closed = [ancestor for ancestor in row['ancestors']
                      if ancestor['tag'] == 'details' and 'open' not in ancestor['attrs']]
            self.assertTrue(closed and closed[0]['attrs'].get('class') == 'more-projects')
            self.assertFalse(any(ancestor['attrs'].get('class') == 'contribution-record'
                                 for ancestor in row['ancestors']))
            folded.append(row['attrs']['id'])
        self.assertEqual(visible, ['nvidia-rag', 'agent-continue', 'weflow-harness', 'osef'])
        self.assertEqual(folded, [
            'forge-docs', 'cs496-evidence-agent', 'debate-engine',
            'reviewreceipt-deepspace', 'llava-gi', 'universal-email-mcp',
            'newspulse-cs310-demo', 'research-english-academic-paper-writing-guide',
        ])
        self.assertEqual(sum(el['attrs'].get('id') == 'agent-continue' for el in self.dom.elements), 1)
        self.assertLess(self.output.index('id="projects"'), self.output.index('class="more-projects"'))
        self.assertLess(self.output.index('class="more-projects"'), self.output.index('id="demo"'))
        self.assertLess(self.output.index('id="demo"'), self.output.index('id="background"'))
        self.assertLess(self.output.index('id="background"'), self.output.index('id="methodology"'))
        for element in self.dom.elements:
            if element['tag'] == 'details':
                self.assertNotIn('open', element['attrs'])
        self.assertNotIn('class="lab-feature"', self.output)
        self.assertNotIn('class="journal-feature"', self.output)

    def test_complete_project_facts_remain_and_phase_is_outside_contribution_record(self):
        for project in self.profile['projects']:
            node = next(element for element in self.dom.elements
                        if element['tag'] in ('article', 'li') and element['attrs'].get('id') == project['id'])
            content = ' '.join(' '.join(node['text']).split())
            self.assertIn(' '.join(project['title'].split()), content)
            self.assertIn(' '.join(project.get('summary', project['description']).split()), content)
            self.assertIn(' '.join(project['phase'].split()), content)
            if node['tag'] == 'article':
                for value in [project['description'], project['role'], project['period'], *project['details'], *project['stack']]:
                    self.assertIn(' '.join(value.split()), content)
                role = next(element for element in self.dom.elements
                            if element['attrs'].get('class') == 'project-role' and node in element['ancestors'])
                self.assertFalse(any(ancestor['tag'] == 'details' for ancestor in role['ancestors']))
                featured_links = [element['attrs']['href'] for element in self.dom.elements
                                  if element['tag'] == 'a' and node in element['ancestors']
                                  and any(ancestor['attrs'].get('class') == 'project-links'
                                          for ancestor in element['ancestors'])]
                self.assertEqual(featured_links, [item['href'] for item in project['featured_links']])
            phase = next(element for element in self.dom.elements
                         if element['tag'] in ('p', 'span') and element['attrs'].get('class') == 'project-phase'
                         and node in element['ancestors'])
            self.assertEqual(''.join(phase['text']), project['phase'])
            self.assertFalse(any(ancestor['attrs'].get('class') == 'contribution-record'
                                 for ancestor in phase['ancestors']))

    def test_projects_heading_links_to_the_github_releases_index(self):
        release = 'https://github.com/Spartina-Technology/agent-continue/releases'
        matches = [element for element in self.dom.elements
                   if element['tag'] == 'a' and element['attrs'].get('href') == release]
        self.assertEqual(len(matches), 1)
        link = matches[0]
        self.assertEqual(''.join(link['text']), 'v5.9.1 Releases →')
        self.assertNotIn('https://github.com/1235357/agent-continue/releases', self.output)
        self.assertNotIn('/releases/tag/v3.0.11', self.output)
        self.assertTrue(any(ancestor['attrs'].get('id') == 'agent-continue'
                            for ancestor in link['ancestors']))
        self.assertTrue(any(ancestor['attrs'].get('id') == 'projects'
                            for ancestor in link['ancestors']))
        self.assertFalse(any(ancestor['tag'] == 'details' for ancestor in link['ancestors']))
        self.assertIn('https://1235357.github.io/weflow-harness/', self.output)
        self.assertIn('https://github.com/1235357/weflow-harness', self.output)
        self.assertNotIn('https://github.com/Spartina-Technology/weflow-harness', self.output)

    def test_link_decoration_uses_a_glyph_in_the_bundled_font(self):
        # Manrope includes U+2192 but not U+2197; avoid a fallback tofu mark.
        self.assertNotIn('↗', self.output)
        self.assertIn('v5.9.1 Releases →', self.output)
        self.assertIn('LinkedIn →', self.output)

    def test_forge_public_evidence_is_visible_and_evaluation_remains_pending(self):
        card = next(element for element in self.dom.elements
                    if element['tag'] == 'li' and element['attrs'].get('id') == 'forge-docs')
        links = [element for element in self.dom.elements
                 if element['tag'] == 'a' and card in element['ancestors']]
        self.assertEqual(len(links), 4)
        self.assertEqual(links[0]['attrs']['href'], 'projects/zebra-techdocs.html')
        self.assertEqual(links[1]['attrs']['href'], 'https://zebra-techdocs-practicum.vercel.app/')
        self.assertEqual(links[2]['attrs']['href'], 'https://github.com/1235357/zebra-public-site-archive')
        self.assertEqual(links[3]['attrs']['href'], 'blog-zebra-techdocs.html')
        content = ' '.join(card['text'])
        self.assertIn('Northwestern Forge × Zebra', content)
        self.assertIn('Delivered Dec 2026 · 54 forum questions and 9 separate documentation findings', content)
        self.assertIn('54 retrospective developer forum friction patterns', content)
        self.assertIn('9 separately verified findings from live TechDocs', content)

    def test_methodology_full_detail_is_opt_in_and_keeps_attribution(self):
        disclosure = next(element for element in self.dom.elements
                          if element['tag'] == 'details' and element['attrs'].get('class') == 'methodology-details')
        self.assertNotIn('open', disclosure['attrs'])
        children = [element for element in self.dom.elements
                    if element['ancestors'] and element['ancestors'][-1] is disclosure]
        self.assertEqual(children[0]['tag'], 'summary')
        self.assertEqual(sum(element['tag'] == 'summary' for element in children), 1)
        self.assertEqual(''.join(children[0]['text']), 'Explore my learning and engineering approach')
        body = ''.join(disclosure['text'])
        for layer in self.profile['methodology']['layers']:
            for value in [layer['title'], layer['text'], layer['practice']]:
                self.assertIn(value, body)
            for resource in layer['links']:
                self.assertTrue(any(element['tag'] == 'a' and element['attrs'].get('href') == resource['href']
                                    and disclosure in element['ancestors'] for element in self.dom.elements))
        self.assertIn(self.profile['methodology']['boundary'], body)
        for step in self.profile['methodology']['steps']:
            self.assertIn(step['text'], body)

    def test_identity_education_and_one_session_workspace_keep_their_entry_points(self):
        hero = next(element for element in self.dom.elements
                    if element['tag'] == 'section' and element['attrs'].get('class') == 'personal-hero')
        hero_links = [element['attrs']['href'] for element in self.dom.elements
                      if element['tag'] == 'a' and hero in element['ancestors']
                      and any('hero-actions' in ancestor['attrs'].get('class', '').split()
                              for ancestor in element['ancestors'])]
        self.assertEqual(hero_links, ['#projects'])
        frames = [element for element in self.dom.elements if element['tag'] == 'iframe']
        self.assertEqual(len(frames), 1)
        self.assertEqual(frames[0]['attrs']['id'], 'project-demo')
        self.assertEqual(frames[0]['attrs']['src'], 'browser-rag/inspector.html')
        self.assertEqual(frames[0]['attrs']['loading'], 'lazy')
        self.assertEqual(frames[0]['attrs']['allow'], 'webgpu; fullscreen')
        expand = next(element for element in self.dom.elements
                      if element['tag'] == 'button' and element['attrs'].get('class') == 'demo-expand-button')
        self.assertEqual(expand['attrs']['aria-controls'], 'project-demo')
        self.assertEqual(expand['attrs']['aria-expanded'], 'false')
        self.assertIn('hidden', expand['attrs'])
        portraits = [element for element in self.dom.elements
                     if element['tag'] == 'img' and element['attrs'].get('class') == 'portrait-photo']
        self.assertEqual(len(portraits), 1)
        self.assertEqual(portraits[0]['attrs']['src'], self.profile['portrait']['src'])
        self.assertEqual(portraits[0]['attrs']['alt'], 'Portrait of Zhentong Ye')
        self.assertEqual((portraits[0]['attrs']['width'], portraits[0]['attrs']['height']), ('2048', '2048'))
        self.assertNotIn('aria-hidden', portraits[0]['attrs'])
        self.assertNotIn('loading', portraits[0]['attrs'])
        self.assertTrue(any(ancestor['tag'] == 'a'
                            and ancestor['attrs'].get('href') == self.profile['portrait']['profile']
                            and ancestor['attrs'].get('aria-label') == 'Visit Zhentong Ye on LinkedIn'
                            for ancestor in portraits[0]['ancestors']))
        for item in self.profile['education']:
            self.assertIn(item['period'], self.output)
            self.assertIn(item['school'], self.output)
        self.assertIn('June 2028 (expected)', self.output)

    def test_handbook_entry_and_atlas_expose_seven_walkthroughs_and_case_07(self):
        card = next(element for element in self.dom.elements
                    if element['tag'] == 'aside' and element['attrs'].get('id') == 'agent-delivery-handbook')
        content = ' '.join(' '.join(card['text']).split())
        self.assertIn('7 interactive walkthroughs', content)
        self.assertIn('189 offline stdlib unit tests', content)
        self.assertIn('Desktop Computer Use & UI receipt verification', content)
        self.assertIn('noisy-reply/role gating', content)
        self.assertIn('silent write-tool receipt checks', content)
        self.assertIn('delayed cloud spend guardrails', content)
        case5_links = [element for element in self.dom.elements
                       if element['tag'] == 'a' and card in element['ancestors']
                       and element['attrs'].get('href') == 'https://1235357.github.io/agent-delivery-handbook/outreach/index.html']
        self.assertEqual(len(case5_links), 1)
        self.assertEqual(''.join(case5_links[0]['text']), 'Case 05 · B2B outreach & RSI gate →')
        case6_links = [element for element in self.dom.elements
                       if element['tag'] == 'a' and card in element['ancestors']
                       and element['attrs'].get('href') == 'https://1235357.github.io/agent-delivery-handbook/cua/index.html']
        self.assertEqual(len(case6_links), 1)
        self.assertEqual(''.join(case6_links[0]['text']), 'Case 06 · Computer Use & UI receipt →')
        case7_links = [element for element in self.dom.elements
                       if element['tag'] == 'a' and card in element['ancestors']
                       and element['attrs'].get('href') == 'https://1235357.github.io/agent-delivery-handbook/governance/index.html']
        self.assertEqual(len(case7_links), 1)
        self.assertEqual(''.join(case7_links[0]['text']), 'Case 07 · Noise, Role & Spend gate →')
        atlas_lab = next(element for element in self.dom.elements
                         if element['tag'] == 'a'
                         and element['attrs'].get('class') == 'atlas-lab-node'
                         and element['attrs'].get('href') == 'https://1235357.github.io/agent-delivery-handbook/')
        atlas_desc = atlas_lab['attrs'].get('data-node-desc', '')
        self.assertIn('Seven synthetic walkthroughs covering', atlas_desc)
        self.assertIn('Desktop Computer Use & UI receipt verification', atlas_desc)
        self.assertIn('role-aware reply gating', atlas_desc)
        self.assertIn('write-tool receipts', atlas_desc)
        self.assertIn('delayed cloud spend guardrails', atlas_desc)
        self.assertIn('Seven synthetic walkthroughs covering', self.output)


def _wcag_luminance(hex_color):
    r, g, b = [int(hex_color[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    def linear(channel):
        return channel / 12.92 if channel <= 0.03928 else ((channel + 0.055) / 1.055) ** 2.4
    return 0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b)


def _contrast_ratio(fg, bg):
    l1, l2 = _wcag_luminance(fg), _wcag_luminance(bg)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


class MainNavExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_main_nav = False
        self.in_link = False
        self.labels = []
        self.hrefs = []
        self.current_links = []
        self.current = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == 'nav' and attributes.get('aria-label') == 'Main navigation':
            self.in_main_nav = True
        elif self.in_main_nav and tag == 'a':
            self.in_link = True
            self.current = []
            href = attributes.get('href')
            self.hrefs.append(href)
            if attributes.get('aria-current'):
                self.current_links.append(href)

    def handle_endtag(self, tag):
        if self.in_main_nav and tag == 'a' and self.in_link:
            self.labels.append(' '.join(''.join(self.current).split()))
            self.in_link = False
        elif self.in_main_nav and tag == 'nav':
            self.in_main_nav = False

    def handle_data(self, data):
        if self.in_link:
            self.current.append(data)


class PortfolioContractsAndAccessibilityTest(unittest.TestCase):
    def test_wcag_aa_accents_touch_targets_sticky_toc_and_motion(self):
        css = (build.ROOT / 'style.css').read_text(encoding='utf-8')
        forest = re.search(r':root\{[^}]*--accent:(#[0-9a-fA-F]{6})', css).group(1)
        ikb = re.search(r':root\{[^}]*--ikb:(#[0-9a-fA-F]{6})', css).group(1)
        coral = re.search(r':root\{[^}]*--coral:(#[0-9a-fA-F]{6})', css).group(1)
        violet = re.search(r':root\{[^}]*--violet:(#[0-9a-fA-F]{6})', css).group(1)
        ink = re.search(r':root\{[^}]*--ink:(#[0-9a-fA-F]{6})', css).group(1)
        muted = re.search(r':root\{[^}]*--muted:(#[0-9a-fA-F]{6})', css).group(1)
        flagship = re.search(r'\.flagship-phase\{[^}]*color:(#[0-9a-fA-F]{6})', css).group(1)
        self.assertEqual(flagship.lower(), '#002fa7')
        self.assertEqual(forest.lower(), '#002fa7')
        self.assertNotIn('html[data-accent=', css)
        self.assertNotIn('.accent-dot', css)
        for name, hex_color in (
            ('accent', forest), ('ikb', ikb), ('coral', coral),
            ('violet', violet), ('ink', ink), ('muted', muted),
            ('flagship-phase', flagship),
        ):
            for surface in ('#fafaf8', '#f2f2ef', '#ffffff'):
                with self.subTest(token=name, surface=surface):
                    self.assertGreaterEqual(_contrast_ratio(hex_color, surface), 4.5)
        self.assertIn('min-height:44px', css)
        self.assertIn('cubic-bezier(0.23,1,0.32,1)', css)
        self.assertIn('transform:scale(0.97)', css)
        self.assertIn('@media(hover:hover) and (pointer:fine)', css)
        self.assertIn('@media(prefers-reduced-motion:reduce)', css)
        css_no_comments = re.sub(r'/\*.*?\*/', '', css, flags=re.DOTALL)
        self.assertNotIn('transition:all', css_no_comments.replace(' ', ''))
        self.assertNotIn('main:has(>.architecture-figure)>aside{position:static}', css)
        self.assertIn('aside{position:sticky;top:88px;align-self:start;z-index:1;grid-column:1;grid-row:1/span 24', css)
        self.assertIn('main>.architecture-figure{grid-column:2;position:relative;z-index:1', css)
        self.assertIn('main>.kunling-figure{grid-column:2;position:relative;z-index:1', css)
        self.assertIn('grid-template-columns:repeat(auto-fit,minmax(200px,1fr))', css)
        self.assertIn('.portfolio-page .selected-project-list{grid-template-columns:repeat(2,minmax(0,1fr))', css)
        self.assertIn('.diagram-scroll-frame{width:100%;max-width:100%;min-width:0;overflow-x:auto', css)
        self.assertIn('min-width:780px', css)

    def test_portfolio_repos_have_public_links_and_figures_prevent_iframe_hijack(self):
        profile = json.loads((build.ROOT / 'portfolio.json').read_text(encoding='utf-8'))
        self.assertEqual(profile['release_highlight']['href'],
                         'https://github.com/Spartina-Technology/agent-continue/releases')
        for project in profile['projects']:
            with self.subTest(project=project['id']):
                self.assertGreaterEqual(len(project['links']), 1)
                self.assertNotIn(project['id'], ('artisk', 'ecommerce-agents', 'lead-qualification'))

        ac_html = (build.ROOT / 'figures/agent-continue-architecture.html').read_text(encoding='utf-8')
        for layer in ('l6a', 'l6b', 'l6c'):
            self.assertIn(f'data-layer="{layer}"', ac_html)
        self.assertNotIn('data-layer="l6"', ac_html)
        self.assertIn('href="agent-continue-architecture.svg" download', ac_html)
        self.assertIn('href="agent-continue-architecture.drawio" download', ac_html)
        self.assertIn('href="../agent-continue/privacy.html" target="_top"', ac_html)

        fg_html = (build.ROOT / 'figures/forge-docs-workflow.html').read_text(encoding='utf-8')
        self.assertIn('href="forge-docs-workflow.svg" download', fg_html)
        self.assertIn('href="forge-docs-workflow.drawio" download', fg_html)
        self.assertIn('href="../index.html#projects" target="_top"', fg_html)

    def test_dist_enforces_unified_nav_accent_script_zero_tofu_arrows_and_zero_ip_leaks(self):
        build.build()
        dist = build.ROOT / 'dist'
        nav_pages = [
            'index.html', 'atlas.html', 'agent-continue.html', 'agent-continue-blog.html',
            'agent-continue/index.html', 'agent-continue/privacy.html',
            'blog.html', 'journal.html', 'browser-rag/index.html',
            *(p.name for p in sorted(dist.glob('0[1-9]-*.html'))),
            *(p.name for p in sorted(dist.glob('10-*.html'))),
            *(p.name for p in sorted(dist.glob('blog-*.html'))),
            *(f'projects/{p.name}' for p in sorted((dist / 'projects').glob('*.html'))),
        ]
        expected_nav = ['Projects', 'Project map', 'Browser labs', 'Engineering notes']
        for rel in nav_pages:
            html = (dist / rel).read_text(encoding='utf-8')
            with self.subTest(page=rel):
                extractor = MainNavExtractor()
                extractor.feed(html)
                self.assertEqual(extractor.labels, expected_nav, f'Nav mismatch in {rel}')
                prefix = '../' if '/' in rel else ''
                home = '' if rel == 'index.html' else prefix + 'index.html'
                self.assertEqual(extractor.hrefs, [
                    home + '#projects', prefix + 'atlas.html', home + '#demo', prefix + 'blog.html',
                ])
                self.assertEqual(len(extractor.current_links), 0 if rel == 'index.html' else 1)
                self.assertNotIn('\u2197', html, f'Unexpected U+2197 in {rel}')

        rag_index = (dist / 'browser-rag/index.html').read_text(encoding='utf-8')
        self.assertRegex(rag_index, r'<script type="module" src="\.\./portfolio-demo\.mjs\?v=[0-9a-f]{16}"></script>')

        for rel in ('figures/agent-continue-architecture.html', 'figures/forge-docs-workflow.html'):
            self.assertNotIn('\u2197', (dist / rel).read_text(encoding='utf-8'), rel)

        ip_pattern = re.compile(r'(?:\(\.(?:18|15|141)\)|(?<![p\d.])\.(?:18|15|141)(?:/|\b(?!rem|em|px|s|ms)))')
        for path in dist.rglob('*'):
            if not path.is_file():
                continue
            if path.suffix in {'.html', '.svg', '.drawio', '.py', '.mjs', '.js', '.json'}:
                if path.name.endswith('.archify.html'):
                    continue
                content = path.read_text(encoding='utf-8', errors='ignore')
                self.assertIsNone(ip_pattern.search(content), f'Internal IP leak in {path.relative_to(dist)}')
                self.assertNotIn('EasyConnect', content, f'Internal VPN leak in {path.relative_to(dist)}')


if __name__ == '__main__':
    unittest.main()
