"""Build the draft pages into landing/drafts/site without touching landing/src or landing/site.

python3 landing/drafts/build.py

To publish a draft: move its source into landing/src, register it with subpage() in src/build.py,
and rebuild there. Until then links to live pages are absolute so the draft files open anywhere.
"""
import contextlib, importlib.util, io, os, re, sys, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.join(HERE, '..', 'src'), os.path.join(HERE, 'site')
sys.path[:0] = [HERE, SRC]

spec = importlib.util.spec_from_file_location('live_build', os.path.join(SRC, 'build.py'))
live = importlib.util.module_from_spec(spec)
with tempfile.TemporaryDirectory() as tmp:  # the live pages are only built to load the shared parts
    argv, sys.argv = sys.argv, ['build.py', tmp]
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(live)
    sys.argv = argv

import engine_v2, pilot
live.HERE, live.OUT = HERE, OUT
os.makedirs(OUT, exist_ok=True)
live.subpage('engine-v2', {'NODES': engine_v2.nodes(), 'PANES': engine_v2.panes(), 'SPRITE': engine_v2.sprite()})
live.subpage('pilot', pilot.parts(open(os.path.join(HERE, 'pilot.html'), encoding='utf-8').read()))

DRAFTS = {'engine-v2.html', 'pilot.html'}
def absolute(m):
    target = m.group(1)
    if target in DRAFTS or re.match(r'https?:|#|data:|mailto:', target):
        return m.group(0)
    return f'href="{live.BASE_URL}{target.removeprefix("./")}"'
logo = open(os.path.join(SRC, '..', 'site', 'logo.svg'), encoding='utf-8').read()
open(os.path.join(OUT, 'logo.svg'), 'w', encoding='utf-8').write(logo)
for name in DRAFTS:
    path = os.path.join(OUT, name)
    page = re.sub(r'(?<=\s)href="([^"]*)"', lambda m: m.group(0) if m.group(1) == 'logo.svg' else absolute(m), open(path, encoding='utf-8').read())
    open(path, 'w', encoding='utf-8').write(page)
