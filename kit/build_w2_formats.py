import sys, os, subprocess, shutil
REPO="/home/claude/media"; sys.path.insert(0, REPO+"/kit")
import render as R
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H=1080,1920; FK=REPO+"/kit/fonts/"; CL=REPO+"/kit/clips/"
def inter(w,s): return ImageFont.truetype(FK+f"Inter-{w}.ttf",s)
def mono(s,b=False): return ImageFont.truetype(FK+("CourierPrime-Bold.ttf" if b else "CourierPrime-Regular.ttf"),s)
RED=(214,40,40)
FF=shutil.which("ffmpeg")
def grain(im,amt=10):
    n=Image.effect_noise(im.size,amt).convert("L"); return Image.blend(im,Image.merge("RGB",(n,n,n)),0.06)
def wt(d,x,y,text,f,fill,maxw,lh=1.3):
    for para in text.split("\n"):
        for ln in (R.wrap(d,para,f,maxw) or [""]):
            d.text((x,y),ln,font=f,fill=fill); y+=int(f.size*lh)
    return y
def stills_to_video(frames,durs,out):
    cmd=[FF,"-nostdin","-v","error","-y"]
    for s,du in zip(frames,durs): cmd+=["-loop","1","-t",f"{du:.2f}","-i",s]
    n=len(frames); cmd+=["-f","lavfi","-t",f"{sum(durs):.2f}","-i","anullsrc=r=44100:cl=stereo"]
    fc="".join(f"[{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0,format=yuv420p,fps=30,noise=alls=3:allf=t[v]"
    cmd+=["-filter_complex",fc,"-map","[v]","-map",f"{n}:a","-c:v","libx264","-preset","veryfast","-crf","20","-c:a","aac","-b:a","128k","-shortest","-movflags","+faststart",out]
    subprocess.run(cmd,check=True)

# ---- department of overthinking, case #1
def casefile(path, nrows, final):
    bg=Image.new("RGB",(W,H),(16,16,18)); pw,ph=900,1300
    paper=Image.new("RGBA",(pw,ph),(240,235,222,255)); d=ImageDraw.Draw(paper); x=70
    d.text((x,70),"DEPARTMENT OF OVERTHINKING",font=mono(40,True),fill=(30,30,30))
    d.text((x,124),"case file #001 · opened 11:52 p.m.",font=mono(32),fill=(70,70,70))
    d.line((x,186,pw-x,186),fill=(60,60,60),width=3)
    rows=[("SUBJECT","the shared playlist got renamed."),("EVIDENCE","\"ours\" is now \"car songs\"."),
          ("THEORY","it's over. the car gets custody."),("ACTION","checked if my songs are still in it. 9 times.")]
    rows=rows[:nrows]+([("STATUS","under investigation")] if nrows==4 and not final else [])
    if final: rows.append(("9:04 A.M. FINDING","they made it for saturday's drive."))
    y=225
    for k,v in rows:
        d.text((x,y),k,font=mono(30,True),fill=(90,90,90)); y+=44
        y=wt(d,x,y,v,mono(40),(25,25,25),pw-2*x)+30
    if final:
        st=Image.new("RGBA",(720,200),(0,0,0,0)); sd=ImageDraw.Draw(st)
        sd.rounded_rectangle((8,8,712,192),radius=14,outline=RED+(235,),width=9)
        sd.text((360,100),"CASE DISMISSED",font=mono(78,True),fill=RED+(235,),anchor="mm")
        st=st.rotate(9,expand=True,resample=Image.BICUBIC); paper.alpha_composite(st,(90,ph-285))
    paper=paper.rotate(-1.4,expand=True,resample=Image.BICUBIC)
    sh=Image.new("RGBA",paper.size,(0,0,0,0)); sh.paste((0,0,0,170),mask=paper.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(28))
    ox,oy=(W-paper.width)//2,330
    bg=bg.convert("RGBA"); bg.alpha_composite(sh,(ox+10,oy+24)); bg.alpha_composite(paper,(ox,oy)); bg=bg.convert("RGB"); d=ImageDraw.Draw(bg)
    d.text((W/2,150),"the department of overthinking\nhas opened an investigation.",font=inter("SemiBold",52),fill=(245,245,245),anchor="ma",align="center",spacing=14)
    R.wordmark(d,W/2,1730,64,(245,245,245)); grain(bg).save(path,quality=92)

def department(outdir):
    os.makedirs(outdir,exist_ok=True); fr=[]
    for i,(n,f) in enumerate([(1,False),(2,False),(3,False),(4,False),(4,True)]):
        p=f"{outdir}/{i+1:02d}.jpg"; casefile(p,n,f); fr.append(p)
    stills_to_video(fr,[2.6,2.4,3.0,3.0,3.8],outdir+".mp4")

# ---- breaking news over footage
def chyron_png(path, tag, time, label, head, ticker, wordmark=False):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); dim=Image.new("RGBA",(W,H),(0,0,0,115)); im.alpha_composite(dim); d=ImageDraw.Draw(im)
    tw=d.textlength(tag,font=inter("Bold",38))+60
    d.rectangle((60,120,60+tw,176),fill=RED); d.text((60+tw/2,148),tag,font=inter("Bold",38),fill="white",anchor="mm")
    d.text((80+tw,148),time,font=inter("SemiBold",38),fill="white",anchor="lm")
    y0=760; lw=d.textlength(label,font=inter("Bold",44))+80
    d.rectangle((0,y0,lw,y0+76),fill=RED); d.text((40,y0+38),label,font=inter("Bold",44),fill="white",anchor="lm")
    d.rectangle((0,y0+76,W,y0+300),fill=(248,248,248))
    f=inter("Bold",60); lines=R.wrap(d,head,f,860); assert len(lines)<=3,(head,lines)
    yy=y0+76+(224-len(lines)*int(60*1.12))//2
    for ln in lines: d.text((40,yy),ln,font=f,fill=(15,15,15)); yy+=int(60*1.12)
    d.rectangle((0,y0+300,W,y0+372),fill=(20,20,24))
    assert d.textlength(ticker,font=inter("SemiBold",30))<=880,ticker
    d.text((40,y0+336),ticker,font=inter("SemiBold",30),fill=(220,220,220),anchor="lm")
    if wordmark: R.wordmark(d,W/2,1700,58,(245,245,245))
    im.save(path)

