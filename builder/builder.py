import json, math, os, subprocess, sys, urllib.request, urllib.parse, glob, re, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

ROOT=os.path.dirname(os.path.abspath(__file__))
# Output folder: GEOVAULT_OUT env, else ./output next to builder (portable, no hardcoded home paths)
QUEUE=os.environ.get('GEOVAULT_OUT') or os.path.join(ROOT,'output')
os.makedirs(QUEUE,exist_ok=True)
W,H,FPS=1080,1920,24  # 1080x1920 sharp HD (user 2026-12-13 quality badhao)
INTRO,SEG,OUTRO=5.4,10.6,3.6
SEGS=[SEG]*5
DUR=INTRO+5*SEG+OUTRO
MAP_T=1.2
CUTS=2  # 2026-12-16: 45-60s duration rule ke saath har image 3-4 sec slow move rakhne ke liye 4->2 cuts/place (pehle 4 cuts ~1.7s/image padte)
_FONT_CANDIDATES=[os.path.join(ROOT,'assets','DejaVuSans-Bold.ttf'),
 '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
 '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf',
 'C:/Windows/Fonts/arialbd.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf']
FB=next((f for f in _FONT_CANDIDATES if os.path.exists(f)),None)
def font(s):
    if FB:
        try: return ImageFont.truetype(FB,s)
        except Exception: pass
    return ImageFont.load_default()
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def clamp(x): return max(0.0,min(1.0,x))
UA={'User-Agent':'GeoVaultMaps/1.0 (educational shorts; contact via youtube)'}

def fetch_json(url):
    req=urllib.request.Request(url,headers=UA)
    return json.load(urllib.request.urlopen(req,timeout=30))

def commons_images(query,n=4,minw=1500,minh=900):
    q=urllib.parse.quote(query+' filetype:bitmap')
    url=f'https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrsearch={q}&gsrnamespace=6&gsrlimit=30&prop=imageinfo&iiprop=url|size|mime|extmetadata&iiurlwidth=1920'
    try: data=fetch_json(url)
    except Exception as e: print('img search fail',query,e); return []
    pages=list(data.get('query',{}).get('pages',{}).values())
    kw=[w for w in re.findall(r'[a-z]+',query.lower()) if len(w)>3]
    pages.sort(key=lambda p:(-sum(1 for w in kw if w in p.get('title','').lower()),p.get('index',99)))
    out=[]
    # 2026-12-16: copernicus/sentinel/aster/landsat jode — false-colour satellite image Lencois me aa gayi thi
    bad=('map','diagram','logo','icon','flag','coat','plan','chart','satellite','locator','drawing','engraving','stamp','coin','portrait','poster','timelapse','space station','astronaut','from space','iss0','earth observation','aerial view of earth','copernicus','sentinel','aster','landsat')
    for p in pages:
        title=p.get('title','').lower()
        if any(b in title for b in bad): continue
        ii=(p.get('imageinfo') or [{}])[0]
        if ii.get('mime') not in ('image/jpeg','image/png'): continue
        w,h=ii.get('width',0),ii.get('height',0)
        if w<minw or h<minh: continue
        if w/h>2.6 or h/w>1.8: continue
        out.append((p['title'],ii.get('thumburl') or ii['url']))
        if len(out)>=n: break
    return out

def commons_clip(query):
    q=urllib.parse.quote(query+' filetype:video')
    url=f'https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search&gsrsearch={q}&gsrnamespace=6&gsrlimit=12&prop=imageinfo&iiprop=url|size|mime'
    try: data=fetch_json(url)
    except Exception: return None
    pages=list(data.get('query',{}).get('pages',{}).values())
    kw=[w for w in re.findall(r'[a-z]+',query.lower()) if len(w)>3]
    pages.sort(key=lambda p:(-sum(1 for w in kw if w in p.get('title','').lower()),p.get('index',99)))
    badc=('satellite','timelapse','space station','astronaut','from space','map','diagram','animation','simulation','earth observation')
    for p in pages:
        if any(b in p.get('title','').lower() for b in badc): continue
        if kw and not any(w in p.get('title','').lower() for w in kw): continue
        ii=(p.get('imageinfo') or [{}])[0]
        size=ii.get('size',10**9)
        if ii.get('mime') in ('video/webm','video/ogg') and 200_000<size<25_000_000:
            return (p['title'],ii['url'])
    return None

