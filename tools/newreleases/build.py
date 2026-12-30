"""Build the Buzzing Blends 'Our top 5 new releases' carousel.
Usage: python3 build.py tracks.json OUTDIR
tracks.json: {"date_label":"Friday 11 Dec","tracks":[{"artist","title","label","genre","art","bpm","key","camelot"}x5]}
bpm/key/camelot are optional (e.g. 126, "E Maj", "12B"); leave them out if unknown.
'art' is a path to a square image. Writes OUTDIR/ig/*.jpg (1080x1350) and OUTDIR/tiktok/*.jpg (1080x1920).
With --reel it writes only OUTDIR/reel/*.jpg (1080x1920, no SWIPE pill or page counter) for tools/newreleases/reel.py."""
import io, os, sys, json, cairosvg
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__))
Y='#F7C300'; K='#111111'; C='#F4F1EA'; G='#9C9A92'; L='#D3D1C7'
def U(sz):
    f=ImageFont.truetype(f'{HERE}/fonts/Unbounded.ttf',sz); f.set_variation_by_axes([800]); return f
def S(sz,w=700):
    f=ImageFont.truetype(f'{HERE}/fonts/SpaceGrotesk.ttf',sz); f.set_variation_by_axes([w]); return f
svg=open(f'{HERE}/logo.svg').read().replace('<rect width="600" height="600" fill="#111111"/>','').replace('width="600" height="600" viewBox="0 0 600 600"','width="440" height="300" viewBox="80 140 440 300"')
def logo(w):
    h=round(w*300/440); return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=w,output_height=h))).convert('RGBA')
W,H=1080,1350; MX=80; MW=W-2*MX
def wrap(d,t,f,maxw):
    out=[];cur=''
    for w in t.split():
        n=(cur+' '+w).strip()
        if d.textlength(n,font=f)<=maxw: cur=n
        else:
            if cur: out.append(cur)
            cur=w
    out.append(cur); return out
def topbar(im,d,right):
    lg=logo(70); im.paste(lg,(MX,64),lg)
    d.text((MX+84,64+24),'BUZZING BLENDS',font=U(26),fill=C,anchor='lm')
    d.text((W-MX,64+24),cfg.get('reel_tag','NEW MUSIC FRIDAY') if REEL else right,font=S(28),fill=G,anchor='rm')
def stripes(d,y,h=150,swipe=True):
    d.rectangle((0,y,W,H),fill=Y); sh=18; gap=(h-3*sh)/4
    for i in range(3):
        yy=y+gap+i*(sh+gap); d.rectangle((0,yy,W,yy+sh),fill=K)
    cy=y+h/2
    if swipe and not REEL:
        d.rounded_rectangle((W-MX-270,cy-42,W-MX,cy+42),42,fill=K); d.text((W-MX-135,cy),'SWIPE →',font=U(34),fill=Y,anchor='mm')
    tw=d.textlength('@buzzingblends',font=S(30))
    d.rounded_rectangle((MX,cy-36,MX+tw+48,cy+36),36,fill=K); d.text((MX+24,cy),'@buzzingblends',font=S(30),fill=Y,anchor='lm')
def pill(d,x,y,t,filled=False,sz=30):
    f=S(sz); tw=d.textlength(t,font=f); h=sz+30
    if filled: d.rounded_rectangle((x,y,x+tw+44,y+h),h/2,fill=Y); d.text((x+22,y+h/2),t,font=f,fill=K,anchor='lm')
    else: d.rounded_rectangle((x,y,x+tw+44,y+h),h/2,outline=Y,width=3); d.text((x+22,y+h/2),t,font=f,fill=Y,anchor='lm')
    return x+tw+44+14, h
def fit(d,text,fn,start,maxw,minsz=20):
    sz=start
    while sz>minsz and d.textlength(text,font=fn(sz))>maxw: sz-=2
    return fn(sz)
def art(p,s): return Image.open(p).convert('RGB').resize((s,s),Image.LANCZOS)

REEL='--reel' in sys.argv; sys.argv=[x for x in sys.argv if x!='--reel']
cfg=json.load(open(sys.argv[1])); OUT=sys.argv[2]; T=cfg['tracks']; N=len(T)+2
os.makedirs(f'{OUT}/ig',exist_ok=True); os.makedirs(f'{OUT}/tiktok',exist_ok=True)
if REEL: os.makedirs(f'{OUT}/reel',exist_ok=True)
slides=[]
# cover
im=Image.new('RGB',(W,H),K); d=ImageDraw.Draw(im); topbar(im,d,cfg.get('cover_tag','NEW MUSIC FRIDAY'))
y=170
for line,col in zip(cfg.get('cover_lines',['OUR TOP 5','NEW RELEASES']),[C,Y]):
    f=fit(d,line,U,120,MW); d.text((MX,y),line,font=f,fill=col); y+=f.size+14
