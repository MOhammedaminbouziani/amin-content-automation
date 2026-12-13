import argparse, json, random, subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(n): return ImageFont.truetype(F,n)
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--count",type=int,default=8)
    a=p.parse_args()
    day=datetime.now(ZoneInfo("Europe/Amsterdam")).date().isoformat()
    out=Path("out");out.mkdir(exist_ok=True)
    records=[]
    # Original interpretation of interactive Bubble Wrap questions in sources 004 and 006.
    # This is a visual guessing challenge, not a claim that the original creator used this exact layout.
    prompts=[("Welke bubbel is anders?", "different"),("Welke bubbel mist een stip?", "dot"),("Vind de afwijkende bubbel", "different"),("Zie jij de bubbel zonder stip?", "dot"),("Welke bubbel heeft een andere kleur?", "different"),("Welke bubbel is leeg?", "dot"),("Vind de andere bubbel", "different"),("Welke bubbel valt op?", "different")]
    for i,(hook,mode) in enumerate(prompts[:max(0,min(a.count,8))]):
        rng=random.Random(day+str(i)); target=rng.randrange(35)
        hue=[(95,205,186),(182,154,245),(243,176,112),(119,178,239)][i%4]
        bg=(23,27,42); alt=(245,110,154)
        stem=f"bubble-{day}-{i+1:02d}"
        frames=[]
        for reveal in [False,True]:
            im=Image.new("RGB",(W,H),bg); d=ImageDraw.Draw(im)
            words=hook.split(); lines=[]; line=""
            for word in words:
                trial=(line+" "+word).strip()
                if line and d.textlength(trial,font=font(70))>900:lines.append(line);line=word
                else:line=trial
            lines.append(line)
            for k,line in enumerate(lines):d.text((540,205+k*85),line,font=font(70),fill="white",anchor="mt")
            for j in range(35):
                row,col=divmod(j,5);x=220+col*160;y=560+row*145
                fill=alt if j==target and mode=="different" else hue
                d.ellipse((x-66,y-66,x+66,y+66),fill=fill,outline=(240,240,250),width=3)
                d.ellipse((x-43,y-46,x+8,y-18),fill=tuple(min(255,v+35) for v in fill))
                if not(mode=="dot" and j==target):d.ellipse((x-9,y-9,x+9,y+9),fill=bg)
                if reveal and j==target:d.ellipse((x-78,y-78,x+78,y+78),outline="white",width=10)
            bottom=f"Rij {target//5+1}, kolom {target%5+1}" if reveal else "Kun jij hem vinden?"
            d.text((540,1630),bottom,font=font(56),fill="white",anchor="mt")
            d.text((540,1760),"AMIN FINDS",font=font(30),fill=(160,170,190),anchor="mt")
            frame=out/(stem+str(int(reveal))+".png");im.save(frame);frames.append(frame)
        dest=out/(stem+".mp4")
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-loop","1","-framerate","30","-t","6","-i",str(frames[0]),"-loop","1","-framerate","30","-t","3","-i",str(frames[1]),"-filter_complex","[0:v][1:v]concat=n=2:v=1:a=0[v]","-map","[v]","-c:v","libx264","-preset","fast","-crf","23","-pix_fmt","yuv420p","-movflags","+faststart",str(dest)],check=True)
        for f in frames:f.unlink()
        records.append({"id":stem,"file":dest.name,"title":hook,"caption":hook+" #bubblewrap #zoekchallenge #aminfinds","duration":9,"source":"004 and 006, Notion summary; original interpretation","format":"bubble-wrap-experiment"})
    (out/"manifest.json").write_text(json.dumps({"date":day,"posts":records},ensure_ascii=False,indent=2))
    print("Rendered",len(records),"original experiment videos")
if __name__=="__main__":main()