def download(url,path):
    req=urllib.request.Request(url,headers=UA)
    with urllib.request.urlopen(req,timeout=60) as r, open(path,'wb') as f:
        f.write(r.read())

def exact_images(titles):
    # fetch 1920px thumbs for exact previously-QC'd Commons titles
    out={}
    for i in range(0,len(titles),20):
        batch=titles[i:i+20]
        q=urllib.parse.quote('|'.join(batch))
        url=f'https://commons.wikimedia.org/w/api.php?action=query&format=json&titles={q}&prop=imageinfo&iiprop=url|size|mime&iiurlwidth=1920'
        try: data=fetch_json(url)
        except Exception as e: print('exact fetch fail',e); continue
        for pg in data.get('query',{}).get('pages',{}).values():
            ii=(pg.get('imageinfo') or [{}])[0]
            if ii.get('thumburl') or ii.get('url'):
                out[pg['title']]=(ii.get('thumburl') or ii['url'],ii.get('width',0),ii.get('height',0))
    return out

def prepare(cfg,work):
    os.makedirs(work+'/images',exist_ok=True); os.makedirs(work+'/voice',exist_ok=True)
    credits=[]
    # exact-title mode: reuse previously QC'd visuals at high res
    exact=None
    try:
        allc=json.load(open(ROOT+'/credits.json'))
        exact=allc.get(str(cfg['id']))
    except Exception: exact=None
    groups=None
    if exact:
        groups=[]; idx=0
        for pi in range(5):
            g=[]
            while idx<len(exact) and len(g)<4 and not exact[idx].endswith('(video)'):
                g.append(exact[idx]); idx+=1
            if idx<len(exact) and exact[idx].endswith('(video)'): idx+=1
            groups.append(g)
        # if grouping looks broken (empty group), fall back to search
        if any(len(g)==0 for g in groups): groups=None
    urlmap=exact_images([t for g in groups for t in g]) if groups else {}
    for i,p in enumerate(cfg['places']):
        if groups:
            imgs=[(t,urlmap[t][0]) for t in groups[i] if t in urlmap]
            print(cfg['id'],p['title'],'exact images',len(imgs),flush=True)
        else:
            imgs=commons_images(p['search'],4)
            if len(imgs)<4: imgs=commons_images(p['search'],4,1100,650)
            if len(imgs)<4: imgs=commons_images(p['search'],4,850,500)
            print(cfg['id'],p['title'],'images',len(imgs),flush=True)
        files=[]
        for j,(title,url) in enumerate(imgs):
            fp=f"{work}/images/p{i}_{j}.jpg"
            try: download(url,fp)
            except Exception as e: print('dl fail',e); continue
            try:
                im=Image.open(fp).convert('RGB'); im.thumbnail((1920,1920)); im.save(fp,quality=90)
                files.append(fp); credits.append(title)
            except Exception: pass
        if len(files)<2:
            for title,url in commons_images(p['sub'],4):
                fp=f"{work}/images/p{i}_f{len(files)}.jpg"
                try:
                    download(url,fp); im=Image.open(fp).convert('RGB'); im.thumbnail((1920,1920)); im.save(fp,quality=90)
                    files.append(fp); credits.append(title)
                except Exception: pass
                if len(files)>=3: break
        if not files:
            # OFFLINE FALLBACK: no internet / no Commons results -> bright gradient
            # placeholder so the render NEVER crashes. Replace with real photos later.
            print('WARNING: no photos for',p['title'],'- using placeholder (offline?)',flush=True)
            for j in range(2):
                fp=f"{work}/images/p{i}_ph{j}.jpg"
                grad=np.zeros((1350,1080,3),np.uint8)
                cols=[(20,120,200),(240,140,40),(30,180,140),(200,60,120),(90,80,220)]
                c1=np.array(cols[i%5]); c2=np.array(cols[(i+2)%5])
                for y in range(1350): grad[y,:]=(c1+(c2-c1)*y/1350).astype(np.uint8)
                im=Image.fromarray(grad); dd=ImageDraw.Draw(im)
                wrap_center(dd,540,560,p['title'],font(90),(255,255,255),4,3)
                im.save(fp,quality=90); files.append(fp)
            credits.append(p['title']+' (placeholder - replace with real photo)')
        while len(files)<4 and files: files.append(files[len(files)%len(files)])
        p['files']=files[:4]
        p['clip_frames']=[]
        cached=glob.glob(f"{work}/images/p{i}_clip.*")
        clip=None
        if cached:
            cp=cached[0]; title='cached clip'
        else:
            clip=commons_clip(p['search'])
            if clip:
                title,url=clip; ext='.webm' if url.endswith('.webm') else '.ogv'
                cp=f"{work}/images/p{i}_clip{ext}"
                try: download(url,cp)
                except Exception: cp=None
            else: cp=None
        if cp and os.path.getsize(cp)>10000:
            try:
                os.makedirs(f"{work}/images/p{i}_frames",exist_ok=True)
                subprocess.run(['ffmpeg','-y','-v','error','-ss','1','-i',cp,'-t','7','-vf','fps=12,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920',f"{work}/images/p{i}_frames/%03d.jpg"],timeout=90)
                p['clip_frames']=sorted(glob.glob(f"{work}/images/p{i}_frames/*.jpg"))
                if p['clip_frames'] and clip: credits.append(title+' (video)')
                print(cfg['id'],p['title'],'clip frames',len(p['clip_frames']),flush=True)
            except Exception as e: print('clip fail',p['title'],e)
    cfg['credits']=credits
    hook=cfg['hook']  # 2026-12-15 views-fix: generic 'watch till end' hatao, hook specific paradox se shuru ho
    # 2026-12-16: lambi filler 'extra'+'trans' lines HATA di — unse video 83-85s banta tha,
    # user ka pakka rule (2026-12-15) duration 45-60s hai. Ab sirf hook + har place ki
    # apni voice line (~21-24 shabd) + outro. Backup: builder.py.bak-pre-45-60s-2026-12-16
    lines=[hook]+[p['voice'] for p in cfg['places']]+[cfg['outro']]
    durs=[]
    for i,line in enumerate(lines):
        fp=f"{work}/voice/l{i}.mp3"
        # edge-tts: PATH wala, ya python -m edge_tts. Offline sandbox me fail ho to
        # silent fallback (estimated duration) taaki mp4 phir bhi render ho jaye;
        # asal upload se pehle internet wale machine par dobara chalao.
        tts_cmd=None
        if shutil.which('edge-tts'): tts_cmd=['edge-tts']
        else:
            try:
                subprocess.run([sys.executable,'-m','edge_tts','--help'],capture_output=True,timeout=20)
                tts_cmd=[sys.executable,'-m','edge_tts']
            except Exception: tts_cmd=None
        ok=False
        if tts_cmd:
            for attempt in range(2):
                try:
                    subprocess.run(tts_cmd+['--voice','en-US-ChristopherNeural','--rate=+18%','--text',line,'--write-media',fp],check=True,timeout=120)
                    ok=os.path.exists(fp) and os.path.getsize(fp)>1000; break
                except Exception as e:
                    print('edge-tts fail (attempt',attempt+1,')',e,flush=True)
        if not ok:
            est=max(2.0,len(line.split())/2.6)  # ~156 wpm at +18%
            print('WARNING: TTS offline - silent voice fallback',round(est,1),'s. Re-run with internet for real Christopher voice!',flush=True)
            subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-t',str(est),'-c:a','libmp3lame',fp],check=True)
        d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',fp]))
        durs.append(d)
    cfg['_durs']=durs
    print(cfg['id'],'voice durs',[round(d,1) for d in durs],flush=True)
    return lines

