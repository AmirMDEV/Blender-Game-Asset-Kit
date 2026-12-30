"""Find bake opportunities at every distance without writing into a delivery."""
import argparse
import hashlib
import json
from pathlib import Path

if __package__:
    from . import relief
else:
    import relief


def policy(game, export, name):
    source = game / name
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    record, = [r for r in export['levels'] if r['file']==name]
    if record['sha256']!=digest:
        raise ValueError('Export record does not match '+name)
    blocked = {n for stage in export.get('adaptive',[]) for n in stage['protected']}
    names = export['levels'][0]['parts']
    if blocked-set(names):
        raise ValueError('Protected names missing from original export')
    if blocked:
        sidecar = json.loads(source.with_suffix('.groups.json').read_bytes())
        if sidecar['sha256']!=digest:
            raise ValueError('Stale group data for '+name)
        present = set(sidecar['groups'])
        return [i for i,n in enumerate(names) if n in blocked and i in present]
    return []


def screen(game, spans):
    export = json.loads((game/'Export.json').read_bytes())
    if len(spans)!=3 or not spans[0]>spans[1]>spans[2]>0:
        raise ValueError('Use three descending screen spans in pixels')
    rows = []
    for i,px in enumerate(spans):
        name = f'LOD{i}.glb'
        protected = policy(game,export,name)
        row = dict(file=name,screenPx=px,protected=protected)
        if export.get('normalMap')=='off' or 'Normal' not in export['levels'][i].get('channels',['Normal']):
            row.update(decision='Keep geometry', reason='Normals disabled for this atlas')
        else:
            try:
                surfaces,sweeps,scan = relief.opportunities(game/name,px,protected)
                saved = sum(len(p['indices'])-len(p['low']) for p in surfaces)
                row.update(decision='Test bake' if surfaces or sweeps else 'Keep geometry',
                           surfacePatches=len(surfaces),curvedPatches=scan['curvedCandidates'],sweeps=len(sweeps),
                           possibleSurfaceTrianglesSaved=saved,triangles=scan['triangles'])
            except ValueError as error:
                row.update(decision='Keep geometry',reason=str(error))
        rows.append(row)
    return rows


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('--spans',type=int,nargs=3,required=True,metavar=('NEAR','MID','FAR'))
    args=parser.parse_args()
    print(json.dumps(screen(args.game,args.spans),indent=2))
