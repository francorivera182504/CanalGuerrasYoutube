"""Cut-out rig, audio envelope and hinged prop helpers, executed by scenes19.py."""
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

PART_NAMES=['pres_body','pres_head_closed','pres_head_talk','pres_head_blink','pres_arm_point','pres_arm_rest','pres_arm_salute','pres_arm_phone','case_closed','case_lid','case_inside','cover']
P={n:keyed(n,n=='cover') for n in PART_NAMES}
# All head states share a registered silhouette and neck pivot.
HEAD_SIZE=(250,round(250*P['pres_head_closed'].height/P['pres_head_closed'].width))
for n in ['pres_head_closed','pres_head_talk','pres_head_blink']:
    P[n]=P[n].resize(HEAD_SIZE,Image.Resampling.LANCZOS)

with wave.open(os.path.join(HERE,'voz.wav'),'rb') as wf:
    sr=wf.getframerate(); channels=wf.getnchannels(); width=wf.getsampwidth()
    assert width==2, 'Expected signed 16-bit narration WAV'
    samples=np.frombuffer(wf.readframes(wf.getnframes()),dtype='<i2').astype(np.float32)/32768
    if channels>1: samples=samples.reshape(-1,channels).mean(axis=1)
hop=round(sr/FPS); samples=np.pad(samples,(0,(-len(samples))%hop))
RMS=np.sqrt(np.mean(samples.reshape(-1,hop)**2,axis=1))
SPEECH_THRESHOLD=max(.009,float(np.quantile(RMS[RMS>.005],.44)))
BLINKS=[]; bt=2.55; bi=0
while bt<TOTAL+1:
    BLINKS.append(bt); bt += [2.75,3.35,2.3,3.7][bi%4]; bi+=1

def face_state(t):
    if any(b<=t<b+.13 for b in BLINKS): return 'pres_head_blink'
    i=int(t*FPS)
    return 'pres_head_talk' if 0<=i<len(RMS) and RMS[i]>SPEECH_THRESHOLD else 'pres_head_closed'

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

ARM_REG={
 'rest':('pres_arm_rest',(.65,.10),None,550),
 'point':('pres_arm_point',(.90,.43),530,None),
 'salute':('pres_arm_salute',(.66,.81),None,350),
 'phone':('pres_arm_phone',(.25,.80),None,300)}
POINT_TIP=(.012,.44)

def puppet(can,sid,u,dur,cx,foot,scale=1,pose='rest',goal=None,flip=False,lean=0,arm_only=False):
    """Breathing body, registered speaking/blinking head and shoulder-driven right arm."""
    t=SC[sid][0]+u
    breath=1+.007*math.sin(t*3.3); top=1480-1180*breath
    react=max(0,1-abs(u-spoken(sid,'million' if sid=='004' else 'thousand',.8))/.42) if sid in ('004','005') else 0
    lean += 1.4*math.sin(t*2.7)+react*5*math.sin(u*24)
    theta=math.radians(lean)
    def world(x,y):
        dx=(x-450)*scale; dy=(y-1480)*scale
        return (cx+dx*math.cos(theta)+dy*math.sin(theta),foot-dx*math.sin(theta)+dy*math.cos(theta))
    shoulder=world(285,top+140)
    if not arm_only:
        neck=world(450,top+35+3*math.sin(t*7))
        # Skin tab extends well inside the collar; body is drawn over its lower edge.
        joint(can,face_state(t),neck,(.5,.87),w=250*scale,angle=lean+3.5*math.sin(t*3.8)+react*7*math.sin(u*35))
        joint(can,'pres_body',world(450,1480),(.434,1),h=1180*scale*breath,angle=lean)
    name,pivot,aw,ah=ARM_REG[pose]
    angle=lean+2.5*math.sin(t*6)
    aw=aw*scale if aw else None; ah=ah*scale if ah else None
    if pose=='salute': angle += 32*(1-ease(u/.5))
    if pose=='phone': angle += 12+3*math.sin(u*3)+30*(1-ease((u-max(.2,spoken(sid,'minutes')-.55))/.35))
    if pose=='point':
        angle += 12*math.sin(u*4)
        if goal is not None:
            im=component(name,w=aw,flip=flip)
            px=pivot[0] if not flip else 1-pivot[0]
            tx=POINT_TIP[0] if not flip else 1-POINT_TIP[0]
            vx=(tx-px)*im.width; vy=(POINT_TIP[1]-pivot[1])*im.height
            dx=goal[0]-shoulder[0]; dy=goal[1]-shoulder[1]
            reach=math.hypot(dx,dy)/max(1,math.hypot(vx,vy))
            aw*=max(.58,min(1.22,reach))
            angle=math.degrees(math.atan2(-dy,dx)-math.atan2(-vy,vx))
    joint(can,name,shoulder,pivot,w=aw,h=ah,angle=angle,flip=flip)
    finger=None
    if pose=='point':
        im=component(name,w=aw,h=ah,flip=flip)
        px=pivot[0] if not flip else 1-pivot[0]; tx=POINT_TIP[0] if not flip else 1-POINT_TIP[0]
        vx=(tx-px)*im.width; vy=(POINT_TIP[1]-pivot[1])*im.height
        r=math.radians(round(angle*2)/2)
        finger=(shoulder[0]+vx*math.cos(r)+vy*math.sin(r),shoulder[1]-vx*math.sin(r)+vy*math.cos(r))
    return {'shoulder':shoulder,'finger':finger,'face':face_state(t)}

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
    landed=ease((u+.035)/.23); bottom=1050+430*landed
    bounce=0 if u<.22 else 16*math.exp(-(u-.22)*9)*math.sin((u-.22)*30)
    bottom+=bounce; x=480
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
