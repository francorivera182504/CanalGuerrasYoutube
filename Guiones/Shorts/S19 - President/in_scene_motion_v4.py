"""Pose-specific, feathered motion inside the original scene art.

Feet, rail grips, seat edges, outlines and contact shadows remain in their painted
positions. No generic body, replacement head, detached mouth or arm is used.
"""
NAMES=['hook','football','biscuit','troops','stockpile','decision','boarding','refuel','beast','codename','road','ending']
ART={f'{i:03}':Image.open(os.path.join(C,'v4',f'scene_{n}.png')).convert('RGB') for i,n in enumerate(NAMES,1)}
REGIONS={
 '001':[(590,490,910,825,'head'),(800,830,1015,1090,'body')],
 '002':[(410,70,840,380,'head')],
 '003':[(315,235,850,680,'head'),(635,1030,945,1225,'body')],
 '004':[(710,265,1005,650,'head'),(650,730,990,1150,'body')],
 '005':[(595,325,960,760,'head'),(660,840,1010,1180,'body')],
 '006':[(255,365,790,945,'head'),(255,1020,745,1215,'body')],
 '007':[(215,295,345,435,'head'),(195,450,360,695,'body')],
 '008':[],
 '009':[(237,575,347,727,'window')],
 '010':[(720,465,845,625,'head'),(720,675,860,905,'body')],
 '011':[(585,380,945,790,'head'),(630,840,1005,1145,'body')],
 '012':[(350,380,725,805,'head'),(265,840,885,1115,'body')]}

MASKS={}
for sid,regions in REGIONS.items():
    for j,(x0,y0,x1,y1,kind) in enumerate(regions):
        w,h=x1-x0,y1-y0; m=Image.new('L',(w,h)); d=ImageDraw.Draw(m)
        inset=16 if kind!='window' else 12
        d.ellipse((inset,inset,w-inset,h-inset),fill=255)
        m=m.filter(ImageFilter.GaussianBlur(12 if kind!='window' else 6))
        ImageDraw.Draw(m).rectangle((0,0,w-1,h-1),outline=0,width=8)
        MASKS[(sid,j)]=m

def in_scene_motion(sid,u):
    original=ART[sid]; out=original.copy(); t=SC[sid][0]+u
    for j,(x0,y0,x1,y1,kind) in enumerate(REGIONS[sid]):
        patch=original.crop((x0,y0,x1,y1)); w,h=patch.size; cx,cy=w/2,h/2
        phase=t*1.65+int(sid)*.79
        if kind=='head':
            dx=.65*math.sin(phase*.8); dy=1.15*math.sin(phase)
            angle=math.radians(.10*math.sin(phase*.65)); scale=1+.0012*math.sin(phase*.9)
        elif kind=='body':
            dx=0; dy=.35*math.sin(phase*.6); angle=0; scale=1+.0032*math.sin(phase*.65)
        else:
            # Person stays inside the car's original glass and seat boundaries.
            dx=0; dy=.32*math.sin(phase); angle=0; scale=1
        a=math.cos(angle)/scale; b=-math.sin(angle)/scale
        d=math.sin(angle)/scale; e=math.cos(angle)/scale
        moved=patch.transform((w,h),Image.Transform.AFFINE,
            (a,b,cx-a*cx-b*cy-dx,d,e,cy-d*cx-e*cy-dy),Image.Resampling.BICUBIC)
        out.paste(moved,(x0,y0),MASKS[(sid,j)])
    return out

def source_box(sid,u,dur):
    im=ART[sid]; duration=TOTAL-SC[sid][0] if sid=='012' else dur
    q=max(0,min(1,u/max(.1,duration)))
    z=1+.016*ease(q)
    if sid=='012': z=1+.075*ease(q)
    if sid=='004': cx=579
    elif sid=='011': cx=555
    else: cx=im.width/2
    cy=im.height/2; ch=im.height/z; cw=ch*W/H
    if sid=='012': cx+=12*ease(q)
    return (cx-cw/2,cy-ch/2,cx+cw/2,cy+ch/2)

def scene_camera(im,sid,u,dur):
    return im.crop(tuple(round(v) for v in source_box(sid,u,dur))).resize((W,H),Image.Resampling.BICUBIC).convert('RGBA')

# Native-pixel foreground arm from the SAME leaning illustration, not another pose.
_arm_polygon=[(510,880),(629,880),(628,920),(615,960),(584,1002),(560,1038),
 (540,1074),(518,1107),(499,1137),(473,1156),(450,1158),(432,1190),
 (408,1207),(384,1225),(369,1229),(355,1218),(337,1253),(322,1275),
 (306,1284),(290,1276),(285,1264),(294,1236),(301,1215),(287,1212),
 (270,1213),(257,1208),(247,1197),(241,1180),(239,1150),(240,1136),
 (251,1121),(276,1105),(302,1088),(329,1075),(348,1051),(350,1040),
 (382,1005),(418,967),(458,925)]
HOOK_ARM_MASK=Image.new('L',ART['001'].size)
ImageDraw.Draw(HOOK_ARM_MASK).polygon(_arm_polygon,fill=255)
HOOK_ARM_MASK=HOOK_ARM_MASK.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(.75))
_arm=ART['001'].convert('RGBA'); _arm.putalpha(HOOK_ARM_MASK)
HOOK_ARM=_arm.resize((1178,1766),Image.Resampling.BICUBIC)
_desk=ART['001'].crop((0,1320,1024,1536)).resize((1178,680),Image.Resampling.BICUBIC)
_edge=Image.new('L',(1178,1766),255); _ed=ImageDraw.Draw(_edge)
for _y in range(115):
    _ed.line((0,1765-_y,1178,1765-_y),fill=int(255*_y/115))

def hook_scene(u):
    # Reframe the complete leaning painting upward; extend only the desk texture.
    can=Image.new('RGBA',(W,H),(116,55,18,255)); can.alpha_composite(_desk.convert('RGBA'),(-49,1240))
    plate=in_scene_motion('001',u).resize((1178,1766),Image.Resampling.BICUBIC).convert('RGBA')
    plate.putalpha(_edge); can.alpha_composite(plate,(-49,-330))
    briefcase_hook(can,u)
    if u>=.43: can.alpha_composite(HOOK_ARM,(-49,-330))
    return can

# Face rectangles are used by the dense review's label collision checks.
FACE_RECTS={
 '001':(600,525,895,805),'002':(405,70,850,400),
 '003':(300,160,880,700),'004':(710,285,1024,690),
 '005':(570,350,970,800),'006':(205,390,850,1000),
 '007':(220,305,345,435),'008':None,'009':(235,580,350,735),
 '010':(715,475,845,625),'011':(570,400,950,795),'012':(355,400,725,820)}

def face_on_screen(sid,u,dur):
    box=FACE_RECTS[sid]
    if box is None: return None
    if sid=='001': return tuple(v*1.15+(-49 if i%2==0 else -330) for i,v in enumerate(box))
    a,b,c,d=source_box(sid,u,dur); sx=W/(c-a); sy=H/(d-b)
    return ((box[0]-a)*sx,(box[1]-b)*sy,(box[2]-a)*sx,(box[3]-b)*sy)
