"""Build the printable map and its editable scene from the public agent graph.

Run python scripts/refresh-orbit.py [--check]. No site build or network is needed.
"""
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

ROOT = Path(__file__).resolve().parents[1]
SHOWCASE = ROOT / 'showcase'
PAPER = '#fbfaf8'
INK = '#202734'
PROJECT_BASE = 'https://1235357.github.io/'
# The links and titles come from the graph. Each short action describes a real
# comparison on the front page. A new primary project needs an editorial choice.
ACTIONS = {
    'agent-continue': 'Trace a stalled command',
    'qwen-tool-call-controller': 'Check the calculation',
    'forge-docs': 'Compare two manuals',
    'agent-review': 'Check both proposals',
    'weflow-harness': 'Change who asks',
    'nvidia-rag': 'Check the year',
}
# Short pen strokes in a local coordinate system around each planet.
ICONS = {
    'agent-continue': [
        [(-31, 19), (-32, -21), (31, -22), (32, 20), (-31, 19)],
        [(-31, -10), (31, -11)], [(-22, -16), (-19, -16)],
        [(-13, -16), (-11, -16)], [(-16, -3), (-7, 4), (-15, 11)],
        [(-1, 11), (14, 10)],
    ],
    'qwen-tool-call-controller': [
        [(-18, -20), (-25, -18), (-25, -5), (-32, 0), (-25, 4), (-24, 18), (-17, 20)],
        [(17, -20), (25, -17), (24, -5), (32, 0), (25, 5), (25, 17), (18, 20)],
        [(-15, -4), (-2, -4)], [(-8, -11), (-8, 3)],
        [(4, 1), (16, 1)], [(4, 9), (16, 9)],
    ],
    'forge-docs': [
        [(-32, -18), (-16, -21), (0, -15), (14, -21), (32, -19), (32, 16),
         (15, 14), (0, 21), (-17, 14), (-32, 16), (-32, -18)],
        [(0, -15), (0, 20)], [(-24, -9), (-16, -10), (-8, -7)],
        [(-24, 0), (-16, -1), (-8, 2)], [(8, -7), (17, -10), (24, -10)],
        [(9, 3), (14, 7), (24, -2)],
    ],
    'agent-review': [
        [(-30, -21), (12, -22), (12, -5)], [(-5, 6), (-14, 6), (-24, 14),
         (-23, 6), (-31, 6), (-30, -21)],
        [(-20, -11), (-2, -11)], [(-20, -3), (-12, -3)],
        [(-5, -5), (31, -6), (31, 18), (24, 17), (24, 25), (13, 17),
         (-5, 18), (-5, -5)], [(5, 3), (21, 3)], [(5, 10), (14, 10)],
    ],
    'weflow-harness': [
        [(-9, 15), (-16, 15), (-26, 23), (-25, 15), (-32, 14), (-32, -20),
         (14, -21), (15, -14)], [(-23, -10), (-3, -11)], [(-23, -1), (-9, -1)],
        [(0, 0), (30, -1), (30, 22), (0, 22), (0, 0)],
        [(6, -1), (6, -9), (10, -14), (18, -15), (24, -10), (24, -1)],
        [(15, 8), (15, 14)],
    ],
    'nvidia-rag': [
        [(-30, 22), (-31, -21), (30, -22), (31, 21), (-30, 22)],
        [(-30, -9), (30, -10)], [(-31, 5), (31, 5)], [(-10, -21), (-10, 22)],
        [(10, -21), (10, 21)], [(15, -3), (16, 0), (25, -5)],
        [(-4, 14), (5, 13)],
    ],
}


def source():
    raw = (SHOWCASE / 'universe-graph.js').read_text(encoding='utf8')
    prefix = 'window.knowledgeUniverse = '
    if not raw.startswith(prefix):
        raise ValueError('Expected the public knowledgeUniverse assignment.')
    return json.loads(raw[len(prefix):].strip().removesuffix(';'))