y+=6; d.text((MX,y),cfg.get('cover_sub',f"Fresh picks from this week · {cfg.get('date_label','')}"),font=S(30,500),fill=L); y+=70
d.line((MX,y,W-MX,y),fill='#3a3a37',width=2); y+=30
k=1.0 if len(T)<=5 else max(0.55,(H-150-30-y)/(len(T)*112))  # shrink rows to fit a top 10
for i,t in enumerate(T,1):
    q=lambda v:int(round(v*k))
    d.text((MX,y+q(18)),f'{i:02d}',font=U(q(40)),fill=Y)
    im.paste(art(t['art'],q(90)),(MX+q(100),y))
    g=t['genre'].upper(); gf=S(q(20)); gw=d.textlength(g,font=gf)+q(28)
    d.rounded_rectangle((W-MX-gw,y+q(8),W-MX,y+q(42)),q(17),outline=Y,width=2); d.text((W-MX-q(14),y+q(25)),g,font=gf,fill=Y,anchor='rm')
    tx=MX+q(218); tw=W-MX-tx-gw-16
    if t.get('highlight'):
        d.rounded_rectangle((MX-16,y-q(12),W-MX+16,y+q(102)),18,outline=Y,width=3)
        hf=S(q(20)); hl=t.get('highlight_short',t['highlight']).upper(); hw=d.textlength(hl,font=hf)+q(28)
        d.rounded_rectangle((W-MX-gw-12-hw,y+q(8),W-MX-gw-12,y+q(42)),q(17),fill=Y); d.text((W-MX-gw-12-hw/2,y+q(25)),hl,font=hf,fill=K,anchor='mm')
        tw-=hw+12
    d.text((tx,y+q(4)),t['title'],font=fit(d,t['title'],S,q(34),tw),fill=C)
    sub=t['artist']+''.join(f' · {v}' for v in [f"{t['bpm']} BPM" if t.get('bpm') else '', t.get('camelot','')] if v)
    d.text((tx,y+q(50)),sub,font=fit(d,sub,lambda s:S(s,500),q(26),W-MX-tx),fill=G); y+=q(112)
stripes(d,H-150); slides.append(('1-cover',im))
# tracks
for i,t in enumerate(T,1):
    im=Image.new('RGB',(W,H),K); d=ImageDraw.Draw(im); topbar(im,d,f"{cfg.get('page_tag','NEW RELEASES')} · {i+1}/{N}")
    im.paste(art(t['art'],620),(MX,140))
    d.text((W-MX,130),f'{i:02d}',font=U(150),fill=Y,anchor='ra')
    sy=420
    if t.get('bpm'):
        d.text((W-MX,sy),'BPM',font=S(24),fill=G,anchor='ra'); d.text((W-MX,sy+30),str(t['bpm']),font=U(72),fill=C,anchor='ra'); sy+=140
    if t.get('key'):
        d.text((W-MX,sy),'KEY',font=S(24),fill=G,anchor='ra')
        kf=fit(d,t['key'].upper(),U,48,260); d.text((W-MX,sy+30),t['key'].upper(),font=kf,fill=C,anchor='ra'); sy+=30+kf.size+16
        if t.get('camelot'):
            cf=S(28); cw=d.textlength(t['camelot'],font=cf)+40
            d.rounded_rectangle((W-MX-cw,sy,W-MX,sy+46),23,fill=Y); d.text((W-MX-cw/2,sy+23),t['camelot'],font=cf,fill=K,anchor='mm')
    y=800; sz=88
    while sz>44:
        f=U(sz); lines=wrap(d,t['title'].upper(),f,MW)
        if all(d.textlength(x,font=f)<=MW for x in lines) and len(lines)*sz*1.08<=200: break
        sz-=2
    for x in lines: d.text((MX,y),x,font=f,fill=C); y+=int(sz*1.08)
    y+=16
    for x in wrap(d,t['artist'],S(42),MW): d.text((MX,y),x,font=S(42),fill=Y); y+=56
    if t.get('highlight'):
        y+=18; hf=U(30); hl=t['highlight'].upper(); hw=d.textlength(hl,font=hf)+48
        d.rounded_rectangle((MX,y,MX+hw,y+64),14,fill=Y); d.text((MX+24,y+32),hl,font=hf,fill=K,anchor='lm')
    py=H-150-50-56; x=MX
    for txt,filled in [(t['genre'].upper(),True),(t['label'].upper(),False)]+([(t['out'].upper(),False)] if t.get('out') else []):
        x,_=pill(d,x,py,txt,filled=filled,sz=26)
    stripes(d,H-150); slides.append((f'{i+1}-track',im))
# end
im=Image.new('RGB',(W,H),K); d=ImageDraw.Draw(im); topbar(im,d,f"{cfg.get('page_tag','NEW RELEASES')} · {N}/{N}")
y=220
for line,col in [('THE FULL',C),('PLAYLIST',Y)]:
    f=fit(d,line,U,130,MW); d.text((MX,y),line,font=f,fill=col); y+=f.size+14
y+=30
for x in wrap(d,cfg.get('playlist_line','2,300+ tracks on the Blends playlist. New music added every week.'),S(40,500),MW): d.text((MX,y),x,font=S(40,500),fill=L); y+=54
y+=40; pill(d,MX,y,'LINK IN BIO',filled=True,sz=34); y+=130
for x in wrap(d,cfg.get('end_question',"Which one's going in your set?"),U(54),MW): d.text((MX,y),x,font=U(54),fill=C); y+=66
stripes(d,H-150,swipe=False); slides.append((f'{N}-playlist',im))
for name,im in slides:
    c=Image.new('RGB',(1080,1920),K); c.paste(im,(0,200))
    if REEL: c.save(f'{OUT}/reel/{name}.jpg',quality=94); continue
    im.save(f'{OUT}/ig/{name}.jpg',quality=94)
    c.save(f'{OUT}/tiktok/{name}.jpg',quality=94)
print('built',len(slides),'slides in',OUT)
