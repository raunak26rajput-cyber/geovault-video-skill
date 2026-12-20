#!/usr/bin/env python3
"""GeoVault v7 approved style renderer - Saint Martin reference story.
Har boli hui cheez map par animation me dikhti hai. Naye topic ke liye
lines/polygons/camera/animation scenes isi pattern par badlo (README dekho).
Voice: Muse TTS 'Confident Trumpet' preferred; fallback edge-tts energetic
male fast. No bg music. Tiles: ESRI World Imagery (download if missing).
"""
import json,math,os,random,subprocess,sys,urllib.request
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
ROOT=os.path.dirname(os.path.abspath(__file__))
WORK=os.path.join(ROOT,'output','story');os.makedirs(WORK,exist_ok=True)
TILES=os.path.join(WORK,'tiles_sxm');os.makedirs(TILES,exist_ok=True)
LINES=["One tiny island. Two countries. And zero border guards!","This is Saint Martin, in the Caribbean Sea.","The whole island is just eighty-seven square kilometres!","The north is French. The south is Dutch!","A line cuts straight through the island.","France and the Netherlands split it back in sixteen forty-eight.","But watch this. You just walk across. No passport. No check!","Breakfast in France. Lunch in the Netherlands. Same day!","The French side pays with euros, like Paris.","The Dutch side uses dollars, like America.","Two capitals sit just minutes apart.","And planes land so low, they fly right over the beach!","One island, two flags, and nobody stops you.","Would you live in France, or the Netherlands? Follow for more!"]
def sh(*a): subprocess.run(a,check=True)
def dur(p):
 return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
def make_voice():
 # Preferred: pre-made Confident Trumpet voice.wav placed in output/story/
 # Fallback: edge-tts energetic male, fast, silence-trimmed per line.
 parts=[];starts=[];durs=[];t=0.0
 for i,line in enumerate(LINES):
  raw=f'{WORK}/line{i}.mp3';trim=f'{WORK}/line{i}.wav'
  try:
   sh(sys.executable,'-m','edge_tts','--voice','en-US-GuyNeural','--rate=+28%','--text',line,'--write-media',raw)
   sh('ffmpeg','-y','-v','error','-i',raw,'-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,aresample=48000',trim)
  except Exception as e:
   print('WARN voice fallback silent line',i,e)
   sh('ffmpeg','-y','-v','error','-f','anullsrc=r=48000:cl=mono','-t','3',trim)
  d=dur(trim);starts.append(round(t,3));durs.append(round(d,3));t+=d+0.06;parts.append(trim)
 lst=f'{WORK}/concat.txt';open(lst,'w').write('\n'.join(f"file '{p}'" for p in parts))
 # insert 0.06s gaps via adelay concat filter is complex; simple concat (trimmed = fast, no long pauses)
 sh('ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',lst,'-c:a','pcm_s16le',f'{WORK}/voice.wav')
 json.dump({'starts':starts,'durs':durs,'total':round(t,3)},open(f'{WORK}/timings.json','w'))
 return starts,durs,t