def groups(data):
    """Use direct star edges, including review's handoff edge, not cluster names."""
    planets = {item['id']: item for item in data['planets']}
    if len(data['planets']) != 6 or set(planets) != ACTIONS.keys():
        raise ValueError('Update the six project actions for the current homepage.')
    pairs = []
    for star in data['trinaryStars']:
        targets = {e['to'] for e in data['edges'] if e['from'] == star['id']}
        projects = [planets[k] for k in ACTIONS if k in targets]
        if len(projects) != 2:
            raise ValueError(f"Expected two flagship projects for {star['id']}.")
        for p in projects:
            if not re.fullmatch(r'projects/[a-z0-9-]+\.html', p['href']):
                raise ValueError('Only local public case studies belong in the map.')
        pairs.append((star, projects))
    if len(pairs) != 3 or {p['id'] for _, row in pairs for p in row} != ACTIONS.keys():
        raise ValueError('Each flagship needs exactly one direct skill edge.')
    return pairs


def number(value):
    return round(value, 2)


def index(i):
    # Excalidraw's ascending fractional keys use base-62 digits.
    alphabet = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    if i < 62:
        return 'a' + alphabet[i]
    hi, lo = divmod(i - 62, 62)
    return 'b' + alphabet[hi] + alphabet[lo]


def scene(data):
    items = []

    def add(key, shape, x, y, w, h, stroke, *, fill='transparent', width=3,
            group=None, opacity=100, link=None, **attrs):
        i = len(items)
        items.append(dict(
            id=key, type=shape, x=number(x), y=number(y), width=number(w), height=number(h),
            angle=0, strokeColor=stroke, backgroundColor=fill, fillStyle='solid',
            strokeWidth=width, strokeStyle='solid', roughness=0.8, opacity=opacity,
            groupIds=[group] if group else [], frameId=None, index=index(i), roundness=None,
            seed=6077 + i * 137, version=1, versionNonce=8219 + i * 109,
            isDeleted=False, boundElements=None, updated=1, link=link, locked=False, **attrs,
        ))

    def line(key, points, color, **style):
        x, y = points[0]
        xs, ys = zip(*points)
        add(key, 'line', x, y, max(xs)-min(xs), max(ys)-min(ys), color,
            points=[[number(px-x), number(py-y)] for px, py in points],
            lastCommittedPoint=None, startBinding=None, endBinding=None,
            startArrowhead=None, endArrowhead=None, **style)

    def text(key, label, x, y, width, size, color, group, link=None):
        add(key, 'text', x - width/2, y - size*0.6, width, size*1.2, color,
            group=group, link=link, text=label, originalText=label, fontSize=size,
            fontFamily=2, textAlign='center', verticalAlign='middle',
            containerId=None, autoResize=False, lineHeight=1.2)

    for row, (star, pair) in enumerate(groups(data)):
        y = 65 + 181 * row
        color, wash, ink = star['color'], star['pigment'], star['labelInk']
        key = star['id']
        # A pair of curved strokes connects the projects to a common skill.
        for side, project in enumerate(pair):
            x = 190 if side == 0 else 730
            direction = 1 if side == 0 else -1
            n = 2 * row + side + 1
            pid = project['id']
            points = [(x+direction*(54+159*t/20),
                       y+4+(1 if (row+side) % 2 else -1)*20*math.sin(math.pi*t/20))
                      for t in range(21)]
            line(f'story-hop-{n}', points, color, width=2.5, opacity=68, group=key)
            mx, my = points[9]
            add(f'story-badge-{n}', 'ellipse', mx-5, my-5, 10, 10, color,
                fill=PAPER, width=2.5, group=key)
            add('orbit-'+pid, 'ellipse', x-46, y-35, 92, 71, 'transparent',
                fill=wash, group=pid)
            # A short, tilted orbit echoes the rotating map without motion.
            sweep = [(x + direction * 48 * math.cos(t/10), y + 37 * math.sin(t/10))
                     for t in range(27, 43)]
            line('trail-'+pid, sweep, color, width=2.5, group=pid)
            for j, stroke in enumerate(ICONS[pid]):
                line(f'icon-{pid}-{j}', [(x+a, y+b) for a, b in stroke],
                     color, width=3.4, group=pid)
            text('lbl-'+pid, project['title'], x, y+62, 352, 31, INK,
                 pid, PROJECT_BASE + project['href'])
            text('action-'+pid, ACTIONS[pid], x, y+101, 350, 28, ink, pid)

        # Draw the three suns with an offset wash and slightly uneven rays.
        add('sun-barycenter' if row == 1 else 'wash-'+key, 'ellipse',
            428, y-28, 68, 65, 'transparent', fill=wash, group=key)
        add(key, 'ellipse', 427, y-30, 66, 66, color, width=3, group=key)
        for k in range(12):
            angle = (k/6 + .045)*math.pi
            r = 48 + (k % 3) * 3
            line(f'ray-{key}-{k}', [(460+d*math.cos(angle), y+3+d*math.sin(angle))
                                    for d in (40, r)], color, width=2.8, group=key)
        text('sym-'+key, star['symbol'], 460, y+2, 56, 42, ink, key)
        text('legend-'+key, star['shortLabel'].split('·')[-1].strip(),
             460, y+92, 170, 34, ink, key)

    return dict(type='excalidraw', version=2, source='https://excalidraw.com', elements=items,
                appState=dict(viewBackgroundColor=PAPER, exportBackground=True,
                              exportWithDarkMode=False, exportEmbedScene=False), files={})


