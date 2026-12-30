import cv2,json,numpy as np
def put(path,data):
    with path.open('x',encoding='utf-8') as f:json.dump(data,f,allow_nan=False,indent=2)

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def pixels(path):
    x=cv2.imdecode(np.fromfile(path,np.uint8),cv2.IMREAD_COLOR)
    if x is None or x.std()<8 or min(x.shape[:2])<480:raise ValueError('Missing or flat image '+path.name)
    return x

def score(a,b,width):
    # Measure only the occupied part of the frame. Standard 11 pixel Gaussian
    # luminance SSIM envelope plus colour error, at fixed presentation sizes.
    def prepare(x):
        im=cv2.resize(x,(width,round(width*.8)),interpolation=cv2.INTER_AREA)
        h,w=im.shape[:2]
        return im[round(h*.08):round(h*.92),round(w*.12):round(w*.88)]
    x,y=map(prepare,(a,b))
    aa,bb=[cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype('f') for im in [x,y]]
    def avg(arr):return cv2.GaussianBlur(arr,(11,11),1.5)
    m,n=avg(aa),avg(bb)
    sx,sy=avg(aa**2)-m*m,avg(bb**2)-n*n
    corr=avg(aa*bb)-m*n
    ssim=(2*m*n+6.5025)*(2*corr+58.5225)/((m*m+n*n+6.5025)*(sx+sy+58.5225))
    delta=cv2.absdiff(x,y).mean(axis=2)
    return dict(width=width,ssim=round(float(ssim.mean()),5),meanAbsRGB=round(float(delta.mean()),3),
                fractionOver32=round(float((delta>32).mean()),5))
