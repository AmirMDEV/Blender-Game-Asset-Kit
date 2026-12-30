"""Compact ergonomically moulded cabinet and service door parts (mm, front -Y)."""
import press
import craft
import stock


def cabinet(name, center, width, height, depth, shell, trim=None, door=True,
            door_text='SERVICE', lod=2, legend=None):
    """Build a rounded, multi-stage enclosure and optional seated service door.

    center is envelope centre; local front is -Y. Returns named parts and face
    planes in mm. Controls can be placed on front_y or rear_y within clear areas.
    """
    if min(width, height, depth) <= 0 or width < 34 or height < 28 or depth < 20:
        raise ValueError('Housing envelope must be positive and large enough for seams')
    x,y,z=center; w,h,d=width,height,depth
    trim=trim or shell
    legend=legend or stock.material('ink')
    pins=stock.material('steel')
    unit=min(1.6,w/150,h/110)
    # A contour, not a cuboid: narrow seated lip, broad skirt, seam, drawn wall,
    # shoulder and softly rolled crown. The rear has its own taper and relief.
    stations=[(-d*.50,w*.87,h*.84, min(w,h)*.13),
              (-d*.47,w*.94,h*.91, min(w,h)*.15),
              (-d*.36,w*.98,h*.96, min(w,h)*.16),
              (-d*.345,w*.965,h*.945,min(w,h)*.155),
              (-d*.32,w*.985,h*.96,min(w,h)*.16),
              (d*.30,w*.985,h*.96,min(w,h)*.16),
              (d*.38,w*.95,h*.92,min(w,h)*.15),
              (d*.45,w*.91,h*.88,min(w,h)*.14),
              (d*.49,w*.86,h*.84,min(w,h)*.13),
              (d*.50,w*.84,h*.82,min(w,h)*.12)]
    body=press.loft(name+' | drawn housing',[(y+a,ww,hh,r,x,z) for a,ww,hh,r in stations],shell,'Y',lod,5)
    body['housing_role']='drawn-shell'; body['front_y_mm']=y-d*.50; body['rear_y_mm']=y+d*.50
    body['envelope_mm']=(w,h,d)
    parts={'body':body,'front_y':y-d*.50,'rear_y':y+d*.50,
           'envelope':(w,h,d),'door_face_y':y+d*.50+1.2}
    # Continuous fine contrasting parting reveal, with the skirt/lip proud of it.
    seam=press.loft(name+' | perimeter reveal',[(y-d*.355,w*.971,h*.951,min(w,h)*.157,x,z),
                  (y-d*.342,w*.974,h*.954,min(w,h)*.158,x,z)],trim,'Y',lod,5)
    seam['housing_role']='parting-reveal'; parts['reveal']=seam
    # Restrained front perimeter frame: an actual annulus seated against shell.
    rim=press.frame(name+' | faced perimeter', (x,y-d*.50-.17,z),
                    (w*.83,h*.80,min(w,h)*.105), (w*.79,h*.76,min(w,h)*.10),
                    .55,trim,'Y',lod,5)
    rim['housing_role']='faced-perimeter'; parts['frame']=rim
    if door:
        dw,dh=w*.48,h*.48; dx=x-w*.03; dz=z-h*.02
        # Rear service panel: keep the -Y control face open for artist layout.
        panel=press.loft(name+' | inset service door',[
            (y+d*.5-.40,dw*.96,dh*.96,min(dw,dh)*.10,dx,dz),
            (y+d*.5-.20,dw,dh,min(dw,dh)*.11,dx,dz),
            (y+d*.5+1.15,dw*.985,dh*.985,min(dw,dh)*.105,dx,dz),
            (y+d*.5+1.20,dw*.94,dh*.94,min(dw,dh)*.09,dx,dz)],trim,'Y',lod,5)
        panel['housing_role']='removable-service-panel'
        yf=parts['door_face_y']
        panel['hinge_axis']=(dx-dw*.50,yf,dz)
        panel['latch_center']=(dx+dw*.43,yf,dz)
        parts['door']=panel
        for i,zz in enumerate((dz-dh*.27,dz+dh*.27)):
            hx=dx-dw*.50
            hinge=press.loft(name+' | hinge '+str(i+1),[
                (yf-1.3,w*.06,h*.056,1.2*unit,hx,zz), (yf+.84,w*.06,h*.056,1.2*unit,hx,zz),
                (yf+1.09,w*.053,h*.049,unit,hx,zz)],trim,'Y',lod,3)
            hinge['hardware']='barrel-hinge'; hinge['axis_z_mm']=zz; parts['hinge'+str(i+1)]=hinge
            press.screw(name+' | hinge screw '+str(i+1), (hx,yf+1.04,zz),1.52*unit,.68,pins,
                        'slot',1,20,.29,'Y',1)
        lx=dx+dw*.43; ly=y+d*.5+1.20
        latch=press.loft(name+' | seated latch',[(ly-.08,w*.045,h*.04,1.4*unit,lx,dz),
                     (ly+.85,w*.05,h*.045,1.5*unit,lx,dz)],trim,'Y',lod,4)
        press.screw(name+' | latch drive',(lx,ly+.82,dz),2.06*unit,.87,pins,'slot',1,24,.45,'Y',1)
        latch['hardware']='quarter-turn-latch'; parts['latch']=latch
        for i,(ux,uz) in enumerate([(-1,-1),(1,-1),(-1,1),(1,1)]):
            press.screw(name+' | seated fastener '+str(i+1),(dx+ux*dw*.393,yf-.04,dz+uz*dh*.386),
                        1.42*unit,.68,pins,'cross',1,20,.29,'Y',1)
        # Raised relief ribs and legible type live on the actual door plane.
        for i in range(3):
            zz=dz-dh*.29+i*2.85*unit
            rib=press.loft(name+' | relief rib '+str(i+1),[
                (yf-.06,dw*.46,1.45*unit,.63*unit,dx,zz),
                (yf+.64*unit,dw*.46,1.45*unit,.63*unit,dx,zz),
                (yf+.91*unit,dw*.44,.96*unit,.42*unit,dx,zz)],trim,'Y',lod,3)
            rib['housing_role']='door-relief-rib'
        if door_text:
            craft.label(name+' | engraved door legend',door_text,
                        (dx,yf,dz+dh*.24),min(dh*.115,dw*.88/len(door_text)),legend,'+Y',0)
    return parts
