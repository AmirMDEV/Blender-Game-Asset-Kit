"""Regenerate the compact GitHub page from credited gallery records."""
import json
from pathlib import Path
from urllib.parse import quote

ROOT=Path(__file__).resolve().parents[1]
REPO='https://github.com/AmirMDEV/Blender-Game-Asset-Kit'
SITE='https://amirmdev.github.io/Blender-Game-Asset-Kit/'


def read(name):
    return json.loads((ROOT/name).read_text('utf8').split('=',1)[1].strip().removesuffix(';'))


def credit(text):
    for short,pretty in [('gpt-6.3-astra','GPT-6.3 Astra'),('gpt-6.2-sol','GPT-6.2 Sol'),('gpt-6-luna','GPT-6 Luna')]:
        text=text.replace(short,pretty)
    return text


def table(columns,rows):
    lines=['| '+' | '.join(columns)+' |','|'+':---:|'*len(columns)]
    for row in rows:
        lines.append('| '+' | '.join(row)+' |')
    return lines+['']


def views(key,base,baked):
    gallery=f'docs/gallery/{key}'
    folder=f'docs/inspect/{key}'
    def wire(i,label):
        return [f'![{label} wireframe, normal map {state}]({folder}/{i}-wire-{state}.webp)'
                for state in ('off','on')]
    images=[f'![Final]({gallery}/final.webp)',f'![Grey]({gallery}/grey.webp)']
    source_wire=f'![Reduced wireframe]({gallery}/reduced.webp)'
    if not base.get('file'):
        return table(['Final','Grey','Wireframe','UV'],[[*images,source_wire,f'![UV]({folder}/0-uv.webp)']])
    headers=['Wire · normal off','Wire · normal on']
    if base.get('hasNormal') and not baked:
        lines=table(['Final','Grey',*headers],[[*images,*wire(0,'Game')]])
    else:
        lines=table(['Final','Grey','Wireframe'],[[*images,source_wire]])
    if baked:
        lines+=table(['Game mesh',*headers],[
            [f"Optimised · {baked['triangles']:,} triangles",*wire(3,'Optimised')],
            [f"Original · {base['triangles']:,} triangles",*wire(0,'Original')]])
    maps=['UV','Normal','Metallic','Roughness']
    def channels(i):
        return [f'![{name}]({folder}/{i}-{name.lower()}.webp)'
                if name!='Normal' or base['hasNormal'] else 'None' for name in maps]
    if baked:
        return lines+table(['Maps',*maps],[['Original',*channels(0)],['Baked',*channels(3)]])
    return lines+table(maps,[channels(0)])


def page():
    rows=[r for r in read('docs/gallery/data.js') if r['primary']]
    stats=read('docs/inspect/index.js')
    optimized=read('docs/inspect/optimized.js')
    by_id={r['id']:r for r in rows}
    hero=[by_id[k] for k in ('relay-original','sol-02','morrow')]
    lines=['# Blender Game Asset Kit','',
           '[![Code license MIT](https://img.shields.io/badge/Code-MIT-555555)](LICENSE) [![Artwork rights reserved](https://img.shields.io/badge/Artwork-Rights_reserved-555555)](NOTICE.md) [![Blender 5.3](https://img.shields.io/badge/Blender-5.3-555555)](GUIDE.md#install) [![4 agent skills](https://img.shields.io/badge/Agent_skills-4-555555)](.agents/skills)','',
           f'**[Open the 3D gallery]({SITE})** · [Watch the 26s demo](docs/media/demo.mp4) · [Download the kit]({SITE}Blender-Game-Asset-Kit.zip)','',
           '## Install for your agent','',
           f'1. [Download the kit]({SITE}Blender-Game-Asset-Kit.zip) and extract it. [Check prerequisites](GUIDE.md#install) for Blender, Python and Node.js.',
           '2. Double-click **Install.cmd** on Windows or run `python install.py` from the folder.',
           '3. Open the extracted folder in your agent and paste this prompt. Change the prop to anything you like.','',
           '```text','Read START.md. Find references, build, review and export a portable radio.','```','',
           '## Examples','',
           '| '+' | '.join('**'+credit(r['roles']['Artist'])+'**' for r in hero)+' |',
           '|:---:|:---:|:---:|',
           '| '+' | '.join(f"[![{r['title']} turnaround](docs/inspect/{r['id']}/spin.webp)]({SITE}#{r['id']})" for r in hero)+' |','',
           f'**[Models]({REPO}/releases/tag/models-1)** · **[Lighter meshes + maps]({REPO}/releases/tag/models-2)** · **[Kit + gallery]({REPO}/releases/tag/v1.10.0)** · [Releases]({REPO}/releases)','',
           '[**90% fewer QA input tokens**](docs/relief/README.md#token-check) · 66,345 → 6,606 across 63 reports. [Sol repeat build](docs/MEASUREMENTS.md) · 27,769 → 629 generated tokens.','',
           '[Agent guide](START.md) · [Checks](docs/INSPECTION.md) · [Benchmarks](docs/BENCHMARKS.md) · [Bake tests](docs/relief/README.md) · [Curved surfaces](docs/relief/curved.md)','',
           '<br>','',
           '<a href="https://x.com/Increment_amir"><img align="left" width="64" height="64" src="docs/media/amir.jpg" alt="Amir Mansaray"></a>','',
           '**I’m Amir Mansaray.** I build tools for artists. [followamir.com](https://followamir.com/)<br>',
           '[Follow me on Twitter for updates · @Increment_amir](https://x.com/Increment_amir) · Attribution is appreciated.','',
           '<br clear="left">','','---','',
           'Drag each divider in the [gallery]('+SITE+') to compare reduced wireframe, mesh, view normals and final.','',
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
        base=stats[k][0]
        baked=optimized.get(k)
        results_link=''
        if baked:
            saving=1-baked['triangles']/base['triangles']
            proof='curved' if '/models-4/' in baked['url'] else 'README'
            results_link=f' · [**{saving:.1%} fewer triangles**](docs/relief/{proof}.md#{k})'
        elif base.get('hasNormal'):
            results_link=f' · [Blender wire]({path}/wire.webp)'
        lines.extend([f"### **{artist}** — {row['title']}",'',
                      f'<a href="{SITE}#{k}"><img src="{path}/cover.webp" width="420" alt="{row["title"]} · Reduced wireframe, mesh, view normals and final"></a>','',
                      f"Critic · {critic} | {status} | [3D]({orbit}) · [Blender model]({REPO}/blob/benchmarks/{quote(row['key'])}) · [Files]({REPO}/tree/benchmarks/{quote(row['dir'])}){results_link}",''])
        lines+=['<details><summary>Compare meshes and maps</summary>','']
        lines.extend(views(k,base,baked))
        lines+=['</details>','']
    return '\n'.join(lines)


if __name__=='__main__':
    (ROOT/'README.md').write_text(page(),encoding='utf8',newline='\n')
