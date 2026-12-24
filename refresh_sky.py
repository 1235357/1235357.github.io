"""Pin a small public reading index for the map and rebuild universe-graph.js."""
import json
from pathlib import Path
import re
import sys

from build_universe_graph import write_universe_graph


def snapshot(path):
    raw = (path/'notes/network.js').read_text(encoding='utf8')
    graph = json.loads(raw.split(' = ',1)[1])
    data = []
    for name, item in graph.items():
        if not re.fullmatch(r'[a-zA-Z0-9_-]+\.html',name) or item['n'] != len(data)+1:
            raise ValueError(name)
        data.append(dict(url=name,title=item['title'],part=item['part'],intro=item['intro'],
                         next=[graph[dest]['n'] for dest in item['out']]))
    return 'window.knowledgeNotes = '+json.dumps(data,ensure_ascii=False,indent=1)+';\n'


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    # Compare shared public diagrams before updating the reading index.
    handbook = Path(sys.argv[1])/'notes/figures'
    if not handbook.is_dir():
        raise FileNotFoundError(handbook)
    mismatches = []
    for local in sorted((root/'figures').iterdir()):
        peer = handbook/local.name
        if local.suffix in {'.svg', '.excalidraw'} and peer.is_file():
            if local.read_text(encoding='utf8') != peer.read_text(encoding='utf8'):
                mismatches.append(local.name)
    if mismatches:
        raise ValueError('Review differing handbook diagrams: ' + ', '.join(mismatches))
    sky_index = root/'showcase/sky-index.js'
    sky_index.write_text(snapshot(Path(sys.argv[1])),encoding='utf8',newline='\n')
    write_universe_graph(sky_index, root/'showcase/universe-graph.js')
