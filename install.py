"""Copy the theme and optional Cinnamon extension without changing preferences."""
import argparse
import shutil
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--extension', action='store_true', help='also install the Cinnamon extension')
args = parser.parse_args()
root = Path(__file__).resolve().parent
home = Path.home()
theme = 'Gargantua-Gravity'
items = [(root/'build'/theme, home/'.icons'/theme)]
if args.extension:
    items.append((root/'extension', home/'.local/share/cinnamon/extensions/gargantua-gravity@ni2'))
if not (items[0][0]/'cursors/default').is_file():
    parser.error('Run make first.')
for src, dst in items:
    if dst.exists() or dst.is_symlink():
        parser.error(f'{dst} already exists. Move it aside before installing.')
for src, dst in items:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dst, symlinks=True)
    print('Installed', dst)
print('Select Gargantua-Gravity in your cursor settings.')
