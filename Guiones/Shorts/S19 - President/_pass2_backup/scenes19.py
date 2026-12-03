"""Twelve illustrated POV beats. Times are scene-relative."""
B = {n: bg(f'bg_{n}.png') for n in ['hook','football','biscuit','troops','stockpile','decision','airforce','beast','codename','road','refuel']}
S = {n: sprite(f'spr_{n}.png') for n in ['briefcase','president','plane']}

# Timings come from the newly generated word boundaries, in scene-relative seconds.
def spoken(sid,word,fallback=.15):
    for item in TL['words']:
        if item['scene']==sid and item['w'].lower().strip(".,:?!'")==word:
            return max(.12,item['s']-SC[sid][0]-.12)
    return fallback

CUES={
 '001':(.35,.9),
 '002':(spoken('002','football'),spoken('002','big')),
 '003':(spoken('003','biscuit'),spoken('003','codes')),
 '004':(spoken('004','million'),spoken('004','active-duty')),
 '005':(.15,-.5),  # Dated context is fully visible from the first frame.
 '006':(spoken('006','minutes'),.9),
 '007':(spoken('007','air'),spoken('007','aboard')),
 '008':(spoken('008','refuel'),.2),
 '009':(spoken('009','beast'),.25),
 '010':(spoken('010','code'),.9),
 '011':(.15,spoken('011',"can't")),
 '012':(.15,spoken('012','comments'))}
# Keep every label readable for at least a second before its scene ends.
CUES={sid:(min(a,SC[sid][1]-SC[sid][0]-1.0),min(b,SC[sid][1]-SC[sid][0]-1.0)) for sid,(a,b) in CUES.items()}

# Preserve aircraft proportions and blend the full-width artwork into full-bleed sky.
_refuel=Image.open(os.path.join(C,'bg_refuel.png')).convert('RGBA')
REFUEL_FIT=_refuel.resize((1088,1632),Image.Resampling.LANCZOS)
_m=Image.new('L',REFUEL_FIT.size,255); _md=ImageDraw.Draw(_m)
for _y in range(120):
    _a=int(255*_y/120)
    _md.line((0,_y,1088,_y),fill=_a)
    _md.line((0,1631-_y,1088,1631-_y),fill=_a)
REFUEL_FIT.putalpha(_m)
REFUEL_CLOUDS=_refuel.crop((0,1170,1024,1536)).resize((1280,458),Image.Resampling.LANCZOS)
_m=Image.new('L',REFUEL_CLOUDS.size,0); _md=ImageDraw.Draw(_m)
for _y in range(458):
    _md.line((0,_y,1280,_y),fill=int(145*min(1,_y/160)))
REFUEL_CLOUDS.putalpha(_m)

def alarm(can,u,strength=1):
    can.alpha_composite(Image.new('RGBA',can.size,(230,12,0,int(strength*(15+19*(.5+.5*math.cos(u*7)))))))
    d=ImageDraw.Draw(can); r=34+8*math.sin(u*7)
    d.ellipse((80-r,130-r,80+r,130+r),fill=(255,75,35),outline=(65,20,10),width=7)

def scene(sid,u,dur):
    idx=int(sid); q=max(0,min(1,u/max(.1,dur)))
    names=['hook','football','biscuit','troops','stockpile','decision','airforce','refuel','beast','codename','road','hook']
    can=camera(B[names[idx-1]],q*6,(1.0,1.075),pan=((idx%3-1)*24,16),shake_age=u if idx==1 else -1)
    labels={1:('NUCLEAR FOOTBALL',None),2:('ATTACK OPTIONS','NO BUTTON'),3:('THE BISCUIT','IDENTITY CODES'),4:('~1.3 MILLION','ACTIVE DUTY'),5:('~3,750 WARHEADS','2023 STOCKPILE'),6:('MINUTES TO DECIDE',None),7:('AIR FORCE ONE','WHEN ABOARD'),8:('MIDAIR REFUELING','VC-25A CAPABILITY'),9:('THE BEAST','ARMORED LIMO'),10:('CODE NAME',None),11:('PUBLIC ROADS','SOMEONE ELSE DRIVES'),12:('TAKE THE JOB?','YOUR CALL')}
    if idx==4:
        # Frame to the right so both presidential eyes survive the 9:16 crop.
        im=B['troops']; z=1+.04*ease(q); cw,ch=W/z,H/z
        cx=im.width-W/2-16; cy=im.height/2+8*q
        can=im.crop((int(cx-cw/2),int(cy-ch/2),int(cx+cw/2),int(cy+ch/2))).resize((W,H),Image.Resampling.BILINEAR).convert('RGBA')
    if idx==1:
        alarm(can,u)
        # Opening motion is underway on frame zero; the case snaps upright.
        case=spr('briefcase',840+70*ease(u/.5)); k=.22+.78*ease((u+.06)/.43)
        case=case.resize((case.width,max(1,int(case.height*k))),Image.Resampling.BICUBIC)
        put(can,case,535+9*math.sin(u*35)*math.exp(-u*5),1500-case.height/2)
    elif idx in (5,6): alarm(can,u,.35 if idx==5 else .75)
    elif idx==8:
        # Full generated tanker/receiver scene; fit aircraft without cropping wings.
        can=camera(B['refuel'],q*6,(1.0,1.025),pan=(-12,8))
        x=-4-4*q; y=144-20*q+4*math.sin(u*1.1)
        can.alpha_composite(REFUEL_FIT,(int(x),int(y)))
        # Separate feathered foreground cloud band moves faster than the formation.
        can.alpha_composite(REFUEL_CLOUDS,(int(-35-80*q),1485+int(6*math.sin(u))))
    elif idx==10:
        d=ImageDraw.Draw(can)
        for j in range(3):
            r=45+(u*70+j*44)%150
            d.arc((150-r,1230-r,150+r,1230+r),-55,55,fill=(255,210,70),width=6)
    elif idx==12:
        can=camera(B['airforce'],q*6,(1.0,1.04))
        can.alpha_composite(Image.new('RGBA',can.size,(15,10,8,160)))
        person=spr('president',430); x=420+140*ease(u/max(.4,dur*.68)); foot=1695+4*abs(math.sin(u*7))
        ImageDraw.Draw(can).ellipse((x-140,foot-15,x+140,foot+24),fill=(18,12,8,210))
        put(can,person,x,foot-person.height/2)
    if idx in (4,7,9):
        d=ImageDraw.Draw(can)
        for j in range(16):
            x=(j*211+u*12)%W; y=(j*347-u*27)%H
            d.ellipse((x,y,x+3,y+3),fill=(255,203,105,160))
    a,b=labels[idx]
    ca,cb=CUES[sid]
    tag(can,a,540,430 if idx==2 else 135,u-ca,size=min(66,int(900/max(1,len(a)))))
    if b: tag(can,b,540,1340,u-cb,size=min(56,int(900/len(b))))
    return can

def EVENTS(SC):
    return [{'t':0,'type':'click','vol':.12},{'t':.2,'type':'boom','vol':.07},
            {'t':SC['007'][0],'type':'planes','vol':.055,'d':1.6},
            {'t':SC['008'][0],'type':'planes','vol':.045,'d':1.4}]+[
            {'t':SC[s][0]+CUES[s][0],'type':'pop','vol':.045} for s in SC if s!='001']
