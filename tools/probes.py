"""Readback checks for a material-only derivative, run before runtime work."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image
from finish import PLANES,sha

def verify(field):
    design=field/'Design';master=field/'Master'
    lock=json.loads((master/'Lock.json').read_text())
    if lock['before']!=lock['after']:
        raise ValueError('Master mismatch')
    if sum(lock['assigned'].values())!=lock['before']['meshes'] or set(lock['assigned'])!=set(PLANES)-{'Along'}:
        raise ValueError('Missing surface assignment')
    for name,digest in lock['maps'].items():
        if sha(design/(name+'.png'))!=digest:raise ValueError('Changed '+name)
    def read(z):
        _,_,x,y,w,h,k=PLANES[z]
        im=np.array(Image.open(design/(z+'.png')))
        if im.shape!=(h*k,w*k,3):raise ValueError('Physical scale '+z)
        def patch(u,v,rx,ry):
            return im[round((y+h-v-ry)*k):round((y+h-v+ry)*k),round((u-rx-x)*k):round((u+rx-x)*k)]
        return patch
    def rough(name):return float(.646+.8*(read(name)(2,253,30,13)[:,:,1].mean()-128)/255)
    def tint(name,*box):return float(read(name)(*box)[:,:,0].mean()/255)
    def haze(x):return float(read('Cover')(x,170,5,6)[:,:,1].std()/255)
    checks={'gripGloss':[rough('Palm'),rough('Valley')],
            'toeTransfer':[tint(z,49,23,15,9) for z in ('Toe0','Toe2')],
            'sockets':[tint('Console',u,94,11,6) for u in (-63,-31)],
            'lensVariation':[haze(51),haze(0)],
            'trayDeposits':[tint('Deck',x,4,7,18) for x in (64,0)],
            'intakeLip':[tint('Intake',0,y,42,1.8) for y in (99,129)]}
    if not (.38<checks['gripGloss'][0]<.53 and .58<checks['gripGloss'][1]<.72):raise ValueError(checks)
    if any(a<b*1.25 for key,(a,b) in checks.items() if key!='gripGloss'):raise ValueError(checks)
    data={'passed':True,'probes':checks,'units':'roughness for grip, normalized red deposit coverage, lens G standard deviation','master':sha(master/'Relay04_Master.blend')}
    print(json.dumps(data))
    return data
