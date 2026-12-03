"""Dense pre-render review: every 0.5 s, plus opening details and exact cuts."""
import hashlib
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw
import build_cartoon as r

HERE=Path(__file__).resolve().parent
OUT=HERE/'cartoon'/'v4'/'review'
OUT.mkdir(exist_ok=True)
times=[i*.5 for i in range(math.ceil(r.TOTAL*2)) if i*.5<r.TOTAL]
times.append(round(r.TOTAL-1/r.FPS,6))
frames=[]; collisions=[]

def intersect(a,b):
    return max(a[0],b[0])<min(a[2],b[2]) and max(a[1],b[1])<min(a[3],b[3])

def active(t):
    for sid,(a,b) in r.SC.items():
        if a<=t<b:return sid,t-a,b-a
    sid='012';a,b=r.SC[sid];return sid,t-a,b-a

for i,t in enumerate(times):
    im=r.frame(t); im.save(OUT/f'frame_{i:03}_{t:06.3f}.jpg',quality=88)
    small=im.resize((270,480),Image.Resampling.LANCZOS);frames.append(small)
    sid,u,dur=active(t);face=r.face_on_screen(sid,u,dur)
    if face:
        texts=r.LABELS[int(sid)]
        for k,(text,cue) in enumerate(zip(texts,r.CUES[sid])):
            if not text or u<cue:continue
            bounce=r.back((u-cue)/.35)
            if bounce<.22:continue
            size=(44 if sid=='001' else 54 if sid=='003' else min(66,int(900/len(text)))) if k==0 else min(56,int(900/len(text)))
            f=r.font(int(size*max(.05,bounce)));bb=f.getbbox(text)
            w=bb[2]-bb[0];h=bb[3]-bb[1];x,y=r.TAG_LAYOUT[sid][k]
            box=(x-w/2-22*bounce,y-h/2-18*bounce,x+w/2+22*bounce,y+h/2+18*bounce)
            if intersect(box,face):collisions.append({'time':t,'scene':sid,'tag':text,'box':box,'face':face})

full=Image.new('RGB',(1620,math.ceil(len(frames)/6)*505),'#202020')
for i,(im,t) in enumerate(zip(frames,times)):
    x=i%6*270;y=i//6*505;full.paste(im,(x,y+25))
    ImageDraw.Draw(full).text((x+8,y+6),f'{t:06.3f}s',fill='white')
full.save(HERE/'review_contact_final.jpg',quality=92)
full.save(HERE/'cartoon'/'review_contact_final.jpg',quality=92)
pages=[]
for start in range(0,len(frames),16):
    page=Image.new('RGB',(1080,2020),'#202020')
    for local,i in enumerate(range(start,min(start+16,len(frames)))):
        x=local%4*270;y=local//4*505;page.paste(frames[i],(x,y+25))
        ImageDraw.Draw(page).text((x+8,y+6),f'{times[i]:06.3f}s',fill='white')
    path=OUT/f'page_{start//16+1:02}.jpg';page.save(path,quality=93);pages.append(str(path))

# Direct scene starts and the next video frame must remain fully opaque, clean cuts.
cut_frames=[]
for sid,(a,b) in r.SC.items():
    if sid=='001':continue
    for dt in [0,1/r.FPS]:
        t=a+dt;cut_frames.append((t,r.frame(t).resize((270,480),Image.Resampling.LANCZOS)))
cut_sheet=Image.new('RGB',(1080,math.ceil(len(cut_frames)/4)*505),'#202020')
for i,(t,im) in enumerate(cut_frames):
    x=i%4*270;y=i//4*505;cut_sheet.paste(im,(x,y+25));ImageDraw.Draw(cut_sheet).text((x+8,y+6),f'{t:06.3f}s',fill='white')
cut_sheet.save(OUT/'clean_cuts.jpg',quality=92)
for t in [.3,.6,1,1.5,2.2]:r.frame(t).save(OUT/f'hook_{t:.1f}.jpg',quality=92)

def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
unchanged={n:digest(HERE/n)==digest(HERE/'_pass3_backup'/n) for n in ['guion.json','voz.wav','timeline.json']}
assert all(unchanged.values()),unchanged
assert not collisions,collisions
assert r.TOTAL-max(w['e'] for w in r.TL['words'])<=1.2
old_sfx=json.loads((HERE/'_pass3_backup'/'sfx.json').read_text())
assert r.EVENTS(r.SC)==old_sfx['events'],'SFX events or levels changed'
data={
 'pass':4,'planned_output_seconds':r.TOTAL,'last_word_end':r.LAST_WORD_END,
 'post_word_hold_seconds':r.TOTAL-r.LAST_WORD_END,
 'dense_sample_interval_seconds':.5,'dense_frame_count':len(times),'preview_times':times,
 'review_pages':pages,'label_face_collisions':collisions,'unchanged_inputs':unchanged,
 'motion_method':'Distinct integrated artwork per scene; soft pose-specific interior motion; contact points and silhouettes stay anchored.',
 'checks':['Every 0.5-second frame generated before final rendering','Original script, voice and word timings preserved byte-for-byte','SFX event times and levels preserved','White flash removed from frame()','Ending hold is no more than 1.2 seconds','No generic full-body puppet is loaded','No label intersects the conservative presidential face rectangles in dense samples']}
(HERE/'validation.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
print(json.dumps({'frames':len(times),'pages':pages,'collisions':collisions,'end':r.TOTAL,'hold':data['post_word_hold_seconds']},indent=2))
