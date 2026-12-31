"""Build the public gallery and compact agent ZIP from a clean checkout."""
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]


def build(dest):
    dest.mkdir(parents=True, exist_ok=False)
    paths = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    with ZipFile(dest / 'Blender-Game-Asset-Kit.zip', 'w', ZIP_DEFLATED) as z:
        for name in sorted(filter(None, paths)):
            src = ROOT / name
            if src.is_symlink() or not src.is_file():
                raise ValueError(name)
            if name.startswith(('docs/gallery/', 'docs/inspect/')) or name in ('docs/orbit.js', 'Gallery.html', 'NOTICE.md', 'LICENSE'):
                target = dest / ('index.html' if name == 'Gallery.html' else name)
                target.parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(src, target)
            if name.startswith('docs/gallery/') or (name.startswith(('.github/', 'docs/')) and not name.endswith(('.md', '.json'))):
                continue
            if name in ('Gallery.html', 'README.md', 'tools/site.py'):
                continue
            z.writestr('Blender-Game-Asset-Kit/' + name, src.read_bytes(), compress_type=ZIP_DEFLATED)
        z.writestr('Blender-Game-Asset-Kit/README.md', (ROOT / 'START.md').read_bytes())


if __name__ == '__main__':
    build(Path(sys.argv[1]))
