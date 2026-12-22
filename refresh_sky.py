"""Pin a small public reading index for the map. Run with the handbook checkout."""
import json
from pathlib import Path
import re
import sys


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
    (Path(__file__).resolve().parent/'showcase/sky-index.js').write_text(
        snapshot(Path(sys.argv[1])),encoding='utf8',newline='\n')
