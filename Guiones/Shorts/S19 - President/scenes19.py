"""S19 pass four: integrated scene art, bounded local motion, clean cuts."""
exec(open(os.path.join(HERE,'case19_v4.py'),encoding='utf-8').read())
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


exec(open(os.path.join(HERE,'in_scene_motion_v4.py'),encoding='utf-8').read())
# Preserve aircraft proportions and blend the full-width artwork into full-bleed sky.
_refuel=ART['008'].convert('RGBA')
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


LABELS={1:('NUCLEAR FOOTBALL',None),2:('ATTACK OPTIONS','ALWAYS NEARBY'),3:('THE BISCUIT','IDENTITY CODES'),4:('~1.3 MILLION','ACTIVE DUTY'),5:('~3,750 WARHEADS','2023 STOCKPILE'),6:('MINUTES TO DECIDE',None),7:('AIR FORCE ONE','WHEN ABOARD'),8:('MIDAIR REFUELING','VC-25A CAPABILITY'),9:('THE BEAST','ARMORED LIMO'),10:('CODE NAME',None),11:('PUBLIC ROADS','SOMEONE ELSE DRIVES'),12:('TAKE THE JOB?','YOUR CALL')}
TAG_LAYOUT={f'{i:03}':[(540,135),(540,1340)] for i in range(1,13)}
TAG_LAYOUT['001'][0]=(355,150)
TAG_LAYOUT['002'][0]=(540,600)
TAG_LAYOUT['003'][0]=(540,1000)

def scene(sid,u,dur):
    idx=int(sid)
    if idx==1:
        can=hook_scene(u)
    elif idx==8:
        q=max(0,min(1,u/max(.1,dur)))
        can=scene_camera(ART[sid],sid,u,dur)
        can.alpha_composite(REFUEL_FIT,(int(-4-4*q),int(144-20*q+4*math.sin(u*1.1))))
        can.alpha_composite(REFUEL_CLOUDS,(int(-35-80*q),1485+int(6*math.sin(u))))
    else:
        can=scene_camera(in_scene_motion(sid,u),sid,u,dur)
    a,b=LABELS[idx]; ca,cb=CUES[sid]
    x,y=TAG_LAYOUT[sid][0]
    tag(can,a,x,y,u-ca,size=44 if idx==1 else 54 if idx==3 else min(66,int(900/max(1,len(a)))))
    if b:
        x,y=TAG_LAYOUT[sid][1]
        tag(can,b,x,y,u-cb,size=min(56,int(900/len(b))))
    return can

def EVENTS(SC):
    return [{'t':.20,'type':'thud','vol':.14},
            {'t':.32,'type':'click','vol':.075}, {'t':.40,'type':'click','vol':.065},
            {'t':.78,'type':'alarm','vol':.038,'d':2.0},
            *[{'t':t,'type':'beep','vol':.035} for t in (1.18,1.83,2.48)],
            {'t':SC['007'][0],'type':'planes','vol':.045,'d':1.4},
            {'t':SC['008'][0],'type':'planes','vol':.04,'d':1.3}]+[
            {'t':SC[s][0]+CUES[s][0],'type':'pop','vol':.035} for s in SC if s!='001']
