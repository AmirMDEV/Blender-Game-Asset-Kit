"""Physical wear map sampling for the Relay Field derivative only."""
import cv2
import numpy as np
from finish import PLANES

def linear(rgb):
    x=rgb/255.
    return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def encode(linear_rgb):
    x=np.maximum(linear_rgb,0)
    return np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)*255

class Transfer:
    def __init__(self,root,lod,fin):
        self.fin=list(fin)
        self.level=lod
        self.layers={}
        self.reached={}
        self.gradient=0
        # Filter before projection. Height derivatives use a physical interval,
        # never neighbours in a packed UV image across unrelated islands.
        rate=(2.418,1.272,.6495)[lod]
        for name,(_,_,a,b,w,h,_) in PLANES.items():
            path=root/'Design'/(name+'.png')
            im=cv2.imread(str(path))
            if im is None:raise ValueError(path)
            size=(round(w*rate),round(h*rate))
            mask=cv2.resize(im[:,:,::-1],size,interpolation=cv2.INTER_AREA).astype('f')/255
            if not lod:
                # Limit the passband to what the receiver can resolve. The
                # normal and ORM maps are half the width of the colour map.
                # Filter here in mm, never across a seam in the output.
                sigma=.92 if name.startswith('Toe') or name=='Sill' else .53
                mask[:,:,0]=cv2.GaussianBlur(mask[:,:,0],(0,0),sigma)
                blur=.57 if name in ('Along','Bridge') else .96
                mask[:,:,1:]=cv2.GaussianBlur(mask[:,:,1:],(0,0),blur)
            height=(mask[:,:,2]-128/255)*.16
            du=cv2.Sobel(height,cv2.CV_32F,1,0,scale=size[0]/w/8)
            dv=cv2.Sobel(height,cv2.CV_32F,0,1,scale=-size[1]/h/8)
            # Unresolved relief contributes to the width of the specular lobe.
            variance=cv2.resize(((im[:,:,0].astype('f')-128)/255)**2,size,interpolation=cv2.INTER_AREA)
            sigma=np.sqrt(np.maximum(0,variance-(height/.16)**2))
            self.layers[name]=np.dstack((mask[:,:,0],(mask[:,:,1]-128/255)*.8+.173*sigma,du,dv))
    def sample(self,name,points,n):
        u,v,a,b,w,h,_=PLANES[name]
        u=np.array(u,'f');v=np.array(v,'f')
        layer=self.layers[name]
        x=(np.einsum('ij,j->i',points,u)-a)*(layer.shape[1]/w)-.5
        y=(1-(np.einsum('ij,j->i',points,v)-b)/h)*layer.shape[0]-.5
        sample=np.vstack([cv2.remap(layer,x[i:i+30000,None],y[i:i+30000,None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[:,0] for i in range(0,len(x),30000)])
        if name in ('Deck','Console','Sill','Back','Intake','Exhaust','Skids'):
            axis=2 if name in ('Deck','Skids') else 0 if name in ('Intake','Exhaust') else 1
            sample*=abs(n[:,axis:axis+1])
        grad=sample[:,2:3]*u+sample[:,3:4]*v
        self.reached[name]=self.reached.get(name,0)+len(points)
        return np.column_stack([sample[:,:2],grad])
    def shade(self,ids,p,n,mat,vals,rough,metal,glass,light,ink,rgba):
        layers=np.zeros((len(p),5),'f')
        for idx in np.unique(ids):
            zone=list(PLANES)[int(idx)]
            selected=ids==idx
            layers[selected]=self.sample(zone,p[selected],n[selected])
            if zone.startswith('Toe'):
                layers[selected&(mat==self.fin.index('rubber')),0]*=.38
        alloy=mat==self.fin.index('anodised')
        if alloy.any():
            t=abs(n[alloy,1:2])
            layers[alloy]=layers[alloy]*t+(1-t)*self.sample('Along',p[alloy],n[alloy])
        layers[glass|light]=0
        if glass.any():
            # The low mesh has a single receiver. Project only the outer
            # surface haze at the display, without touching its emission.
            layers[glass,1]=self.sample('Cover',p[glass],n[glass])[:,1]
            rough[glass]=.19
        d=layers[:,:1]
        is_metal=metal>.5
        d[is_metal]*=.56
        metal[is_metal]-=d[is_metal,0]
        rgb=linear(vals)*(1-d)+np.array([.263,.203,.144],'f')*d
        rough+=layers[:,1]
        if self.level==0:
            # The proxy sleeve is continuous. Resolve the obscured channels
            # between raised rubber ribs and broaden the aliased hot spots.
            crest=ids==list(PLANES).index('Palm')
            valley=ids==list(PLANES).index('Valley')
            rgb[valley]*=.61
            rough[crest]=np.minimum(.66,rough[crest]+.045)
            rough[alloy]=.367+.83*(rough[alloy]-.367)
            # Dielectric roughness grows with unresolved slope variance.
            rough+=np.minimum(.032,np.linalg.norm(layers[:,2:],axis=1)*.34)
            # The original full receiver has tiny transfer edges which
            # become isolated hot flecks after the ray pass.
            foot=np.isin(ids,[i for i,z in enumerate(PLANES) if z.startswith('Toe') or z=='Sill'])
            rgb[foot]+=d[foot]*np.array([.024,.018,.014],'f')
        if ink.any():
            alpha=rgba[:,3:]/255
            rgb[ink]=rgb[ink]*(1-alpha)+linear(rgba[:,:3])*alpha
        vals[:]=encode(rgb)
        vals[glass]=np.maximum(vals[glass],[21,28,30])
        grad=layers[:,2:]
        tangent_grad=grad-np.einsum('ij,ij->i',grad,n)[:,None]*n
        self.gradient+=int(np.count_nonzero(np.sum(tangent_grad**2,axis=1)>1e-8))
        return n-tangent_grad
