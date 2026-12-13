"""Original bubble-wrap challenge pilot, inspired by Notion sources 004 and 006.
Exact source footage unavailable; visual design is an experimental interpretation.
"""
import argparse,json,random,subprocess
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def frame(seed,t):
    rng=random.Random(seed)
    colors=[(230,107,177),(87,193,230),(175,139,235),(102,213,173)]
    bg=colors[seed%4]
    im=Image.new("RGB",(W,H),bg);d=ImageDraw.Draw(im)
    f=lambda n:ImageFont.truetype(FONT,n)
    def txt(s,y,n):d.text((500,y),s,font=f(n),fill=(28,25,48),anchor="mt")
    txt("BUBBLE WRAP",210,75)
    txt("Vind de afwijkende bubbel",330,48)
    txt("Welke rij en kolom?",405,47)
    target=rng.randrange(48)
    for i in range(48):
        x=145+(i%6)*140;y=570+(i//6)*135
        r=58
        d.ellipse((x-r+4,y-r+8,x+r+4,y+r+8),fill=tuple(max(0,v-52) for v in bg))
        d.ellipse((x-r,y-r,x+r,y+r),fill=tuple(min(255,v+28) for v in bg),outline=tuple(min(255,v+60) for v in bg),width=4)
        d.ellipse((x-35,y-35,x+5,y-13),fill=tuple(min(255,v+75) for v in bg))
        if i==target:
            d.ellipse((x-13,y-13,x+13,y+13),fill=(52,40,74))
        if t==2 and i==target:d.ellipse((x-r-9,y-r-9,x+r+9,y+r+9),outline=(255,255,255),width=10)
    txt("Zoek de bubbel met een stip" if t<2 else f"Oplossing: rij {target//6+1}, kolom {target%6+1}",1690,42)
    return im
def main():
    p=argparse.ArgumentParser();p.add_argument("--date",default=datetime.now(ZoneInfo("Europe/Amsterdam")).date().isoformat());p.add_argument("--count",type=int,default=8);p.add_argument("--out",default="out");a=p.parse_args()
    out=Path(a.out);out.mkdir(exist_ok=True,parents=True);posts=[]
    from datetime import date
    day=(date.fromisoformat(a.date)-date(2026,12,13)).days
    # Finite pilot: avoid unbounded near-identical publication.
    for i in range(min(max(a.count,0),2) if day==0 else 0):
        seed=392+i;stem=f"bubble-pilot-{i+1:02d}";paths=[]
        for j in range(3):
            path=out/f"{stem}-{j}.png";frame(seed,j).save(path);paths.append(path)
        cmd=["ffmpeg","-hide_banner","-loglevel","error","-y"]
        for path in paths:cmd+=["-loop","1","-framerate","30","-t","4","-i",str(path)]
        cmd+=["-filter_complex","[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]","-map","[v]","-c:v","libx264","-preset","fast","-crf","23","-pix_fmt","yuv420p","-movflags","+faststart",str(out/f"{stem}.mp4")]
        subprocess.run(cmd,check=True)
        for path in paths:path.unlink()
        posts.append({"id":stem,"file":stem+".mp4","caption":"Kun jij de afwijkende bubbel vinden? De oplossing staat aan het einde. #bubblewrap #zoekpuzzel","duration":12,"source":"Notion 004/006","format":"experimental original bubble wrap"})
    (out/"manifest.json").write_text(json.dumps({"date":a.date,"posts":posts},ensure_ascii=False,indent=2))
    print("Rendered",len(posts),"original bubble-wrap pilot posts")
if __name__=="__main__":main()
