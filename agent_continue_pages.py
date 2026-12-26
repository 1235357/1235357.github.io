"""Compatibility pages for product bookmarks saved before the move to Spartina."""

from base64 import b64encode
from hashlib import sha256
from html import escape
import json


PRODUCT = 'https://spartina-technology.github.io/agent-continue/'
PRIVACY = PRODUCT + 'privacy.html'
CASE = 'https://1235357.github.io/projects/agent-continue.html'

# Keys belong to the old public routes. Values are fixed, public URLs. Never
# copy an incoming search string, fragment or referrer to the new origin.
GUIDE_SECTIONS = {
    'ac-hero-title': 'Agent Continue',
    'ac-sub-title': 'Browser extension',
    'ac-arch-title': 'How requests reach Windows',
    'ac-steps-title': 'Connection checks',
    'ac-tools-title': 'Tools on a locked PC',
}
POLICY_SECTIONS = {
    'ac-priv-title': 'Privacy and data handling',
    'core-guarantees-heading': 'Privacy overview',
    'privacy-content': 'Full policy',
    'data-flow': 'Data flow',
    'stored-data': 'Stored data',
    'hidden-text-is-not-encryption': 'Hidden text',
    'imports-and-exports': 'Imports and exports',
    'diagnostic-log-export': 'Diagnostic logs',
    'optional-windows-access-and-approvals': 'Windows access',
    'windows-transport-and-runtime-credentials': 'Windows credentials',
    'windows-telemetry-logs-and-durable-records': 'Windows logs',
    'permissions': 'Permissions',
    'pause-and-deletion': 'Pause and deletion',
    'developer-and-support': 'Support',
    'release-specific-privacy-notes': 'Release notes',
}


def _fallback_links(url, sections):
    return ''.join(
        f'<a rel="noreferrer" href="{url}#{slug}">{escape(label)}</a>'
        for slug, label in sections.items()
    )


def _redirect(*, policy=False):
    default = PRIVACY if policy else PRODUCT
    title = 'Agent Continue privacy policy' if policy else 'Agent Continue guide'
    targets = {
        '#main-content': default + '#main-content',
        **{'#' + slug: PRODUCT + '#' + slug for slug in GUIDE_SECTIONS},
        **{'#' + slug: PRIVACY + '#' + slug for slug in POLICY_SECTIONS},
    }
    # A Map has no inherited keys. Decode just once to handle escaped legacy
    # anchors. An invalid escape or an unknown key uses the page's own index.
    routes = json.dumps(list(targets.items()), separators=(',', ':'))
    script = f"""(() => {{
  const targets = new Map({routes});
  let fragment = '';
  try {{ fragment = decodeURIComponent(location.hash); }} catch {{}}
  location.replace(targets.get(fragment) || {json.dumps(default)});
}})();"""
    digest = b64encode(sha256(script.encode('utf-8')).digest()).decode('ascii')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-{digest}'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#fbfaf8">
<meta name="robots" content="noindex">
<title>{title} · Spartina Technology</title>
<link rel="canonical" href="{default}">
<script>{script}</script>
<style>
body {{ color: #201f1b; background: #fbfaf8; margin: 0; font: 1rem/1.6 system-ui, sans-serif; }}
main {{ max-width: 42rem; margin: 8vh auto; padding: 0 1.4rem; overflow-wrap: anywhere; }}
h1 {{ font: 500 clamp(2rem, 6vw, 3.5rem)/1.1 Georgia, serif; margin: 0 0 1rem; }}
a {{ color: #002fa7; text-underline-offset: .2em; display: inline-block; padding: .65rem 0; }}
a:focus-visible, summary:focus-visible {{ outline: 3px solid #002fa7; outline-offset: 3px; }}
nav {{ border-top: 1px solid #c7c4c0; margin: 1rem 0; padding: .6rem 0; }}
details {{ padding: .35rem 0; }}
summary {{ cursor: pointer; font-weight: 600; padding: .65rem 0; }}
details a {{ margin-right: 1.25rem; }}
</style>
</head>
<body>
<main id="main-content">
<h1>{title}</h1>
<p>Spartina Technology now hosts the guide and privacy policy.</p>
<a rel="noreferrer" href="{default}"><strong>Open the {title}</strong></a>
<nav aria-label="Agent Continue sections">
<details><summary>Product guide</summary>{_fallback_links(PRODUCT, GUIDE_SECTIONS)}</details>
<details><summary>Privacy policy</summary>{_fallback_links(PRIVACY, POLICY_SECTIONS)}</details>
</nav>
<a rel="noreferrer" href="{CASE}">Return to the project case</a>
</main>
</body>
</html>'''


# Keep the original render signatures for build.py and older local callers.
def render_agent_continue_showcase(*, public_release=False, stylesheet_href='style.css',
                                  demo_script_href='portfolio-demo.mjs',
                                  has_arch_figure=False, has_agent_continue_blog=False):
    return _redirect()


def render_agent_continue_home(*, public_release=False, stylesheet_href='../style.css',
                               demo_script_href='../portfolio-demo.mjs',
                               has_agent_continue_blog=False):
    return _redirect()


def render_agent_continue_privacy(*, public_release=False, stylesheet_href='../style.css',
                                  demo_script_href='../portfolio-demo.mjs'):
    return _redirect(policy=True)
