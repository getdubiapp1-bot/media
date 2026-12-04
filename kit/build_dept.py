"""Department of overthinking builder. Usage: python3 kit/build_dept.py case.json outdir  (writes outdir/01..05.jpg and outdir.mp4)
case.json: {"num":"002","opened":"1:07 a.m.","rows":[[k,v]x4],"finding":[label,text],"stamp":"CASE DISMISSED"|"VALID"}"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_w2_formats as B
from PIL import Image, ImageDraw, ImageFilter
W,H=B.W,B.H; mono=B.mono; inter=B.inter; RED=B.RED; R=B.R
def casefile(c, path, nrows, final):
    bg=Image.new("RGB",(W,H),(16,16,18)); pw,ph=900,1300
    paper=Image.new("RGBA",(pw,ph),(240,235,222,255)); d=ImageDraw.Draw(paper); x=70
    d.text((x,70),"DEPARTMENT OF OVERTHINKING",font=mono(40,True),fill=(30,30,30))
    d.text((x,124),f"case file #{c['num']} · opened {c['opened']}",font=mono(32),fill=(70,70,70))
    d.line((x,186,pw-x,186),fill=(60,60,60),width=3)
    rows=[tuple(r) for r in c["rows"]][:nrows]+([("STATUS","under investigation")] if nrows==4 and not final else [])
    if final: rows.append(tuple(c["finding"]))
    y=225
    for k,v in rows:
        d.text((x,y),k,font=mono(30,True),fill=(90,90,90)); y+=44
        y=B.wt(d,x,y,v,mono(40),(25,25,25),pw-2*x)+30
    if final:
        st=Image.new("RGBA",(720,200),(0,0,0,0)); sd=ImageDraw.Draw(st)
        sd.rounded_rectangle((8,8,712,192),radius=14,outline=RED+(235,),width=9)
        sd.text((360,100),c.get("stamp","CASE DISMISSED"),font=mono(78,True),fill=RED+(235,),anchor="mm")
        st=st.rotate(9,expand=True,resample=Image.BICUBIC); paper.alpha_composite(st,(90,ph-285))
    paper=paper.rotate(-1.4,expand=True,resample=Image.BICUBIC)
    sh=Image.new("RGBA",paper.size,(0,0,0,0)); sh.paste((0,0,0,170),mask=paper.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(28))
    ox,oy=(W-paper.width)//2,330
    bg=bg.convert("RGBA"); bg.alpha_composite(sh,(ox+10,oy+24)); bg.alpha_composite(paper,(ox,oy)); bg=bg.convert("RGB"); d=ImageDraw.Draw(bg)
    d.text((W/2,150),"the department of overthinking\nhas opened an investigation.",font=inter("SemiBold",52),fill=(245,245,245),anchor="ma",align="center",spacing=14)
    R.wordmark(d,W/2,1730,64,(245,245,245)); B.grain(bg).save(path,quality=92)
if __name__=="__main__":
    c=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True); fr=[]
    for i,(n,f) in enumerate([(1,False),(2,False),(3,False),(4,False),(4,True)]):
        p=f"{out}/{i+1:02d}.jpg"; casefile(c,p,n,f); fr.append(p)
    B.stills_to_video(fr,[2.6,2.4,3.0,3.0,3.8],out+".mp4")
