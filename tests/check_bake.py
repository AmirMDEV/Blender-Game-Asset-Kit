"""Run python tests/check_bake.py PATH/TO/Game [--baseline PATH/TO/old/Game]."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'portable'))
from verify_transfer import inspect_glb


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('game',type=Path)
    cli.add_argument('--baseline',type=Path)
    args = cli.parse_args()
    report = json.loads((args.game/'Export.json').read_bytes())
    transfers = report['normalTransfers']
    assert transfers and len(report['levels'])==3
    if args.baseline:
        old = json.loads((args.baseline/'Export.json').read_bytes())
        assert old['source_sha256']==report['source_sha256']
    for i,level in enumerate(report['levels']):
        path = args.game/level['file']
        result = inspect_glb(path,level,transfers,i==0)
        row = dict(file=path.name,grips=result,triangles=level['triangles'])
        if args.baseline:
            row['baseline']=old['levels'][i]['triangles']
            assert row['triangles']==row['baseline'] if i==0 else row['triangles']<row['baseline']
        print(json.dumps(row))


if __name__=='__main__':
    main()
