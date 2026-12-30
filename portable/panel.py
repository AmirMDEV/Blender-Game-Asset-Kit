"""Reduce token cost by giving an independent critic one lossless proof sheet."""
from pathlib import Path
import argparse, json
from PIL import Image, ImageDraw, ImageFont

LABELS=['Master-Hero','Master-Reverse','LOD0-Hero','LOD1-Hero','LOD2-Hero']


def panel(folders,dest,width=352):
    height=round(width/1.12)
    canvas=Image.new('RGB',(5*width,(height+30)*len(folders)),'#182330')
    font=ImageFont.load_default(size=16)
    draw=ImageDraw.Draw(canvas)
    for row,folder in enumerate(folders):
        label=folder.parent.name if folder.parent.name!='Revision' else folder.parent.parent.name
        name=label+'   '+(folder.parent/'Target.txt').read_text(encoding='utf8').strip()
        y=row*(height+30)
        draw.text((8,y+4),name,fill='white',font=font)
        for i,label in enumerate(LABELS):
            src=folder/'Delivery/Review'/(label+'.png')
            with Image.open(src) as image:
                image.thumbnail((width,height),Image.Resampling.LANCZOS)
                canvas.paste(image,(width*i,y+30))
            if i>1:draw.text((width*i+8,y+4),label,fill='white',font=font)
    canvas.save(dest)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('output',type=Path)
    cli.add_argument('folders',type=Path,nargs='+')
    cli.add_argument('--width',type=int,default=352)
    a=cli.parse_args()
    panel(a.folders,a.output,a.width)
