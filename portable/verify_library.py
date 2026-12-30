"""Verify a local download of the benchmarks branch using its file and role manifests."""
import argparse
from pathlib import Path
import hashlib
import json


def verify(root):
    roles=json.loads((root/'Roles.json').read_bytes())
    files=json.loads((root/'Assets.json').read_bytes())
    if not roles or not files:
        raise ValueError('Empty inventory')
    for name,info in roles.items():
        sessions=info.get('sessions',{})
        if info.get('submitted') and not {'artist','final critic'} <= sessions.keys():
            raise ValueError('Missing submitted roles '+name)
        if len(set(sessions.values()))!=len(sessions):
            raise ValueError('Session reused across roles '+name)
        for label,key in sessions.items():
            column={'finishing review':'studio','final critic':'critic'}.get(label,label)
            record=info['usage'][key]
            model,effort=info[column].split(' / ')
            if (record['models']!=[model] or record.get('efforts',[effort])!=[effort]
                    or (info.get('submitted') and not record['completed'])):
                raise ValueError('Role mismatch '+name+' '+label)
    counts={}
    for name,item in files.items():
        p=(root/name).resolve()
        if not p.is_relative_to(root.resolve()) or p.suffix.lower() not in {'.glb','.blend','.png','.jpg','.jpeg'}:
            raise ValueError('Unexpected path '+name)
        if item['benchmark'] not in roles or not name.startswith(item['benchmark']+'/'):
            raise ValueError('Missing benchmark attribution '+name)
        parent=p.parent.relative_to(root.resolve())
        closest=next((path.as_posix() for path in (parent,*parent.parents)
                      if path.as_posix() in roles),None)
        if item['benchmark']!=closest:
            raise ValueError('Wrong benchmark attribution '+name)
        info=roles[item['benchmark']]
        for field in ('artist','studio','critic'):
            if not info.get(field):
                raise ValueError('Missing role '+field)
        if p.stat().st_size!=item['size']:
            raise ValueError('Wrong size '+name)
        with p.open('rb') as stream:
            if hashlib.file_digest(stream,'sha256').hexdigest()!=item['sha256']:
                raise ValueError('Altered '+name)
        counts[p.suffix]=counts.get(p.suffix,0)+1
    return counts


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('library',type=Path)
    print(verify(cli.parse_args().library))
