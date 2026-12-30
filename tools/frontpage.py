"""Regenerate the compact GitHub page from credited gallery records."""
import json
from pathlib import Path
from urllib.parse import quote

ROOT=Path(__file__).resolve().parents[1]
REPO='https://github.com/AmirMDEV/Blender-Game-Asset-Kit'


def read(name):
    return json.loads((ROOT/name).read_text('utf8').split('=',1)[1].strip().removesuffix(';'))


def credit(text):
    for short,pretty in [('gpt-6.3-astra','GPT-6.3 Astra'),('gpt-6.2-sol','GPT-6.2 Sol'),('gpt-6-luna','GPT-6 Luna')]:
        text=text.replace(short,pretty)
    return text


def page():
    rows=[r for r in read('docs/gallery/data.js') if r['primary']]
    stats=read('docs/inspect/index.js')
    by_id={r['id']:r for r in rows}
    hero=[by_id[k] for k in ('relay-field','sol-02','morrow')]
    lines=['# Blender Game Asset Kit','',
           'I’m Amir Mansaray. I build tools for artists. [followamir.com](https://followamir.com/) · [Follow me on Twitter for updates · @Increment_amir](https://x.com/Increment_amir)','','| '+' | '.join('**'+credit(r['roles']['Artist'])+'**' for r in hero)+' |',
           '|:---:|:---:|:---:|',
           '| '+' | '.join(f"[![{r['title']} turnaround](docs/inspect/{r['id']}/spin.webp)](docs/inspect/{r['id']}/orbit.stl)" for r in hero)+' |','',
           f'**[Download models]({REPO}/releases/tag/models-1)** · **[Production kit + gallery]({REPO}/releases/tag/v1.7.0)** · [All versions]({REPO}/releases)','',
           '## Give your agent a prop','',
           '```text',f'Open {REPO}','Read START.md. Find references, build, review and export a portable radio.','```','',
           '[Setup](GUIDE.md#install) · [Agent guide](START.md) · [Checks](docs/INSPECTION.md) · [Benchmarks](docs/BENCHMARKS.md)','',
           'Open **Gallery.html** to rotate, zoom and switch LODs (near, mid, far). Inspect texel density, UV overlap, gaps and hard edges.','',
           '[Astra](#astra) · [Sol](#sol) · [Luna](#luna)','']
    previous=None
    for row in rows:
        family=row['family']
        if family!=previous:
            lines.extend(['## '+family,''])
            previous=family
        k=row['id']
        artist=credit(row['roles']['Artist'])
        critic=credit(row['roles']['Critic'])
        status=row['status'] if stats[k][0].get('file') else 'Preview LODs only'
        path=f'docs/gallery/{k}'
        orbit=f'docs/inspect/{k}/orbit.stl'
        lines.extend([f"### **{artist}** — {row['title']}",'',
                      f"Critic · {critic} | {status} | [Rotate in 3D]({orbit}) · [Blender model]({REPO}/blob/benchmarks/{quote(row['key'])}) · [Files]({REPO}/tree/benchmarks/{quote(row['dir'])})",'',
                      '| Final | Grey | Wireframe | UV |','|:---:|:---:|:---:|:---:|',
                      f"| ![Final]({path}/final.webp) | ![Grey]({path}/grey.webp) | ![Wireframe]({path}/wire.webp) | ![UV](docs/inspect/{k}/0-uv.webp) |",''])
    return '\n'.join(lines)


if __name__=='__main__':
    (ROOT/'README.md').write_text(page(),encoding='utf8',newline='\n')
