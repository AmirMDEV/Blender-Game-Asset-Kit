"""Publish a validated replacement for comparison, leaving the benchmark GLB immutable."""
import argparse, json
from pathlib import Path
from inspection import build,audit
from pbr_maps import extract


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('id')
    p.add_argument('candidate',type=Path)
    p.add_argument('url')
    a=p.parse_args()
    root=Path('docs/inspect')
    jobs=json.loads((root/'index.js').read_text('utf8').split('=',1)[1][:-1])
    job=jobs[a.id][0]
    report=json.loads((a.candidate/'Relief.json').read_bytes())
    if report['source']['sha256']!=job['sha256']:raise ValueError('Incorrect source model')
    selected=json.loads((a.candidate.parent/'Decision.json').read_bytes())
    if (selected.get('sha256')!=report['reduced']['sha256'] or
        selected.get('candidate')!=a.candidate.name+'/LOD0.glb' or
        selected.get('source')!=job['sha256'] or
        selected.get('decision')!='Candidate ready for art review'):
        raise ValueError('This candidate did not pass qualification')
    proof=json.loads((a.candidate/'proof/comparison.json').read_bytes())
    if (not proof['passed'] or proof['sha256']['optimized']!=report['reduced']['sha256']
        or proof['sha256']['original']!=job['sha256']):
        raise ValueError('Missing comparison')
    path=a.candidate/'LOD0.glb'
    entry=build(dict(id=a.id,primary=True,keys=['LOD0.glb']*4,files=[str(path)]*4),3,None,root)
    entry['audit']=audit(path,0,entry['sha256'])
    if (entry['sha256']!=report['reduced']['sha256'] or not entry['audit'] or entry['audit']['errors']):
        raise ValueError('Baked preview failed validation')
    extract(path,root,a.id,3,entry,True)
    entry['url']=a.url
    index=root/'optimized.js'
    extras=json.loads(index.read_text('utf8').split('=',1)[1].strip().rstrip(';')) if index.exists() else {}
    extras[a.id]=entry
    index.write_text('window.optimized='+json.dumps(extras,separators=(',',':'))+';',encoding='utf8')


if __name__=='__main__':main()
