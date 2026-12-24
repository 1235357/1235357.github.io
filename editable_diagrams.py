"""Build native Excalidraw sidecars for the two diagram dialects used on this site.

The interactive page and each published panel are separate drawings. They often
use different labels and routing. Preserve their geometry and public scope notes
individually. Grids, decorative icons and crossover halos are presentation only.
"""
from collections import Counter
from hashlib import sha256
import json
from math import pi
import re
import textwrap
from xml.etree import ElementTree as ET


# The standard Helvetica/Arial advances in thousandths of an em. Font family 2
# is the site's existing Excalidraw sans-serif choice. Keep newlines editable.
_ADVANCE = dict(zip(
    (chr(i) for i in range(32, 127)),
    (278,278,355,556,556,889,667,191,333,333,389,584,278,333,278,278,
     556,556,556,556,556,556,556,556,556,556,278,278,584,584,584,556,
     1015,667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,
     667,778,722,667,611,722,667,944,667,667,611,278,278,278,469,556,
     333,556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,
     556,556,333,500,278,556,500,722,500,500,500,334,260,334,584),
    strict=True,
))
_ADVANCE.update({'·': 278, '–': 556, '—': 1000, '→': 1000, '’': 222})
_SIZES = {'v-node-title': 18, 'v-panel-title': 18, 'vf-title': 18,
          'sq-title': 20, 'sq-role': 17, 'sq-message': 18, 'sq-note': 17}
_INK = '#182b45'
_BLUE = '#3155a3'
_PALETTE = {
    'c-backend': ('#2255a1', '#edf4ff'), 'c-frontend': ('#1b6c59', '#eaf8f3'),
    'c-database': ('#76448a', '#faf2fc'), 'c-external': ('#4a6175', '#f3f6f8'),
    'c-security': ('#a04327', '#fff4e9'), 'c-messagebus': ('#896019', '#fff8db'),
    'c-cloud': ('#23637c', '#e7f7fa'), 'c-lane': ('#abbdd0', '#f6f9fc'),
    'c-region': ('#92abc6', '#f7faff'), 'c-mask': ('transparent', '#ffffff'),
    'vf-port': ('#28705a', '#eef5f0'), 'v-port': ('#607898', '#edf2ff'),
    'v-badge': ('#ffffff', '#254b9a'),
}


def _path_points(node):
    """Archify stores the bends before rounding. Panels use H/V or L segments."""
    if node.get('data-composition-points'):
        return [tuple(map(float, point.split(','))) for point in
                node.get('data-composition-points').split(';')]
    d = node.get('d', '')
    tokens = re.findall(r'[MLHVZ]|-?\d+(?:\.\d+)?', d)
    if not tokens or ''.join(tokens) != re.sub(r'[\s,]', '', d):
        raise ValueError(f'Unsupported drawing path {d!r}')
    points = []
    numbers = iter(tokens)
    for command in numbers:
        if command in ('M', 'L'):
            points.append((float(next(numbers)), float(next(numbers))))
        elif command == 'H':
            points.append((float(next(numbers)), points[-1][1]))
        elif command == 'V':
            points.append((points[-1][0], float(next(numbers))))
        elif command == 'Z':
            points.append(points[0])
        else:
            raise ValueError(f'Unsupported drawing segment {command!r}')
    return points


def _direction(attrs):
    def field(key):
        return attrs.get('data-edge-' + key) or attrs.get('data-composition-edge-' + key)
    return {'id': field('id') or attrs.get('data-edge') or attrs.get('data-message'),
            'from': field('from') or attrs.get('data-from'),
            'to': field('to') or attrs.get('data-to')}