# ---------- audio ----------
def make_audio(work):
    SR=44100; N=int(SR*DUR); music=np.zeros(N); sfx=np.zeros(N)
    rng=np.random.default_rng(11)
    def add(buf,t0,sig,gain=1.0):
        i=int(t0*SR); j=min(N,i+len(sig))
        if j>i: buf[i:j]+=sig[:j-i]*gain
    def tone(freq,dur,kind='sine',slide=1.0):
        tt=np.arange(int(dur*SR))/SR; f=freq*(1+(slide-1)*tt/dur); ph=2*np.pi*np.cumsum(f)/SR
        s=np.sin(ph)
        if kind=='tri': s=np.arcsin(np.sin(ph))*2/np.pi
        return s*np.exp(-tt*3.5)*(1-np.exp(-tt*80))
    def noise(dur,lp=0.2):
        x=rng.standard_normal(int(dur*SR)); y=np.zeros_like(x)
        for i in range(1,len(x)): y[i]=y[i-1]+lp*(x[i]-y[i-1])
        return y/(np.max(np.abs(y))+1e-9)
    import wave
    # MUSIC A — DARK HORROR PIANO (user-chosen 2026-12-13): sparse detuned minor
    # piano + accelerating heartbeat + boom (sfx) + whisper/wind. Default for all
    # future queue/refill builds. Approved balance applied at mix: voice 2.8, music 0.14.
    tt=np.arange(N)/SR
    roots=[36.71,32.70,29.14,27.50]  # D1 C1 Bb0 A0 progression
    for bar in range(int(DUR//8)+1):
        t0=bar*8.0; r=roots[bar%4]; dur=min(8.4,DUR-t0)
        if dur<=0: break
        seg=np.arange(int(dur*SR))/SR
        env=np.minimum(1,seg/1.6)*np.minimum(1,(dur-seg)/1.6+0.15)
        trem=0.78+0.22*np.sin(2*np.pi*0.07*seg+bar)
        drone=(np.sin(2*np.pi*r*2*seg)*0.55+np.sin(2*np.pi*r*3*seg)*0.30
               +np.sin(2*np.pi*r*2*1.189*seg)*0.22          # minor third
               +np.sin(2*np.pi*r*2*1.498*seg)*0.16          # fifth
               +np.sin(2*np.pi*r*4*1.059*seg)*0.05)         # faint minor-2nd shimmer
        add(music,t0,drone*env*trem,0.16)                   # quiet bed under piano
    # wind/whisper noise BAND (user 2026-12-13: khar-khar khatam, sirf voice + Music A song)
    # heartbeat: double thump WITH mid harmonics, accelerating 1.15s -> 0.82s
    t=0.6
    while t<DUR-0.5:
        add(music,t,tone(46,0.32)+tone(92,0.32)*0.7+tone(184,0.32)*0.45+tone(276,0.32)*0.25,0.55)
        add(music,t+0.30,tone(42,0.26)+tone(84,0.26)*0.7+tone(168,0.26)*0.45,0.38)
        t+=1.15-0.33*min(1.0,t/max(DUR,1.0))
    # sparse detuned horror piano: D-minor, minor-2nd clashes, long decay
    def piano(freq,dur=3.2):
        seg=np.arange(int(dur*SR))/SR; out=np.zeros_like(seg)
        for det,g in ((1.0,1.0),(1.0023,0.55)):              # detuned second string
            f=freq*det
            out+=g*(np.sin(2*np.pi*f*seg)+0.55*np.sin(2*np.pi*f*2*seg)*np.exp(-seg*1.6)
                    +0.28*np.sin(2*np.pi*f*3*seg)*np.exp(-seg*2.6)
                    +0.14*np.sin(2*np.pi*f*4.01*seg)*np.exp(-seg*3.8))
        out*=np.exp(-seg*1.15)*(1-np.exp(-seg*140))          # hammer attack, slow decay
        return out
    melody=[293.66,311.13,220.00,349.23,293.66,277.18,220.00,466.16,
            440.00,415.30,349.23,311.13,293.66,220.00,174.61,146.83]  # D Eb A F D Db A Bb...
    gaps=[2.1,2.7,1.9,2.9,2.3,2.6,2.0,2.8,2.2,2.5,1.8,2.7,2.4,2.9,2.1,2.6]
    pt=0.9; i=0
    while pt<DUR-1.2:
        f=melody[i%len(melody)]
        add(music,pt,piano(f),0.62)
        if i%4==3:                                           # occasional low octave toll
            add(music,pt+0.02,piano(f/2,3.8),0.40)
        pt+=gaps[i%len(gaps)]; i+=1
    # SFX — DANGER style par DHEERE/SOFT (user 2026-12-13): gehri boom, darawni
    # whoosh, heartbeat thump, eerie riser — slow attacks, koi tez jhatka nahi,
    # halke cute effects bilkul nahi. Mix me sfx volume 0.40, voice ke neeche.
    def soft(sig,attack=0.35):
        seg=np.arange(len(sig))/SR
        return sig*np.minimum(1,seg/attack)
    def boom(dur=2.2,f0=52):
        seg=np.arange(int(dur*SR))/SR; f=f0*np.exp(-seg*0.55)   # pitch dheere girti
        ph=2*np.pi*np.cumsum(f)/SR
        s=(np.sin(ph)+0.5*np.sin(2*ph)*np.exp(-seg*1.2)+0.3*np.sin(3*ph)*np.exp(-seg*1.8)
           +0.18*np.sin(5*ph)*np.exp(-seg*2.6))
        return soft(s*np.exp(-seg*1.35),0.30)
    def whoosh(dur=1.8):
        w=noise(dur,0.10); seg=np.arange(len(w))/SR
        env=np.sin(np.pi*seg/dur)**2                            # slow in, slow out
        return w*env
    def riser(dur=1.2):
        seg=np.arange(int(dur*SR))/SR
        f=180*np.exp(seg*1.15)                                  # eerie upar chadhti tone
        ph=2*np.pi*np.cumsum(f)/SR
        s=np.sin(ph)*0.6+np.sin(ph*1.059)*0.4                   # minor-2nd clash
        return s*(seg/dur)**2*0.8                               # dheere tez, achanak band nahi
    def thump():
        return soft(tone(48,0.5)+tone(96,0.5)*0.6+tone(192,0.5)*0.35,0.12)
    # hook impact: soft deep hit shuru me
    # SFX OFF add(sfx,0.05,boom(2.4,46),0.60)
    # SFX OFF add(sfx,0.10,whoosh(2.0),0.16)
    _acc=INTRO
    for k in range(5):
        t0=_acc; _acc+=SEGS[k]
        # map zoom riser: place shuru hone se pehle dheere chadhta hai
        # SFX OFF add(sfx,max(0.0,t0-1.15),riser(1.2),0.20)
        # place-change: deep cinematic boom + darawni whoosh (soft)
        # SFX OFF add(sfx,t0,boom(2.2,50),0.50)
        # SFX OFF add(sfx,t0,whoosh(1.9),0.18)
        # pin drop thud map ke baad
        # SFX OFF add(sfx,t0+MAP_T,thump(),0.42)
        # SFX OFF add(sfx,t0+MAP_T+0.34,thump(),0.26)                    # heartbeat doosra thump
        # cuts par bahut halki shutter click (lowpassed, soft)
        for j in range(1,CUTS):
            tt=t0+MAP_T+j*((SEGS[k]-MAP_T)/CUTS)
            if tt<_acc-0.15:
                pass  # SFX OFF add(sfx,tt,soft(noise(0.07,0.35),0.03),0.055)
    def save(name,x):
        x=np.clip(x,-0.98,0.98); stereo=np.stack([x,x],axis=1)
        with wave.open(name,'wb') as wf:
            wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
            wf.writeframes((stereo*32767).astype(np.int16).tobytes())
    save(work+'/music.wav',music); save(work+'/sfx.wav',sfx)

# ---------- render ----------
try: geo=json.load(open(ROOT+'/world.geojson'))
except Exception:
    print('WARNING: world.geojson missing - map polygons skipped'); geo={'features':[]}
POLYS=[]
for f in geo['features']:
    name=f['properties']['name']; g=f['geometry']
    if not g: continue
    parts=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for part in parts:
        ring=part[0]
        if len(ring)>2: POLYS.append((name,ring))
PW,PH=1080,1920
yy,xx=np.mgrid[0:PH,0:PW]
dist=np.sqrt(((xx-PW/2)/(PW/2))**2+((yy-PH/2)/(PH/2))**2)
vig=np.clip((dist-0.75)*130,0,110).astype(np.uint8)
VIG=Image.fromarray(np.dstack([np.zeros((PH,PW,3),np.uint8),vig]),'RGBA')
rng=np.random.default_rng(3)
GRAINS=[Image.fromarray(np.dstack([rng.integers(0,255,(PH,PW,3),dtype=np.uint8),np.full((PH,PW),13,np.uint8)]),'RGBA') for _ in range(8)]
base=np.zeros((H,W,3),np.uint8)
for y in range(H):
    c=int(18+30*y/H); base[y,:]=[6,20+c//2,55+c]
BASE=Image.fromarray(base)
COLORS=[(255,190,40),(255,110,90),(80,200,255),(120,255,170),(255,110,200)]

def wrap_center(d,cx,y,text,f,fill,spacing=6,stroke=0):
    for line in text.split('\n'):
        bb=d.textbbox((0,0),line,font=f,stroke_width=stroke)
        d.text((cx-(bb[2]-bb[0])/2,y),line,font=f,fill=fill,stroke_width=stroke,stroke_fill=(8,8,20))
        y+=bb[3]-bb[1]+spacing
    return y

def animated_photo(img,prog,mode):
    ar=PW/PH; iw,ih=img.size
    base_w=min(iw,int(ih*ar)); base_h=int(base_w/ar)
    e=ease(prog)
    # SLOW smooth Ken Burns (user 2026-12-12: dheere-dheere hilao, no static, no jitter)
    z=1.13-0.07*e if mode%2==0 else 1.06+0.07*e  # SLOW zoom (approved: image slow move)
    cw,ch=int(base_w/z),int(base_h/z)
    # pan = tiny fraction of CROP size; cuts ~1.3s so keep very slow drift
    dirx=1 if mode%3!=2 else -1; diry=1 if mode%2==0 else -1
    cx=int((iw-cw)/2+dirx*(e-0.5)*0.05*cw)  # slow slide
    cy=int((ih-ch)/2+diry*(e-0.5)*0.03*ch)
    cx=max(0,min(iw-cw,cx)); cy=max(0,min(ih-ch,cy))
    crop=img.crop((cx,cy,cx+cw,cy+ch)).resize((PW,PH),Image.BILINEAR)
    return crop.filter(ImageFilter.UnsharpMask(2,55,2))

def render(cfg,work):
    places=cfg['places']
    _acc=INTRO
    for i,p in enumerate(places):
        p['t0']=_acc; p['t1']=_acc+SEGS[i]; _acc=p['t1']; p['color']=COLORS[i]
        p['imgs']=[ImageEnhance.Color(Image.open(f).convert('RGB')).enhance(1.12) for f in p['files']]
        p['clip_imgs']=list(p['clip_frames'])  # paths, lazy load (memory)
    OUTRO_T=INTRO+sum(SEGS)
    KEYS=[(0,-20,28,2.4),(INTRO,-20,28,2.9)]
    for p in places:
        KEYS.append((p['t0']+MAP_T,p['lon'],p['lat'],12))
        KEYS.append((p['t1'],p['lon'],p['lat'],14))
    KEYS+=[(OUTRO_T+1.0,-20,28,2.9),(DUR,-20,28,3.1)]
    def cam(t):
        for i in range(len(KEYS)-1):
            a,b=KEYS[i],KEYS[i+1]
            if a[0]<=t<=b[0]:
                x=ease((t-a[0])/(b[0]-a[0])) if b[0]>a[0] else 0
                return (a[1]+(b[1]-a[1])*x,a[2]+(b[2]-a[2])*x,a[3]+(b[3]-a[3])*x)
        return KEYS[-1][1:]
    def visual(p,idx,prog,mode):
        # APPROVED: 4 images/place, har image 3-4 sec slow move
        img=p['imgs'][idx%len(p['imgs'])]
        return animated_photo(img,prog,mode)
    proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),
     '-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','fast',work+'/silent.mp4'],
     stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
    for fr in range(int(FPS*DUR)):
        t=fr/FPS; active=None
        for p in places:
            if p['t0']<=t<p['t1']: active=p
        clon,clat,scale=cam(t)
        img=BASE.copy(); d=ImageDraw.Draw(img,'RGBA')
        _vis = active and (t-active['t0'])>=MAP_T
        if t<INTRO:
            # 2026-12-16 views-fix: pehla frame map nahi, hook se match karti bright
            # full-screen photo (cfg intro_place, default #5) + chhota bada text
            img.paste(animated_photo(places[cfg.get('intro_place',4)]['imgs'][0],clamp(t/max(INTRO,0.1)),4).convert('RGB'),(0,0))
            d=ImageDraw.Draw(img,'RGBA')
        if not _vis and t>=INTRO:
            off=int(t*14)%46
            for gx in range(-46,W,46):
                for gy in range(-46,H,46):
                    d.ellipse([gx+off,gy+off,gx+off+3,gy+off+3],fill=(70,140,200,90))
            def proj(lon,lat): return (W/2+(lon-clon)*scale*1.5,840-(lat-clat)*scale*1.5)
            for name,ring in POLYS:
                lons=[q[0] for q in ring]
                if max(lons)-min(lons)>180: continue
                shift=0; mid=(max(lons)+min(lons))/2
                while mid+shift<clon-180: shift+=360
                while mid+shift>clon+180: shift-=360
                pts=[proj(lon+shift,lat) for lon,lat in ring]
                if all(q[0]<-80 or q[0]>W+80 or q[1]<-80 or q[1]>H+80 for q in pts): continue
                if active and name==active['country']:
                    pulse=0.75+0.25*math.sin(t*6)
                    col=tuple(int(c*pulse) for c in active['color'])
                    d.polygon(pts,fill=col,outline=(255,255,255))
                else:
                    d.polygon(pts,fill=(45,170,110),outline=(20,90,70))
            for p in places:
                plon=p['lon']
                while plon<clon-180: plon+=360
                while plon>clon+180: plon-=360
                x,y=proj(plon,p['lat'])
                if -60<x<W+60 and -60<y<H+60:
                    big=active is p
                    for k in range(3):
                        r=((t*55+k*26)%78)+(10 if big else 4)
                        a=max(0,200-int(r*2.4))
                        d.ellipse([x-r,y-r,x+r,y+r],outline=p['color']+(a,),width=5 if big else 3)
                    rr=13 if big else 8
                    d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=(255,50,50),outline=(255,255,255),width=3)
        if active:
            lt=t-active['t0']; segdur=((active['t1']-active['t0'])-MAP_T)/CUTS
            if lt>=MAP_T:
                idx=min(CUTS-1,int((lt-MAP_T)/segdur)); local=(lt-MAP_T)-idx*segdur; prog=clamp(local/segdur)
                mode=places.index(active)*5+idx
                cur=visual(active,idx,prog,mode)
                if idx>0 and local<0.18:
                    prev=visual(active,idx-1,1.0,mode-1)
                    a=ease(local/0.18); shift=int((1-a)*300)
                    canvas=prev.copy(); canvas.paste(cur,(shift,0))
                    cur=Image.blend(prev,canvas,a)
                img.paste(cur.convert('RGB'),(0,0))  # vignette ffmpeg filter se (fast)
                d=ImageDraw.Draw(img,'RGBA')
                wrap_center(d,W/2,266,active['caps'][idx%len(active['caps'])],font(38),(255,235,180),2,4)  # text chhota (user)
                d.rectangle([0,H-9,int(W*prog),H],fill=active['color'])
        # NO black top box (user 2026-12-13) — text sirf stroke/shadow ke saath
        if t<INTRO:
            wrap_center(d,W/2,66,cfg['head1'],font(50),(255,220,60),2,4)
            wrap_center(d,W/2,128,cfg['head2'],font(50),(255,90,90),2,4)
        elif t>=OUTRO_T:
            wrap_center(d,W/2,66,'WHICH ONE SHOCKED',font(50),(255,220,60),2,4)
            wrap_center(d,W/2,128,'YOU THE MOST?',font(50),(255,90,90),2,4)
        else:
            idx=places.index(active)+1
            wrap_center(d,W/2,62,f'PLACE {idx} / 5',font(56),(255,220,60),2,4)
            for i in range(5):
                cx=W/2+(i-2)*62
                d.ellipse([cx-13,150,cx+13,176],fill=(255,80,80) if i<idx else (90,100,130))
        if active:
            slide=ease((t-active['t0'])/0.45); cy0=int(H-400+(1-slide)*460)
            # NO black bottom card (user) — full-screen visual, text stroke ke saath
            wrap_center(d,W/2,cy0+26,active['title'],font(50 if len(active['title'])>15 else 56),active['color'],2,4)
            wrap_center(d,W/2,cy0+104,active['sub'],font(38),(180,220,255),2,4)
            wrap_center(d,W/2,cy0+164,active['fact'],font(39),(255,255,255),10,4)
        else:
            msg=cfg['hook_card'] if t<INTRO else 'COMMENT BELOW!'
            bob=math.sin(t*5)*9
            wrap_center(d,W/2,int(1600+bob),msg,font(48),(255,255,255),10,4)
        proc.stdin.write(img.tobytes())
    proc.stdin.close(); proc.wait()

