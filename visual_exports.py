"""Version-bound static SVG exports of the actual inline visual panels."""
import base64
import re,json,hashlib
from pathlib import Path
from xml.etree import ElementTree as ET
from html.parser import HTMLParser
import textwrap
from editable_diagrams import editable_scene


class _Legends(HTMLParser):
    """Retain reader-visible qualifications when a panel leaves its page."""
    def __init__(self, html):
        super().__init__()
        self.depth = 0
        self.parts = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if self.depth:
            self.depth += 1
        elif "visual-legend" in dict(attrs).get("class", "").split():
            self.depth = 1

    def handle_endtag(self, tag):
        if self.depth:
            self.depth -= 1
            if not self.depth:
                self.parts.append(" ")

    def handle_data(self, data):
        if self.depth:
            self.parts.append(data)


def write_exports(html, name, spec, output, style):
    # Include the portable diagram styles and the pinned open display font.
    style = '\n'.join(selector.strip()+'{'+body+'}' for selector,body in re.findall(r'([^{}]+)\{([^{}]*)\}',style) if ('owned-panel' in selector or 'flow-panel' in selector or '.v-' in selector) and '@' not in selector and 'url(' not in body and '@import' not in body)
    style=style.replace('font:16px var(--ui)', "font-family:'Atkinson Hyperlegible Next',Arial,sans-serif;font-size:16px")
    if 'var(' in style or '@font-face' in style: raise ValueError('Export CSS must use explicit portable values')
    fonts = Path(__file__).resolve().parent / "assets" / "typography"
    font = base64.b64encode((fonts / "AtkinsonHyperlegibleNext-Variable.woff2").read_bytes()).decode("ascii")
    license_text = (fonts / "AtkinsonHyperlegibleNext-OFL.txt").read_text(encoding="utf-8")
    style = ("@font-face{font-family:'Atkinson Hyperlegible Next';font-weight:200 800;"
             f"src:url(data:font/woff2;base64,{font}) format('woff2');}}\n" + style)
    digest=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()
    panels=re.findall(r'<svg\b.*?</svg>',html,re.S)
    entries=[]
    context=" ".join("".join(_Legends(html).parts).split())
    for index,panel in enumerate(panels,1):
        layout=hashlib.sha256(panel.encode()).hexdigest()
        filename=f'{name}-panel-{index}-{layout[:10]}.svg'
        viewbox=re.search(r'viewBox="0 0 (\d+) (\d+)"',panel)
        if not viewbox: raise ValueError('Export needs explicit dimensions')
        width,height=map(int,viewbox.groups())
        original_height = height
        # Parse the inline SVG before adding export-only dimensions. Replacing the
        # root text added a second style attribute to sequence panels, producing
        # invalid XML that forgiving raster renderers could silently accept.
        root = ET.fromstring(panel)
        root.set('xmlns', 'http://www.w3.org/2000/svg')
        if context:
            # A separately downloaded panel must keep the historical/proposed
            # status and arrow/reference legend that qualified it on the page.
            lines = textwrap.wrap(context, max(20, (width-32)//8),
                                  break_long_words=False, break_on_hyphens=False)
            height += 34 + 22*len(lines)
            root.set('viewBox', f'0 0 {width} {height}')
            desc = ET.SubElement(root, 'desc', {'id': f'{name}-export-context-{index}'})
            desc.text = context
            root.set('aria-describedby', desc.get('id'))
            footer = ET.SubElement(root, 'g', {'data-export-context': 'true'})
            ET.SubElement(footer, 'rect', {'x':'0','y':str(original_height),
                'width':str(width),'height':str(height-original_height),'fill':'#fff'})
            caption = ET.SubElement(footer, 'text', {'x':'16','y':str(original_height+24),
                'style':"font-family:'Atkinson Hyperlegible Next',Arial,sans-serif;font-size:16px;font-weight:400;fill:#182b45;text-anchor:start"})
            for line_index, line in enumerate(lines):
                ET.SubElement(caption, 'tspan', {'x':'16','dy':str(0 if line_index==0 else 22)}).text=line
        root.set('width', str(width))
        root.set('height', str(height))
        inline_style = root.get('style', '').strip().rstrip(';')
        root.set('style', (inline_style+';' if inline_style else '') +
                 f'width:{width}px;height:{height}px;max-width:none')
        exported_style = ET.Element('style')
        exported_style.text = style
        root.insert(0, exported_style)
        root.insert(0, ET.Element('metadata', {'id': 'atkinson-font-license'}))
        root[0].text = license_text
        svg = ET.tostring(root, encoding='unicode')
        filename=f'{name}-panel-{index}-{layout[:10]}-{hashlib.sha256(svg.encode()).hexdigest()[:10]}.svg'
        (output/filename).write_bytes(svg.encode('utf-8'))
        scene = editable_scene(root, f'{name}-panel-{index}')
        editable = filename.removesuffix('.svg') + '.excalidraw'
        (output / editable).write_bytes(scene)
        entries.append({'file':filename,'source_digest':digest,'layout_digest':layout,'svg_sha256':hashlib.sha256(svg.encode()).hexdigest(),'width':width,'height':height,'panel_height':original_height,'export_context':context,'style_digest':hashlib.sha256(style.encode()).hexdigest(),'font':'Atkinson Hyperlegible Next WOFF2 embedded with SIL Open Font License'})
        entries[-1].update(editable_file=editable, editable_sha256=hashlib.sha256(scene).hexdigest())
    (output/(name+'-exports.json')).write_text(json.dumps(entries,indent=2),encoding='utf-8')
    links = ' · '.join(
        f'<a href="figures/{x["file"]}">Panel {i}</a> '
        f'(<a download href="figures/{x["editable_file"]}">Excalidraw {i}</a>)'
        for i, x in enumerate(entries, 1)
    )
    return (f'<p class="visual-export-links">SVG panels: {links} · '
            f'<a href="figures/{name}-exports.json">Version mapping</a></p>')
