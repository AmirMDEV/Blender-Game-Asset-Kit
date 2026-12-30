"""Create a reproducible, self-checking ZIP from a curated release directory."""
import argparse
from hashlib import sha256
from pathlib import Path, PurePosixPath
import json
import stat
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED


def entry(name):
    path=PurePosixPath(name)
    if not path.parts or '..' in path.parts or path.is_absolute() or '\\' in name or ':' in name:
        raise ValueError('Unsafe package name')
    info=ZipInfo(name,date_time=(1980,1,1,0,0,0))
    info.create_system=3
    info.external_attr=(stat.S_IFREG|0o644)<<16
    info.compress_type=ZIP_DEFLATED
    return info


def check(path):
    with ZipFile(path) as z:
        names=z.namelist()
        for name in names:
            entry(name)
        if len(names)!=len(set(n.casefold() for n in names)):
            raise ValueError('Duplicate entry')
        index=json.loads(z.read('Files.json'))
        if set(index)!=(set(names)-{'Files.json'}):
            raise ValueError('File list changed')
        for name,digest in index.items():
            if sha256(z.read(name)).hexdigest()!=digest:
                raise ValueError('Digest mismatch for '+name)
    return len(index)


def bundle(source,out):
    root=source.resolve(strict=True)
    if out.resolve().is_relative_to(root):
        raise ValueError('Keep the output outside the release folder')
    items=sorted(root.rglob('*'),key=lambda p:p.relative_to(root).as_posix())
    if any(p.is_symlink() or p.is_junction() or not p.resolve().is_relative_to(root)
           or not (p.is_file() or p.is_dir()) for p in items):
        raise ValueError('Refusing a link or special file in the release')
    files={p.relative_to(root).as_posix():p for p in items if p.is_file()}
    folded={s.casefold() for s in files}
    if not files or 'files.json' in folded or len(folded)!=len(files):
        raise ValueError('Empty, reserved or case-colliding file list')
    manifest={}
    with ZipFile(out,'x') as z:
        for name,p in files.items():
            data=p.read_bytes()
            z.writestr(entry(name),data)
            manifest[name]=sha256(data).hexdigest()
        z.writestr(entry('Files.json'),json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    return check(out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path)
    p.add_argument('--from-folder',type=Path,help='Curated portable contents. Omit to verify an existing archive.')
    a=p.parse_args()
    n=bundle(a.from_folder,a.archive) if a.from_folder else check(a.archive)
    print(json.dumps(dict(verified=n,sha256=sha256(a.archive.read_bytes()).hexdigest())))
