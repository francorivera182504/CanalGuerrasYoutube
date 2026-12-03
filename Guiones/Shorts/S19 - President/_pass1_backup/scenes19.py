"""Twelve illustrated POV beats. Times are scene-relative."""
B = {n: bg(f'bg_{n}.png') for n in ['hook','football','biscuit','troops','stockpile','decision','airforce','beast','codename','road']}
S = {n: sprite(f'spr_{n}.png') for n in ['briefcase','president','plane']}

def alarm(can,u,strength=1):
    can.alpha_composite(Image.new('RGBA',can.size,(230,12,0,int(strength*(15+19*(.5+.5*math.cos(u*7)))))))
    d=ImageDraw.Draw(can); r=34+8*math.sin(u*7)
    d.ellipse((80-r,130-r,80+r,130+r),fill=(255,75,35),outline=(65,20,10),width=7)

def scene(sid,u,dur):
    idx=int(sid); q=max(0,min(1,u/max(.1,dur)))
    names=['hook','football','biscuit','troops','stockpile','decision','airforce','airforce','beast','codename','road','hook']
    can=camera(B[names[idx-1]],q*6,(1.0,1.075),pan=((idx%3-1)*24,16),shake_age=u if idx==1 else -1)
    labels={1:('NUCLEAR FOOTBALL',None),2:('ATTACK OPTIONS','NO BUTTON'),3:('THE BISCUIT','IDENTITY CODES'),4:('~1.3 MILLION','ACTIVE DUTY'),5:('3,748 WARHEADS','2023 STOCKPILE'),6:('MINUTES TO DECIDE',None),7:('AIR FORCE ONE','WHEN ABOARD'),8:('MIDAIR REFUELING','VC-25A CAPABILITY'),9:('THE BEAST','ARMORED LIMO'),10:('CODE NAME',None),11:('PUBLIC ROADS','SOMEONE ELSE DRIVES'),12:('TAKE THE JOB?','YOUR CALL')}
    if idx==1:
        alarm(can,u)
        # Opening motion is underway on frame zero; the case snaps upright.
        case=spr('briefcase',840+70*ease(u/.5)); k=.22+.78*ease((u+.06)/.43)
        case=case.resize((case.width,max(1,int(case.height*k))),Image.Resampling.BICUBIC)
        put(can,case,535+9*math.sin(u*35)*math.exp(-u*5),1500-case.height/2)
    elif idx in (5,6): alarm(can,u,.35 if idx==5 else .75)
    elif idx==8:
        # Reuse the generated sky above the parked aircraft.
        sky=B['airforce']; sky=sky.crop((0,0,sky.width,int(sky.height*.25)))
        can=sky.resize((W,H),Image.Resampling.BILINEAR).convert('RGBA')
        px=465+110*q; py=970-65*q+6*math.sin(u*3)
        put(can,spr('plane',980,rot=-2),px,py)
        d=ImageDraw.Draw(can)
        # Off-screen tanker boom, illustrative only.
        d.line((W+80,430,760,690,px+340,py-160),fill=(46,35,30),width=24)
        d.line((W+80,425,760,685,px+340,py-165),fill=(181,146,99),width=12)
    elif idx==10:
        d=ImageDraw.Draw(can)
        for j in range(3):
            r=45+(u*70+j*44)%150
            d.arc((150-r,1230-r,150+r,1230+r),-55,55,fill=(255,210,70),width=6)
    elif idx==12:
        can=camera(B['airforce'],q*6,(1.0,1.04))
        can.alpha_composite(Image.new('RGBA',can.size,(15,10,8,160)))
        person=spr('president',430); x=420+140*ease(u/2.3); foot=1695+4*abs(math.sin(u*7))
        ImageDraw.Draw(can).ellipse((x-140,foot-15,x+140,foot+24),fill=(18,12,8,210))
        put(can,person,x,foot-person.height/2)
    if idx in (4,7,9):
        d=ImageDraw.Draw(can)
        for j in range(16):
            x=(j*211+u*12)%W; y=(j*347-u*27)%H
            d.ellipse((x,y,x+3,y+3),fill=(255,203,105,160))
    a,b=labels[idx]
    tag(can,a,540,135,u-(.35 if idx==1 else .15),size=min(66,int(900/max(1,len(a)))))
    if b: tag(can,b,540,1340,u-.9,size=min(56,int(900/len(b))))
    return can

def EVENTS(SC):
    return [{'t':0,'type':'click','vol':.12},{'t':.2,'type':'boom','vol':.07},
            {'t':SC['007'][0],'type':'planes','vol':.055,'d':1.6},
            {'t':SC['008'][0],'type':'planes','vol':.045,'d':1.4}]+[
            {'t':SC[s][0]+.2,'type':'pop','vol':.045} for s in SC if s!='001']