def ensure_tiles():
 z=12
 def txy(lon,lat):
  n=2**z;return int((lon+180)/360*n),int((1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n)
 cx,cy=txy(-63.05,18.07)
 for y in range(cy-4,cy+5):
  for x in range(cx-4,cx+5):
   p=f'{TILES}/{z}_{y}_{x}.jpg'
   if not os.path.exists(p):
    url=f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'
    try: urllib.request.urlretrieve(url,p)
    except Exception as e: print('WARN tile',url,e)
ensure_tiles()
ST_DURS=make_voice()
W,H,FPS=720,1280,30
# pick zoom 12 if enough tiles else 11
def tilexy(lon,lat,z):
 n=2**z;return int((lon+180)/360*n),int((1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n)
Z=12 if len([f for f in os.listdir(TILES) if f.startswith('12_')])>=60 else 11
CX,CY=tilexy(-63.05,18.07,Z);R=4
X0,Y0=CX-R,CY-R;S=(2**Z)*256;OX,OY=X0*256,Y0*256
def merc(lon,lat):
 lat=max(-85,min(85,lat))
 return (lon+180)/360*S-OX,(1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*S-OY
base=Image.new('RGB',((2*R+1)*256,(2*R+1)*256),(8,60,110))
for y in range(Y0,Y0+2*R+1):
 for x in range(X0,X0+2*R+1):
  p=f'{TILES}/{Z}_{y}_{x}.jpg'
  if os.path.exists(p):base.paste(Image.open(p).convert('RGB'),((x-X0)*256,(y-Y0)*256))
base=ImageEnhance.Color(base).enhance(1.35);base=ImageEnhance.Brightness(base).enhance(1.1);base=ImageEnhance.Contrast(base).enhance(1.1)
BW,BH=base.size;print('zoom',Z,'base',BW,BH)
# island outline approx + border
ISLE=[(-63.135,18.055),(-63.125,18.085),(-63.100,18.100),(-63.060,18.108),(-63.025,18.095),(-63.012,18.070),(-63.015,18.040),(-63.030,18.020),(-63.050,18.012),(-63.085,18.018),(-63.110,18.035),(-63.125,18.042)]
BORDER=[(-63.135,18.055),(-63.105,18.058),(-63.070,18.062),(-63.038,18.066),(-63.010,18.064)]
NORTH=[(-63.135,18.055),(-63.125,18.085),(-63.100,18.100),(-63.060,18.108),(-63.025,18.095),(-63.012,18.070),(-63.010,18.064),(-63.038,18.066),(-63.070,18.062),(-63.105,18.058)]
SOUTH=[(-63.135,18.055),(-63.105,18.058),(-63.070,18.062),(-63.038,18.066),(-63.010,18.064),(-63.015,18.040),(-63.030,18.020),(-63.050,18.012),(-63.085,18.018),(-63.110,18.035),(-63.125,18.042)]
tim=json.load(open(f'{WORK}/timings.json'));ST=tim['starts'];DUR=tim['total']+0.8
lines=LINES
subs=[(ST[i],ST[i]+tim['durs'][i]+0.06,lines[i]) for i in range(len(lines))]
U=2**(Z-11)  # scale factor vs z11 crop heights
KEYS=[(0,-63.05,18.07,1500*U),(ST[1],-63.05,18.07,1500*U),(ST[2],-63.05,18.07,700*U),(ST[3],-63.05,18.07,560*U),
(ST[4],-63.05,18.07,520*U),(ST[5],-63.05,18.07,520*U),(ST[6],-63.05,18.07,560*U),(ST[7],-63.06,18.06,500*U),
(ST[8],-63.07,18.06,520*U),(ST[9],-63.05,18.05,520*U),(ST[10],-63.06,18.045,500*U),(ST[11],-63.06,18.045,560*U),
(ST[12],-63.10,18.04,430*U),(ST[13],-63.05,18.07,620*U),(DUR,-63.05,18.07,900*U)]
def ease(x):x=max(0,min(1,x));return x*x*x*(x*(x*6-15)+10)
def cam(t):
 for i in range(len(KEYS)-1):
  a,b=KEYS[i],KEYS[i+1]
  if a[0]<=t<=b[0]:
   x=ease((t-a[0])/(b[0]-a[0]))
   return a[1]+(b[1]-a[1])*x,a[2]+(b[2]-a[2])*x,math.exp(math.log(a[3])+(math.log(b[3])-math.log(a[3]))*x)
 return KEYS[-1][1:]
FB=os.path.join(ROOT,'assets','DejaVuSans-Bold.ttf')
def font(s):return ImageFont.truetype(FB,int(s))
def label(d,x,y,text,size,color=(255,255,255),alpha=255):
 if alpha<=0:return
 f=font(size);bb=d.textbbox((0,0),text,font=f,stroke_width=5);tw=bb[2]-bb[0]
 x=max(tw/2+14,min(W-tw/2-14,x))
 d.text((x-tw/2,y),text,font=f,fill=color+(int(alpha),),stroke_width=5,stroke_fill=(0,0,0,int(alpha)))
def wrap(text,f,maxw,d):
 words=text.split();ls=[];cur=''
 for w in words:
  if d.textbbox((0,0),cur+' '+w,font=f)[2]>maxw and cur:ls.append(cur);cur=w
  else:cur=(cur+' '+w).strip()
 if cur:ls.append(cur)
 return ls
def flag(d,x,y,kind,s=1.0,alpha=255,wave=0):
 w,h=92*s,60*s
 for i in range(int(w)):
  dy=math.sin(i/w*6.28+wave)*4*s
  if kind=='fr':c=[(0,85,164),(255,255,255),(239,65,53)][min(2,int(i/w*3))]
  else:c=[(174,28,40),(255,255,255),(33,70,139)][min(2,int(i/h*3))] if False else None
  if kind=='fr':d.line([x+i,y+dy,x+i,y+h+dy],fill=c+(int(alpha),),width=2)
 if kind=='nl':
  for j in range(int(h)):
   c=[(174,28,40),(255,255,255),(33,70,139)][min(2,int(j/h*3))]
   for i in range(0,int(w),3):
    dy=math.sin(i/w*6.28+wave)*4*s
    d.line([x+i,y+j+dy,x+i+3,y+j+dy],fill=c+(int(alpha),),width=2)
 d.line([x,y-14*s,x,y+h+16*s],fill=(60,40,20,int(alpha)),width=max(2,int(5*s)))
def coin(d,x,y,sym,color,alpha,r=34):
 d.ellipse([x-r,y-r,x+r,y+r],fill=color+(int(alpha),),outline=(255,255,255,int(alpha)),width=4)
 f=font(r*1.15);bb=d.textbbox((0,0),sym,font=f)
 d.text((x-(bb[2]-bb[0])/2,y-(bb[3]-bb[1])/2-4),sym,font=f,fill=(90,60,0,int(alpha)))
def pin(d,x,y,color,alpha,s=1.0):
 d.ellipse([x-16*s,y-44*s,x+16*s,y-12*s],fill=color+(int(alpha),),outline=(255,255,255,int(alpha)),width=3)
 d.polygon([(x-11*s,y-18*s),(x+11*s,y-18*s),(x,y)],fill=color+(int(alpha),))
 d.ellipse([x-6*s,y-34*s,x+6*s,y-22*s],fill=(255,255,255,int(alpha)))
rng=random.Random(7)
WAVES=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(0,6.28)) for _ in range(46)]
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','veryfast',f'{WORK}/silent.mp4'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fr in range(int(FPS*DUR)):
 t=fr/FPS;lon,lat,ch=cam(t);cw=ch*W/H;cx,cy=merc(lon,lat)
 bx=max(0,min(BW-cw,cx-cw/2));by=max(0,min(BH-ch,cy-ch/2))
 img=base.crop((int(bx),int(by),int(bx+cw),int(by+ch))).resize((W,H),Image.LANCZOS).convert('RGBA')
 def proj(x,y):return ((x-bx)/cw*W,(y-by)/ch*H)
 def P(lo,la):return proj(*merc(lo,la))
 d=ImageDraw.Draw(img,'RGBA')
 # sea sparkle
 for sx,sy,ph in WAVES:
  a=int(50+45*math.sin(t*2+ph))
  d.arc([sx-16,sy-6,sx+16,sy+10],0,180,fill=(190,240,255,a),width=2)
 isle=[P(lo,la) for lo,la in ISLE]
 def poly(pts_ll,color,alpha):
  if alpha<=0:return
  pp=[P(lo,la) for lo,la in pts_ll]
  ov=Image.new('RGBA',(W,H),(0,0,0,0));od=ImageDraw.Draw(ov)
  od.polygon(pp,fill=color+(int(alpha),),outline=(255,255,255,int(min(255,alpha+90))),width=4)
  img.alpha_composite(ov)
 # L1: island glow outline pulse
 if t<ST[2]:
  a=140+90*math.sin(t*3)
  d.line(isle+isle[:1],fill=(255,235,80,int(a)),width=7)
 # L3: area fill sweep
 if ST[2]<=t<ST[3]:
  poly(ISLE,(60,220,140),95*ease((t-ST[2])/0.7))
 # L4 onward: north blue / south orange fills
 if t>=ST[3]:
  a=ease((t-ST[3])/0.8)
  poly(NORTH,(0,110,230),100*a);poly(SOUTH,(255,130,20),100*a)
 # L5: border draws across
 if t>=ST[4]:
  p=ease((t-ST[4])/1.4) if t<ST[6] else 1
  pp=[P(lo,la) for lo,la in BORDER]
  # partial polyline by length fraction
  segs=[math.hypot(pp[i+1][0]-pp[i][0],pp[i+1][1]-pp[i][1]) for i in range(len(pp)-1)]
  tot=sum(segs);want=tot*p;drawn=[pp[0]]
  for i,s in enumerate(segs):
   if want>=s:drawn.append(pp[i+1]);want-=s
   else:
    u=want/s if s else 0;drawn.append((pp[i][0]+(pp[i+1][0]-pp[i][0])*u,pp[i][1]+(pp[i+1][1]-pp[i][1])*u));break
  if len(drawn)>1:
   d.line(drawn,fill=(255,60,60,110),width=13)
   d.line(drawn,fill=(255,240,90,255),width=6)
   ex,ey=drawn[-1];d.ellipse([ex-11,ey-11,ex+11,ey+11],fill=(255,255,255,255),outline=(255,60,60,255),width=4)
 # flags: L1 both, L4+, L13 wave
 if t<ST[1] or t>=ST[3]:
  x,y=P(-63.085,18.105);flag(d,x-46,y-70,'fr',0.9,255,t*4)
  x,y=P(-63.045,18.028);flag(d,x-46,y-6,'nl',0.9,255,t*4+2)
 # L1/L7/L13: no guards / passport X / open gate
 def no_icon(x,y,alpha,s=1.0):
  r=42*s;d.ellipse([x-r,y-r,x+r,y+r],outline=(255,60,60,int(alpha)),width=int(9*s))
  d.line([x-r*0.7,y+r*0.7,x+r*0.7,y-r*0.7],fill=(255,60,60,int(alpha)),width=int(9*s))
 if t<ST[1]:
  # guard silhouette with X at border centre
  x,y=P(-63.07,18.062);a=255*ease((t-2.2)/0.6)
  if a>0:
   d.ellipse([x-17,y-58,x+17,y-24],fill=(30,30,40,int(a)))
   d.rounded_rectangle([x-24,y-22,x+24,y+44],radius=12,fill=(30,30,40,int(a)))
   no_icon(x,y-6,a,1.15)
 if ST[6]<=t<ST[7]:
  # walker dot crosses border north->south + passport X
  p=ease((t-ST[6])/(ST[7]-ST[6]))
  lo=-63.07;la=18.095+(18.030-18.095)*p;x,y=P(lo,la)
  for k in range(9):
   u=max(0,p-k*0.035);tx,ty=P(lo,18.095+(18.030-18.095)*u)
   d.ellipse([tx-6,ty-6,tx+6,ty+6],fill=(255,255,255,int(200-k*20)))
  d.ellipse([x-15,y-15,x+15,y+15],fill=(255,235,80,255),outline=(0,0,0,255),width=3)
  # passport book + X
  px,py=W-130,300;d.rounded_rectangle([px-42,py-56,px+42,py+56],radius=10,fill=(20,60,140,255),outline=(255,255,255,255),width=3)
  label(d,px,py-16,'PASS',24,(255,255,255));no_icon(px,py,255,1.25)
 if ST[7]<=t<ST[8]:
  # breakfast sun north -> lunch south, dot travels, clock hands spin
  p=ease((t-ST[7])/(ST[8]-ST[7]))
  x1,y1=P(-63.085,18.095);x2,y2=P(-63.05,18.03)
  sx,sy=x1+(x2-x1)*p,y1+(y2-y1)*p
  for k in range(8):
   ang=k*math.pi/4+t*1.2
   d.line([sx+40*math.cos(ang),sy+40*math.sin(ang),sx+56*math.cos(ang),sy+56*math.sin(ang)],fill=(255,210,60,255),width=5)
  d.ellipse([sx-34,sy-34,sx+34,sy+34],fill=(255,215,70,255),outline=(255,255,255,255),width=3)
  label(d,x1,y1-92,'BREAKFAST',30,(255,235,160),255*ease((t-ST[7])/0.5))
  label(d,x2,y2+44,'LUNCH',34,(255,200,120),255*ease((t-ST[7]-1.4)/0.5))
 if ST[8]<=t<ST[9]:
  # euro coins pop north + arc toward Paris label
  for i,(lo,la) in enumerate([(-63.11,18.10),(-63.07,18.115),(-63.04,18.10)]):
   a=ease((t-ST[8]-i*0.35)/0.5);x,y=P(lo,la)
   if a>0:coin(d,x,y-30*(1-a),'€',(255,205,60),255*a,36)
  label(d,W/2,300,'EUROS = LIKE PARIS',36,(160,210,255),255*ease((t-ST[8]-0.8)/0.5))
 if ST[9]<=t<ST[10]:
  for i,(lo,la) in enumerate([(-63.11,18.03),(-63.07,18.022),(-63.03,18.035)]):
   a=ease((t-ST[9]-i*0.35)/0.5);x,y=P(lo,la)
   if a>0:coin(d,x,y-30*(1-a),'$',(120,230,150),255*a,36)
  label(d,W/2,300,'DOLLARS = LIKE AMERICA',34,(150,255,180),255*ease((t-ST[9]-0.8)/0.5))
 if ST[10]<=t<ST[11]:
  # two capitals pins + dashed road + timer
  x1,y1=P(-63.082,18.067);x2,y2=P(-63.045,18.023)
  p=ease((t-ST[10])/1.2)
  steps=22
  for k in range(int(steps*p)):
   if k%2==0:
    u1,u2=k/steps,(k+1)/steps
    d.line([x1+(x2-x1)*u1,y1+(y2-y1)*u1,x1+(x2-x1)*u2,y1+(y2-y1)*u2],fill=(255,255,255,255),width=6)
  pin(d,x1,y1,(0,110,230),255);pin(d,x2,y2,(255,130,20),255)
  label(d,x1,y1-96,'MARIGOT',30,(160,210,255))
  label(d,x2,y2+16,'PHILIPSBURG',30,(255,200,120))
  mins=int(25*ease((t-ST[10])/1.6))
  label(d,W/2,300,f'ONLY {mins} MINUTES APART',34,(255,235,160))
 if ST[11]<=t<ST[12]:
  # plane flies low over beach to runway
  p=ease((t-ST[11])/(ST[12]-ST[11]))
  x1,y1=P(-63.155,18.055);x2,y2=P(-63.100,18.040)
  x,y=x1+(x2-x1)*p,y1+(y2-y1)*p-90*(1-p)
  # beach dots
  bx,by=P(-63.117,18.039)
  for i in range(7):
   d.ellipse([bx-60+i*20,by+26,bx-48+i*20,by+38],fill=(255,220,170,255))
  label(d,bx,by+48,'BEACH',28,(255,235,190))
  # plane body
  d.polygon([(x-58,y),(x+58,y-10),(x+74,y+2),(x+58,y+12),(x-40,y+14)],fill=(245,248,255,255),outline=(40,60,90,255))
  d.polygon([(x-6,y-4),(x+18,y-44),(x+34,y-44),(x+24,y-2)],fill=(0,110,230,255))
  d.polygon([(x-58,y),(x-78,y-34),(x-58,y-36),(x-42,y-2)],fill=(255,130,20,255))
  for i in range(6):d.ellipse([x-30+i*16,y-4,x-22+i*16,y+4],fill=(40,80,140,255))
  # runway
  rx,ry=P(-63.098,18.040);d.line([rx-90,ry+18,rx+110,ry+8],fill=(50,50,60,255),width=16)
  d.line([rx-90,ry+18,rx+110,ry+8],fill=(255,255,255,255),width=3)
 # headline labels
 def lab(s,text,size,color=(255,255,255),y=96):
  p=ease((t-s)/0.7);label(d,W/2,y+22*(1-p),text,size,color,255*p)
 if t<ST[1]:lab(0,'ONE ISLAND, TWO COUNTRIES!',40,(255,235,60))
 elif t<ST[2]:
  lab(ST[1],'SAINT MARTIN',58);x,y=P(-63.05,18.07);pin(d,x,y,(255,60,60),255*ease((t-ST[1])/0.5),1.3)
 elif t<ST[3]:
  n=int(87*ease((t-ST[2])/1.6));lab(ST[2],'JUST',44);label(d,W/2,150,f'{n} KM²',84,(120,255,170))
 elif t<ST[4]:
  lab(ST[3],'NORTH = FRENCH',46,(160,210,255),y=110)
  lab(ST[3]+0.7,'SOUTH = DUTCH',46,(255,200,120),y=800)
 elif t<ST[5]:lab(ST[4],'ONE LINE THROUGH IT',46,(255,150,150))
 elif t<ST[6]:
  yr=int(1600+48*ease((t-ST[5])/1.8));lab(ST[5],'SPLIT IN',46);label(d,W/2,150,str(yr),92,(255,235,60))
 elif t<ST[7]:lab(ST[6],'JUST WALK ACROSS!',50,(120,255,170))
 elif t<ST[8]:lab(ST[7],'FRANCE → NETHERLANDS',40,(255,235,160))
 elif t<ST[9]:lab(ST[8],'FRENCH SIDE',52,(160,210,255))
 elif t<ST[10]:lab(ST[9],'DUTCH SIDE',52,(255,200,120))
 elif t<ST[11]:lab(ST[10],'TWO CAPITALS',54)
 elif t<ST[12]:lab(ST[11],'PLANES OVER THE BEACH!',40,(190,240,255))
 elif t<ST[13]:lab(ST[12],'NOBODY STOPS YOU!',52,(120,255,170))
 else:
  lab(ST[13],'FRANCE OR NETHERLANDS?',40,(255,235,60))
  lab(ST[13]+1.8,'FOLLOW FOR MORE',48,(255,255,255),y=820)
 # subtitles
 cur=[s for s in subs if s[0]<=t<s[1]]
 if cur:
  f=font(34);ls=wrap(cur[0][2],f,620,d);y0=1032-(len(ls)-1)*24
  d.rounded_rectangle([26,y0-14,W-26,y0+len(ls)*46+8],radius=18,fill=(0,0,0,150))
  y=y0
  for ln in ls:
   bb=d.textbbox((0,0),ln,font=f,stroke_width=4)
   d.text(((W-(bb[2]-bb[0]))/2,y),ln,font=f,fill=(255,255,255,255),stroke_width=4,stroke_fill=(0,0,0,230));y+=46
 d.rectangle([0,H-8,W*t/DUR,H],fill=(255,190,50,255))
 proc.stdin.write(img.convert('RGB').tobytes())
proc.stdin.close();proc.wait();print('silent7',DUR)

# mux voice, upscale 1080x1920, small copy, thumbnail, metadata. NO bg music.
sh('ffmpeg','-y','-v','error','-i',f'{WORK}/silent.mp4','-i',f'{WORK}/voice.wav','-map','0:v','-map','1:a','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-crf','19','-preset','veryfast','-c:a','aac','-b:a','160k','-shortest',f'{WORK}/video.mp4')
sh('ffmpeg','-y','-v','error','-i',f'{WORK}/video.mp4','-vf','scale=720:1280','-c:v','libx264','-crf','26','-maxrate','1100k','-bufsize','2200k','-c:a','aac','-b:a','96k',f'{WORK}/video-small.mp4')
sh('ffmpeg','-y','-v','error','-ss','2','-i',f'{WORK}/video.mp4','-frames:v','1',f'{WORK}/thumb.jpg')
json.dump({'title':'One Island, Two Countries, Zero Border Guards 😱 #shorts','description':'One tiny island is split between France and the Netherlands — and nobody stops you crossing!\nWould you live in France or the Netherlands?\n#geography #saintmartin #france #netherlands #maps #shorts','tags':['saint martin','france netherlands island','one island two countries','caribbean geography','border island','geography shorts']},open(f'{WORK}/metadata.json','w'),indent=2)
print('DONE',WORK+'/video.mp4',WORK+'/video-small.mp4')