def svg(data, drawing):
    """Use one set of labels and coordinates for SVG and the editable scene."""
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 560" width="920" height="560"'
        ' role="group" aria-labelledby="map-title map-desc">',
        '<!-- svg-source:excalidraw -->',
        '<title id="map-title">Six AI agent projects by skill</title>',
        '<desc id="map-desc">Each row connects two projects to one engineering skill. '
        'Open a project name to read its case study.</desc>',
        '<style>text{font-family:Arial,Helvetica,sans-serif} .label{font-family:Georgia,serif;'
        'font-weight:700} .skill{font-weight:700} a:focus .label,a:hover .label{text-decoration:underline}</style>',
        '<rect width="920" height="560" fill="'+PAPER+'"/>',
    ]

    def render(e):
        x, y, w, h = (e[s] for s in ('x', 'y', 'width', 'height'))
        color = e['strokeColor']
        key = e['id']
        if e['type'] == 'text':
            size = e['fontSize']
            cls = 'label' if key.startswith('lbl-') else 'skill' if key.startswith('legend-') else 'note'
            baseline = number(y+h/2+size*.34)
            return (f'<text id="{key}" class="{cls}" x="{number(x+w/2)}" y="{baseline}" '
                    f'text-anchor="middle" font-size="{size}" fill="{color}">{escape(e["text"])}</text>')
        style = (f'stroke="{color}" stroke-width="{e["strokeWidth"]}" '
                 f'fill="{e["backgroundColor"]}" opacity="{e["opacity"]/100:g}"')
        if e['type'] == 'ellipse':
            return (f'<ellipse id="{key}" cx="{number(x+w/2)}" cy="{number(y+h/2)}" '
                    f'rx="{w/2}" ry="{h/2}" {style}/>')
        points = ' '.join(f'{number(x+dx):g},{number(y+dy):g}' for dx, dy in e['points'])
        return (f'<polyline id="{key}" points="{points}" stroke-linecap="round" '
                f'stroke-linejoin="round" {style}/>')

    def group(key):
        parts.extend(render(e) for e in drawing['elements'] if key in e['groupIds'])

    for star, pair in groups(data):
        # These groups preserve the same skill and path labels as the graph.
        parts.append(f'<g data-core="{star["id"]}"><title>TRINARY CORE · {escape(star["shortLabel"])}</title>')
        group(star['id'])
        parts.append('</g>')
        for p in pair:
            label = p['title'] + '. ' + ACTIONS[p['id']]
            parts.append(f'<a href={quoteattr(p["href"])} aria-label={quoteattr(label)}>'
                         f'<title>STORYLINE · {escape(label)}</title>')
            group(p['id'])
            parts.append('</a>')
    return '\n'.join(parts + ['</svg>', ''])


def outputs():
    graph = source()
    drawing = scene(graph)
    return {
        SHOWCASE / 'orbit.excalidraw': json.dumps(drawing, ensure_ascii=False, indent=1) + '\n',
        SHOWCASE / 'orbit.svg': svg(graph, drawing),
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Report stale outputs without writing them.')
    args = parser.parse_args()
    for path, value in outputs().items():
        if args.check:
            if path.read_text(encoding='utf8') != value:
                raise SystemExit(f'Run {Path(__file__).name} to refresh {path.name}.')
        else:
            path.write_text(value, encoding='utf8', newline='\n')
