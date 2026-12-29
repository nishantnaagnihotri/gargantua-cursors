"""Installation must be optional, isolated and refuse to overwrite local edits."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

for extra in ([], ['--extension']):
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [sys.executable, 'install.py', *extra]
        env = dict(os.environ, HOME=tmp)
        subprocess.run(cmd, env=env, check=True)
        theme = Path(tmp)/'.icons/Gargantua-Gravity'
        assert (theme/'cursors/left_ptr').resolve() == theme/'cursors/default'
        ext = Path(tmp)/'.local/share/cinnamon/extensions/gargantua-gravity@ni2'
        assert (ext/'extension.js').is_file() == bool(extra)
        marker = theme/'index.theme'
        marker.write_text('custom')
        assert subprocess.run(cmd, env=env, capture_output=True).returncode != 0
        assert marker.read_text() == 'custom'
print('Installer tests passed')
