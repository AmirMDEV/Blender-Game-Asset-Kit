"""Reduce a set of UV reports to triage fields. Full reports stay beside the models."""
import argparse
import json
from pathlib import Path

FIELDS=('file','sha256','verdict','errors','review','triangles','collapsedUV','overlapPairs',
        'outsideMap','hardWithoutUVSplit','minGutterPx','densityP50_px_m','normalOpposingCorners')


def brief(records):
    rows=[]
    for d in records:
        uv=d['uv']
        rows.append([d['file'],d['sha256'],d['verdict'],d['errors'],d['review'],
                     d['triangles']['count'],d['triangles']['collapsedUV'],
                     uv['overlap']['positiveAreaPairs'],uv['outOfBoundsFaces'],
                     d['topology']['hardWithoutUVSplit'],uv['minGutterPx'],
                     d['density']['areaWeighted']['p50'],d['normals']['opposingCorners']])
    return dict(fields=list(FIELDS),levels=rows)


def compact(data):
    return json.dumps(data,separators=(',',':'),ensure_ascii=True,allow_nan=False)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    args=p.parse_args()
    print(compact(brief([json.loads((args.folder/f'LOD{i}-uv.json').read_bytes()) for i in range(3)])))
