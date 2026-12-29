"""Decode every role and alias with libXcursor and check animation geometry."""
import ctypes as c
import json
import os
from pathlib import Path

class Frame(c.Structure):
    _fields_ = [(i, c.c_uint) for i in 'version size w h x y delay'.split()] + [('data', c.c_void_p)]

class Frames(c.Structure):
    _fields_ = [('n', c.c_int), ('items', c.POINTER(c.POINTER(Frame)))]

lib = c.CDLL('libXcursor.so.1')
load = lib.XcursorFilenameLoadImages
load.restype = c.POINTER(Frames)
root = Path('build/Gargantua-Gravity/cursors')
roles = []
paths = list(root.iterdir())
assert len(paths) == 140 and sum(p.is_symlink() for p in paths) == 104
for path in paths:
    assert path.resolve().parent == root.resolve()
    name = path.resolve().name
    point = {'default': (3,3), 'progress': (3,3), 'pointer': (7,3), 'wait': (24,21),
             'zoom-in': (18,18), 'zoom-out': (18,18)}.get(name, (24,24))
    if name in 'help context-menu copy alias dnd-ask no-drop'.split():
        point = (3,7)
    for size in [24,32,40,48,64,96]:
        hot = [round(v*size/48) for v in point]
        obj = load(os.fsencode(path), size)
        assert obj and obj.contents.n == 36, (name, size)
        images = set()
        for i in range(36):
            f = obj.contents.items[i].contents
            assert [f.w,f.h,f.x,f.y] == [size,size,*hot], (name, size)
            assert f.delay == (40 if name in ('wait','progress') else 80)
            images.add(c.string_at(f.data, size*size*4))
        lib.XcursorImagesDestroy(obj)
        assert len(images) > 1
        if name.endswith('resize') or name in ('text','vertical-text','crosshair','cell'):
            assert len({p[3::4] for p in images}) == 1
        if not path.is_symlink():
            roles.append([name,size,*hot])
Path('build/roles.json').write_text(json.dumps(roles))
print('All 140 names passed at six sizes')
