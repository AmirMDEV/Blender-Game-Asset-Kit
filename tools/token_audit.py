"""Measure the JSON supplied for triage only. No model calls. Optional dependency tiktoken."""
from pathlib import Path
import sys,json
import tiktoken

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from portable.audit_brief import brief,compact


def measure(jobs):
    codec=tiktoken.get_encoding('o200k_base')
    totals=[0,0]
    rows=[]
    for name,records in jobs.items():
        assert len(records)==3
        packet=brief(records)
        # Compare all answers after an actual JSON roundtrip.
        copy=json.loads(compact(packet))
        for item,row in zip(records,copy['levels'],strict=True):
            lookup=dict(zip(copy['fields'],row,strict=True))
            assert lookup['file']==item['file'] and lookup['sha256']==item['sha256']
            assert all(lookup[k]==item[k] for k in ['errors','review','verdict'])
            assert lookup['triangles']==item['triangles']['count']
            assert lookup['collapsedUV']==item['triangles']['collapsedUV']
            assert lookup['overlapPairs']==item['uv']['overlap']['positiveAreaPairs']
            assert lookup['outsideMap']==item['uv']['outOfBoundsFaces']
            assert lookup['hardWithoutUVSplit']==item['topology']['hardWithoutUVSplit']
            assert lookup['minGutterPx']==item['uv']['minGutterPx']
            assert lookup['densityP50_px_m']==item['density']['areaWeighted']['p50']
            assert lookup['normalOpposingCorners']==item['normals']['opposingCorners']
        n=[len(codec.encode(compact(payload))) for payload in [records,packet]]
        rows.append(dict(job=name,full=n[0],brief=n[1]))
        totals=[a+b for a,b in zip(totals,n)]
    return dict(encoding=codec.name,reports=len(rows)*3,full=totals[0],brief=totals[1],
                saved=totals[0]-totals[1],reduction=round(100*(1-totals[1]/totals[0]),2),jobs=rows)


if __name__=='__main__':
    data=ROOT/'docs/relief'
    measurements=measure(json.loads((data/'UV-reports.json').read_bytes()))
    print(json.dumps(measurements,indent=2))
