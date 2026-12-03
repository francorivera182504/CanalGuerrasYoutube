"""Preserved hinged-case prop only. No generic president rig is loaded."""
import wave
import numpy as np
from scipy.ndimage import binary_propagation

def keyed(name, clear=False):
    im=Image.open(os.path.join(C,name+'.png')).convert('RGBA')
    a=np.asarray(im.convert('RGB')); white=(a.min(axis=2)>222)&((a.max(axis=2)-a.min(axis=2))<42)
    seeds=np.zeros(white.shape,dtype=bool)
    seeds[0]=white[0]; seeds[-1]=white[-1]; seeds[:,0]=white[:,0]; seeds[:,-1]=white[:,-1]
    outside=white if clear else binary_propagation(seeds,mask=white)
    alpha=np.where(outside,0,255).astype('uint8')
    if clear:
        light=(a.sum(axis=2,dtype=np.int32)>540)&(~outside)
        alpha[light]=95
    im.putalpha(Image.fromarray(alpha).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6)))
    return im.crop(im.getbbox())

P={n:keyed(n,n=='cover') for n in ['case_closed','case_lid','case_inside','cover']}
PART_CACHE={}
def component(n,w=None,h=None,flip=False):
    source=P[n]
    if h is None: h=round(source.height*w/source.width)
    if w is None: w=round(source.width*h/source.height)
    w=max(2,int(w)); h=max(2,int(h)); key=(n,w,h,flip)
    if key not in PART_CACHE:
        if len(PART_CACHE)>900: PART_CACHE.clear()
        im=source.resize((w,h),Image.Resampling.BICUBIC)
        if flip: im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        PART_CACHE[key]=im
    return PART_CACHE[key]

def joint(can,n,target,pivot,w=None,h=None,angle=0,flip=False):
    """Rotate around the registered neck/shoulder/hinge, never around sprite center."""
    im=component(n,w,h,flip); px=pivot[0]*im.width; py=pivot[1]*im.height
    if flip: px=im.width-px
    angle=round(angle*2)/2
    r=math.radians(angle); dx=px-im.width/2; dy=py-im.height/2
    turned=im.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    ax=turned.width/2+dx*math.cos(r)+dy*math.sin(r)
    ay=turned.height/2-dx*math.sin(r)+dy*math.cos(r)
    can.alpha_composite(turned,(round(target[0]-ax),round(target[1]-ay)))

def dust_puff(can,u,x,y):
    age=u-.20
    if not 0<=age<.6: return
    fx=Image.new('RGBA',can.size); d=ImageDraw.Draw(fx)
    for j in range(16):
        side=-1 if j%2 else 1; r=8+age*24; xx=x+side*(380+j*5+age*180); yy=y+9-age*(20+j*3)
        d.ellipse((xx-r,yy-r*.45,xx+r,yy+r*.45),fill=(221,172,103,int(120*(1-age/.6))))
    can.alpha_composite(fx.filter(ImageFilter.GaussianBlur(2)))

def red_glow(can,x,y,strength,u):
    if strength<=0: return
    fx=Image.new('RGBA',can.size); d=ImageDraw.Draw(fx)
    pulse=.72+.28*math.sin(u*8)
    for radius in range(220,15,-16):
        d.ellipse((x-radius,y-radius*.58,x+radius,y+radius*.58),fill=(255,25,0,int(strength*pulse*(4+50*(1-radius/230)**2))))
    can.alpha_composite(fx.filter(ImageFilter.GaussianBlur(19)))

BUTTON=(323,1230)
def briefcase_hook(can,u):
    """Desk impact, latch pops, lid hinge overshoot, light burst and safety-cover flip."""
    bottom=1480+4*math.exp(-u*8)*math.sin(u*28); x=480
    shadow=Image.new('RGBA',can.size); sd=ImageDraw.Draw(shadow)
    sd.ellipse((x-435,1465,x+435,1502),fill=(30,12,5,135))
    can.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    if u<.43:
        im=component('case_closed',w=880,h=330)
        put(can,im,x,bottom-im.height/2)
    else:
        opened=max(0,min(1,(u-.43)/.47)); overshoot=1+.055*math.exp(-max(0,u-.90)*7)*math.sin(max(0,u-.90)*22)
        lid_h=max(8,int(420*ease(opened)*overshoot))
        joint(can,'case_lid',(x,1160),( .5,1),w=885,h=lid_h,angle=1.5*math.sin(u*3)*math.exp(-u*2))
        put(can,component('case_inside',w=900,h=340),x,1310)
        burst=max(0,1-abs(u-.90)/.32)
        red_glow(can,*BUTTON,min(1,ease((u-.55)/.3)+burst),u)
        can.alpha_composite(Image.new('RGBA',can.size,(255,25,0,int(28*burst))))
        # Clear cover folds about its lower brass hinge; it never presses the button.
        flip=ease((u-.96)/.27)
        cover_h=int(55+130*math.sin(flip*math.pi/2))
        joint(can,'cover',(BUTTON[0]+90*flip,BUTTON[1]+55-20*flip),(.5,1),w=210,h=max(18,cover_h),angle=-50*flip)
        # Repeated soft red ring makes the painted button pulse without depressing it.
        d=ImageDraw.Draw(can); r=72+4*math.sin(u*8)
        d.ellipse((BUTTON[0]-r,BUTTON[1]-r*.43,BUTTON[0]+r,BUTTON[1]+r*.43),outline=(255,80+int(60*math.sin(u*8)**2),35),width=5)
    d=ImageDraw.Draw(can)
    for latch_x,delay in [(190,.32),(770,.40)]:
        jump=18*max(0,math.sin(min(1,max(0,(u-delay)/.18))*math.pi))
        if .22<u<.65:
            d.rounded_rectangle((latch_x-20,1315-jump,latch_x+20,1338-jump),5,fill=(221,166,67),outline=(52,29,12),width=4)
        if delay<u<delay+.12:
            flash(can,latch_x,1310-jump,12)

    dust_puff(can,u,x,bottom)