def breaking(spec,out):
    tmp=out+".parts"; os.makedirs(tmp,exist_ok=True); segs=[]
    for i,b in enumerate(spec):
        png=f"{tmp}/t{i}.png"; chyron_png(png,*b["chyron"],wordmark=b.get("wordmark",False))
        seg=f"{tmp}/s{i}.mp4"
        subprocess.run([FF,"-v","error","-y","-ss",str(b["ss"]),"-t",str(b["dur"]),"-i",CL+b["src"],"-i",png,"-filter_complex",
            f"[0:v]scale={W}:{H},fps=30,format=yuv420p,noise=alls=5:allf=t[v];[v][1:v]overlay=0:0,format=yuv420p[o]","-map","[o]","-an","-c:v","libx264","-preset","veryfast","-crf","18",seg],check=True)
        segs.append(seg); 
        subprocess.run([FF,"-v","error","-y","-ss","0.5","-i",seg,"-frames:v","1",f"{tmp}/f{i}.jpg"],check=True)
    lst=f"{tmp}/list.txt"; open(lst,"w").write("".join(f"file '{os.path.abspath(s)}'\n" for s in segs)); tot=sum(b["dur"] for b in spec)
    subprocess.run([FF,"-v","error","-y","-f","concat","-safe","0","-i",lst,"-f","lavfi","-t",str(tot),"-i","anullsrc=r=44100:cl=stereo","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","23","-maxrate","6M","-bufsize","12M","-c:a","aac","-b:a","128k","-shortest","-movflags","+faststart",out],check=True)

BN=[
 {"src":"city_traffic_night_13071301.mp4","ss":2,"dur":3.2,"chyron":("LIVE","11:58 p.m.","BREAKING","you sent a long text. they replied \"haha\".","DEVELOPING: one (1) haha · SOURCE: 2 a.m. brain")},
 {"src":"rain_window_city_14869852.mp4","ss":2,"dur":2.8,"chyron":("LIVE","12:41 a.m.","BREAKING","the long text has been reread. it is very long.","DEVELOPING: considering an unsend · SOURCE: 2 a.m. brain")},
 {"src":"night_4am_clock_6943542.mp4","ss":9,"dur":2.8,"chyron":("LIVE","1:26 a.m.","BREAKING","follow-up text drafted. it says \"lol anyway\".","DEVELOPING: dubi has the phone · SOURCE: 2 a.m. brain")},
 {"src":"morning_sun_curtains_15012593.mp4","ss":3,"dur":3.8,"wordmark":True,"chyron":("UPDATE","9:02 a.m.","UPDATE","they replied: \"sorry, was half asleep. yes to saturday.\"","STATUS: case dismissed · SOURCE: the actual text")},
]
if __name__=="__main__":
    what=sys.argv[1]
    if what=="dept": department(REPO+"/2026-12/W2-dept-001")
    if what=="bn": breaking(BN,REPO+"/2026-12/W2-breaking-haha.mp4")
