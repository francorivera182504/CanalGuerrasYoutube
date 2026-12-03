"""Twelve illustrated POV beats. Times are scene-relative."""
B = {n: bg(f'bg_{n}.png') for n in ['hook','football','biscuit','troops','stockpile','decision','airforce','beast','codename','road','refuel']}
exec(open(os.path.join(HERE,'puppet19.py'),encoding='utf-8').read())

# Timings come from the newly generated word boundaries, in scene-relative seconds.
def spoken(sid,word,fallback=.15):
    for item in TL['words']:
        if item['scene']==sid and item['w'].lower().strip(".,:?!'")==word:
            return max(.12,item['s']-SC[sid][0]-.12)
    return fallback

CUES={
 '001':(.35,.9),
 '002':(spoken('002','football'),spoken('002','everywhere')),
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
    names=['hook','football','biscuit','troops','stockpile','decision','airforce','refuel','beast','codename','road','airforce']
    can=camera(B[names[idx-1]],q*6,(1.0,1.055),pan=((idx%3-1)*20,12),shake_age=u-.2 if idx==1 else -1)
    base=can.copy()
    labels={1:('NUCLEAR FOOTBALL',None),2:('ATTACK OPTIONS','ALWAYS NEARBY'),3:('THE BISCUIT','IDENTITY CODES'),4:('~1.3 MILLION','ACTIVE DUTY'),5:('~3,750 WARHEADS','2023 STOCKPILE'),6:('MINUTES TO DECIDE',None),7:('AIR FORCE ONE','WHEN ABOARD'),8:('MIDAIR REFUELING','VC-25A CAPABILITY'),9:('THE BEAST','ARMORED LIMO'),10:('CODE NAME',None),11:('PUBLIC ROADS','SOMEONE ELSE DRIVES'),12:('TAKE THE JOB?','YOUR CALL')}
    if idx==1:
        alarm(can,u,.8)
        x=800+280*(1-ease((u+.08)/.65)); foot=1850+5*math.sin(u*8)
        hover=1.25<=u<=3.02
        goal=None
        if hover:
            k=ease((u-1.25)/.3)*(1-ease((u-2.55)/.47))
            goal=(650+(BUTTON[0]-650)*k+7*math.sin(u*5)*k,
                  min(BUTTON[1]-80,1130+75*k+4*math.sin(u*7)))
        puppet(can,sid,u,dur,x,foot,1.05,pose='point' if hover else 'rest',goal=goal)
        # Restore the foreground desk; torso and feet stay behind it.
        can.alpha_composite(base.crop((0,1475,W,H)),(0,1475))
        briefcase_hook(can,u)
        if hover: puppet(can,sid,u,dur,x,foot,1.05,pose='point',goal=goal,arm_only=True)
    elif idx==2:
        x=825+130*(1-ease(u/.6))
        puppet(can,sid,u,dur,x,2070,1.05,pose='point' if u>spoken(sid,'follows') else 'rest',goal=(430,1130))
    elif idx==3:
        # A blank authentication-card callout, distinct from actual launch codes.
        d=ImageDraw.Draw(can); cy=1010+10*math.sin(u*2)
        d.rounded_rectangle((95,cy-100,405,cy+100),18,fill=(69,39,20),outline=(35,20,10),width=8)
        d.rounded_rectangle((85,cy-110,395,cy+90),18,fill=(255,225,170),outline=(65,35,15),width=8)
        d.line((110,cy-65,355,cy-65),fill=(225,177,100),width=10)
        puppet(can,sid,u,dur,790+120*(1-ease(u/.6)),1880,1,pose='point',goal=(365,cy-15))
    elif idx==4:
        puppet(can,sid,u,dur,780+160*(1-ease(u/.65)),1820,.90,pose='salute')
    elif idx==5:
        alarm(can,u,.28)
        puppet(can,sid,u,dur,800+140*(1-ease(u/.55)),1880,.98,pose='point' if u>.4 else 'rest',goal=(320,900+22*math.sin(u*3)))
    elif idx==6:
        alarm(can,u,.55)
        puppet(can,sid,u,dur,700,2685,1.65,pose='phone' if u>max(.2,spoken(sid,'minutes')-.55) else 'rest',lean=.8*math.sin(u*9))
    elif idx==7:
        x=-130+530*ease(u/max(.6,dur*.65)); foot=1740-7*abs(math.sin(u*8))
        ImageDraw.Draw(can).ellipse((x-100,foot-5,x+100,foot+20),fill=(25,17,12,160))
        puppet(can,sid,u,dur,x,foot,.64,pose='point' if u>1.2 else 'rest',goal=(580,1030),flip=True)
    elif idx==8:
        can=camera(B['refuel'],q*6,(1.0,1.025),pan=(-12,8))
        can.alpha_composite(REFUEL_FIT,(int(-4-4*q),int(144-20*q+4*math.sin(u*1.1))))
        can.alpha_composite(REFUEL_CLOUDS,(int(-35-80*q),1485+int(6*math.sin(u))))
    elif idx==9:
        x=220+130*ease(u/1.4); foot=1770-6*abs(math.sin(u*7))
        ImageDraw.Draw(can).ellipse((x-100,foot-8,x+100,foot+17),fill=(18,12,8,170))
        puppet(can,sid,u,dur,x,foot,.64,pose='point' if u>.65 else 'rest',goal=(540,1120),flip=True)
    elif idx==10:
        puppet(can,sid,u,dur,930-100*ease(u/.8),1500-4*abs(math.sin(u*6)),.60,pose='point' if u>CUES[sid][0] else 'rest',goal=(550,1110))
        # Foreground agent stays in front of the walking president.
        can.alpha_composite(base.crop((0,0,500,H)),(0,0))
        d=ImageDraw.Draw(can)
        for j in range(3):
            r=45+(u*70+j*44)%150
            d.arc((150-r,1230-r,150+r,1230+r),-55,55,fill=(255,210,70),width=6)
    elif idx==11:
        puppet(can,sid,u,dur,720,2380,1.40,pose='point',goal=(360,1000),lean=-1)
        can.alpha_composite(base.crop((0,1580,W,H)),(0,1580))
    else:
        can.alpha_composite(Image.new('RGBA',can.size,(15,10,8,100)))
        x=240+300*ease(u/max(.6,dur*.65)); foot=1775-6*abs(math.sin(u*7))
        ImageDraw.Draw(can).ellipse((x-110,foot-6,x+110,foot+20),fill=(18,12,8,185))
        puppet(can,sid,u,dur,x,foot,.80,pose='point' if 1.0<u<3.2 else 'rest',goal=(240,1180))
    a,b=labels[idx]; ca,cb=CUES[sid]
    tag(can,a,540,135,u-ca,size=min(66,int(900/max(1,len(a)))))
    if b: tag(can,b,540,1340,u-cb,size=min(56,int(900/len(b))))
    return can


def EVENTS(SC):
    return [{'t':.20,'type':'thud','vol':.14},
            {'t':.32,'type':'click','vol':.075}, {'t':.40,'type':'click','vol':.065},
            {'t':.78,'type':'alarm','vol':.038,'d':2.0},
            *[{'t':t,'type':'beep','vol':.035} for t in (1.18,1.83,2.48)],
            {'t':SC['007'][0],'type':'planes','vol':.045,'d':1.4},
            {'t':SC['008'][0],'type':'planes','vol':.04,'d':1.3}]+[
            {'t':SC[s][0]+CUES[s][0],'type':'pop','vol':.035} for s in SC if s!='001']