def mix(cfg,work,out):
    _a=INTRO; starts=[0.08]
    for i in range(5): starts.append(_a+0.08); _a+=SEGS[i]
    starts.append(_a+0.08)
    inputs=['-i',work+'/silent.mp4','-i',work+'/music.wav']  # SFX BAND (user 2026-12-13)
    for i in range(7): inputs+=['-i',f'{work}/voice/l{i}.mp3']
    fc=['[1:a]volume=0.10,lowpass=f=6000[mus]']  # sirf Music A song, voice ke neeche
    vlabels=[]
    for i,s in enumerate(starts):
        fc.append(f'[{2+i}:a]aresample=44100,highpass=f=80,afftdn=nf=-25,lowpass=f=12000,adelay={int(s*1000)}|{int(s*1000)},volume=4.2[v{i}]')  # clean voice (denoise, khar-khar nahi) + LOUDER
        vlabels.append(f'[v{i}]')
    # voice bus, split for sidechain ducking of scary music under narration
    fc.append(''.join(vlabels)+f'amix=inputs={len(vlabels)}:duration=longest:dropout_transition=0,asplit=2[vox][voxkey]')
    fc.append('[mus][voxkey]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300:makeup=1[duck]')  # gentle duck only
    fc.append('[duck][vox]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-11:TP=-1.0:LRA=11,alimiter=limit=0.92[a]')  # sirf voice+song, compressor pumping nahi
    subprocess.run(['ffmpeg','-y','-v','error']+inputs+['-filter_complex',';'.join(fc),
      '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-t',str(DUR),out],check=True)