def editable_scene(root, name, *, spec=None):
    """Produce deterministic native objects. Do not include editor or page scripts."""
    elements = []
    width, height = map(float, root.get('viewBox').split()[-2:])

    def key(value):
        return sha256(f'{name}/{value}'.encode()).hexdigest()[:16]

    def add(kind, x, y, w, h, group, stroke, background='transparent', **extra):
        uid = key(len(elements))
        elements.append({
            'id': uid, 'type': kind, 'x': round(x, 3), 'y': round(y, 3),
            'width': round(w, 3), 'height': round(h, 3), 'angle': 0,
            'strokeColor': stroke, 'backgroundColor': background, 'fillStyle': 'solid',
            'strokeWidth': 1, 'strokeStyle': 'solid', 'roughness': 0, 'opacity': 100,
            'groupIds': [group] if group else [], 'frameId': None, 'roundness': None,
            'seed': int(uid[:7], 16), 'version': 1, 'versionNonce': int(uid[7:14], 16),
            'isDeleted': False, 'boundElements': None, 'updated': 1, 'link': None,
            'locked': False, **extra,
        })

    def label(text, x, y, size, group=None, middle=False, vertical=False, color=_INK, mask=False):
        if not text.strip():
            return
        w = sum(_ADVANCE.get(c, 650) for c in text) * size / 1000
        h = 1.15 * size
        if vertical:
            x, y = x - w / 2, y - h / 2
        else:
            x, y = x - w / 2 if middle else x, y - size * .9
        if mask:
            add('rectangle', x-2, y, w+4, h, group, 'transparent', '#ffffff')
        add('text', x, y, w, h, group, color, text=text, originalText=text,
            autoResize=True, fontSize=size, fontFamily=2, lineHeight=1.15,
            textAlign='center' if middle else 'left', verticalAlign='top',
            containerId=None, angle=pi / 2 if vertical else 0)

    def draw(node, group=None, context=None):
        tag = node.tag.rsplit('}', 1)[-1]
        style = node.get('class', '')
        if (tag in ('title', 'desc', 'defs', 'style', 'metadata') or
                'semantic-sigil' in style or node.get('fill') == 'url(#grid)' or
                node.get('data-graph-role') == 'automatic-crossover-underlay'):
            return
        if node.get('transform'):
            raise ValueError(f'Unexpected transform in {name}')
        if tag in ('g', 'svg'):
            if tag == 'g':
                group = key(f'group-{len(elements)}')
            for child in node:
                draw(child, group, node.attrib)
            return
        if tag == 'text':
            size = float(node.get('font-size', _SIZES.get(style, 16)))
            centered = node.get('text-anchor', 'middle' if not spec and style else 'start') == 'middle'
            color = '#ffffff' if style == 'v-badge-text' else _INK
            if style in ('t-edge-emphasis', 'vf-title', 'v-panel-title', 'sq-title'):
                color = '#204f96'
            if style in ('t-edge-security', 't-security'):
                color = '#923c22'
            y = float(node.get('y'))
            for line in list(node) or [node]:
                x = float(line.get('x', node.get('x')))
                y = float(line.get('y', y)) + float(line.get('dy', 0))
                label(line.text or '', x, y, size, group, centered,
                      node.get('writing-mode') == 'vertical-rl', color,
                      mask=not spec and ('data-edge' in context or 'data-message' in context))
            return
        if tag in ('rect', 'circle'):
            stroke, fill = _PALETTE.get(style, (_BLUE if style else 'transparent', '#ffffff'))
            if tag == 'rect':
                x, y, w, h = (float(node.get(k)) for k in ('x', 'y', 'width', 'height'))
            else:
                r = float(node.get('r'))
                x, y = float(node.get('cx')) - r, float(node.get('cy')) - r
                w = h = 2 * r
                if not style:
                    fill = _BLUE
            add('rectangle' if tag == 'rect' else 'ellipse', x, y, w, h, group,
                node.get('stroke', stroke), node.get('fill', fill),
                roundness={'type': 3, 'value': float(node.get('rx'))} if node.get('rx') else None)
            return
        if tag not in ('path', 'line'):
            raise ValueError(f'Unsupported drawing element {tag} in {name}')
        points = (_path_points(node) if tag == 'path' else
                  [(float(node.get('x' + i)), float(node.get('y' + i))) for i in ('1', '2')])
        x, y = points[0]
        dx, dy = zip(*points)
        arrow = bool(node.get('marker-end'))
        dashed = bool(node.get('stroke-dasharray')) or style in (
            'a-dashed', 'sq-line sq-return', 'sq-life', 'v-boundary')
        color = '#a04327' if 'security' in style else '#71859b' if dashed else _BLUE
        edge = _direction({**(context or {}), **node.attrib})
        add('arrow' if arrow else 'line', x, y, max(dx)-min(dx), max(dy)-min(dy), group,
            color, points=[[round(a-x, 3), round(b-y, 3)] for a, b in points],
            strokeStyle='dashed' if dashed else 'solid', strokeWidth=2 if arrow else 1,
            lastCommittedPoint=None, startBinding=None, endBinding=None,
            startArrowhead=None, endArrowhead='arrow' if arrow else None,
            customData={'edge': edge} if arrow else {})

    if spec:
        meta = spec['meta']
        label(meta['title'], width/2, -38, 22, middle=True, color='#204f96')
        if meta.get('subtitle'):
            label(meta['subtitle'], width/2, -10, 16, middle=True)
    draw(root)
    if spec:
        arcs = next(spec[k] for k in ('connections', 'transitions', 'messages') if k in spec)
        expected = Counter((e['id'], e['from'], e['to']) for e in arcs)
        actual = Counter(tuple(e['customData']['edge'][k] for k in ('id', 'from', 'to'))
                         for e in elements if e['type'] == 'arrow')
        if actual != expected:
            raise ValueError(f'Edges in {name} disagree with the interactive specification')
        # Scope and attribution live in the original cards outside the SVG.
        y = height + 26
        for card in spec.get('cards', ()):
            group = key(f'card-{len(elements)}')
            label(card['title'], 40, y, 18, group, color='#204f96')
            y += 26
            for item in card['items']:
                for line in textwrap.wrap(item, int((width - 100) / 9)):
                    label(line, 40, y, 16, group)
                    y += 22
            y += 14
    scene = {'type': 'excalidraw', 'version': 2, 'source': 'https://excalidraw.com',
             'elements': elements, 'appState': {'viewBackgroundColor': '#ffffff'}, 'files': {}}
    return json.dumps(scene, ensure_ascii=False, separators=(',', ':')).encode('utf-8')


def interactive_scene(html, name, spec):
    match = re.search(r'<svg\b.*?</svg>', html, re.S)
    if not match:
        raise ValueError(f'Missing interactive diagram in {name}')
    return editable_scene(ET.fromstring(match[0]), name, spec=spec)
