"""Verify a local download of the benchmarks branch using its file and role manifests."""
import argparse
from pathlib import Path
import hashlib
import json


def verify_submission(root,name,info,files):
    """Bind review and machine measurements to exactly one sealed draft."""
    folder=(root/name).resolve()
    def read(relative):
        target=(folder/relative).resolve()
        if not folder.is_relative_to(root.resolve()) or not target.is_relative_to(folder):
            raise ValueError('Path outside trial')
        return target.read_bytes()
    def digest(relative):
        return hashlib.sha256(read(relative)).hexdigest()
    result=json.loads(read('Result.json'))
    lock=json.loads(read('Submitted.json'))
    draft=lock['draft']
    if (draft!=info['submitted'] or digest('Submitted.json')!=result['submission']
            or files[f'{name}/{draft}/Master.blend']['original']!=lock['master']
            or digest(draft+'/Evidence.json')!=lock['evidence']):
        raise ValueError('Wrong master or evidence '+name)
    if any(digest(k)!=v for k,v in lock['source'].items()):
        raise ValueError('Changed source '+name)
    if (json.loads(read('Review/Verdict.json'))!=result['critic']
            or result['critic']['scores']!=info['scores']
            or any(result[key]!=info['usage'][info['sessions'][role]]
                   for key,role in [('artist','artist'),('judge','final critic')])):
        raise ValueError('Changed critic or role '+name)
    if len(result['levels'])!=3 or any(files[f'{name}/Delivery/Game/LOD{i}.glb']['sha256']!=level['sha256']
                                        for i,level in enumerate(result['levels'])):
        raise ValueError('Changed game delivery '+name)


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
        if info.get('submitted'):
            verify_submission(root,name,info,files)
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