def thumbnail(cfg,out):
    p=cfg['places'][4]
    img=Image.open(p['files'][0]).convert('RGB')
    # cover crop 720x1280
    ar=720/1280; iw,ih=img.size
    if iw/ih>ar: nw=int(ih*ar); img=img.crop(((iw-nw)//2,0,(iw-nw)//2+nw,ih))
    else: nh=int(iw/ar); img=img.crop((0,(ih-nh)//2,iw,(ih-nh)//2+nh))
    img=img.resize((720,1280),Image.LANCZOS)
    img=ImageEnhance.Color(img).enhance(1.25)
    d=ImageDraw.Draw(img,'RGBA')
    d.rectangle([0,0,720,430],fill=(5,8,30,165))
    d.rectangle([0,1080,720,1280],fill=(5,8,30,190))
    wrap_center(d,360,60,cfg['thumb1'],font(86),(255,220,60),4,3)
    wrap_center(d,360,230,cfg['thumb2'],font(86),(255,80,80),4,3)
    wrap_center(d,360,1120,'#5 WILL SHOCK YOU!',font(54),(255,255,255),2,2)
    d.ellipse([560,880,690,1010],outline=(255,50,50),width=14)
    img.save(out,quality=90)

def build(cfg):
    global INTRO,SEGS,OUTRO,DUR
    work=f"{ROOT}/work{cfg['id']:02d}"; os.makedirs(work,exist_ok=True)
    prepare(cfg,work)
    d=cfg['_durs']; INTRO=d[0]+0.25; SEGS=[x+0.25 for x in d[1:6]]; OUTRO=d[6]+0.45; DUR=INTRO+sum(SEGS)+OUTRO
    print(cfg['id'],'timing intro',round(INTRO,1),'segs',[round(x,1) for x in SEGS],'outro',round(OUTRO,1),'dur',round(DUR,1),flush=True)
    make_audio(work); render(cfg,work)
    out=f"{QUEUE}/video{cfg['id']:02d}.mp4"; mix(cfg,work,out)
    thumb=f"{QUEUE}/thumb{cfg['id']:02d}.jpg"; thumbnail(cfg,thumb)
    meta=dict(file=f"video{cfg['id']:02d}.mp4",topic=cfg['topic'],title=cfg['yt_title'],
      description=cfg['description'],tags=cfg['tags'],thumbnail=f"thumb{cfg['id']:02d}.jpg",
      credits='Visuals: Wikimedia Commons (CC/public domain): '+'; '.join(cfg.get('credits',[])))
    json.dump(meta,open(f"{work}/meta.json",'w'),indent=1)
    json.dump(meta,open(f"{QUEUE}/video{cfg['id']:02d}.json",'w'),indent=1)
    small=f"{QUEUE}/video{cfg['id']:02d}-small.mp4"
    subprocess.run(['ffmpeg','-y','-v','error','-i',out,'-vf','scale=720:1280','-crf','28','-maxrate','800k','-bufsize','1600k','-c:a','aac','-b:a','96k',small],check=False)
    print('DONE',out,os.path.getsize(out),'small',os.path.getsize(small) if os.path.exists(small) else '-',flush=True)

if __name__=='__main__':
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        sys.exit('ERROR: ffmpeg/ffprobe not found. Install ffmpeg first (apt install ffmpeg / brew install ffmpeg).')
    tpath=os.path.join(ROOT,'topics.json')
    if not os.path.exists(tpath):
        sys.exit('ERROR: builder/topics.json missing. Copy examples/topics.json there or write your own (see README schema).')
    cfgs=json.load(open(tpath))
    ids=[int(x) for x in sys.argv[1:]] or [cfgs[0]['id']]
    done=0
    for cfg in cfgs:
        if cfg['id'] in ids: build(cfg); done+=1
    if not done: sys.exit(f"ERROR: no topic with id {ids} in topics.json (have {[c['id'] for c in cfgs]})")
