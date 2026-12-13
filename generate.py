import argparse, json, math, subprocess
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont

# Original editorial tips, not product reviews or affiliate claims.
IDEAS = [
("Kabels onder controle","Leg kabels langs de rand.","Gebruik herbruikbare kabelbandjes.","Laat ruimte bij de aansluitingen.","desk"),
("Een rustiger bureau","Haal weg wat je niet gebruikt.","Geef je oplader een vaste plek.","Houd je werkvlak vrij.","desk"),
("Slim je tas inpakken","Groepeer kleine spullen.","Gebruik een apart vak voor kabels.","Leg vaak gebruikte spullen bovenop.","bag"),
("Je telefoon als timer","Zet een timer voor je taak.","Leg je telefoon buiten handbereik.","Neem daarna bewust pauze.","phone"),
("Maak je sleutels vindbaar","Kies één vaste plek.","Gebruik een schaaltje bij de deur.","Leg ze daar direct na thuiskomst.","home"),
("Een handige keukenlade","Sorteer op gebruik.","Leg veelgebruikte tools vooraan.","Meet de lade voor je organizers koopt.","home"),
("Check voor je een gadget koopt","Welk probleem lost het op?","Past het bij wat je al hebt?","Vergelijk prijs én verzendkosten.","check"),
("Een betere productvergelijking","Bekijk de afmetingen.","Lees ook kritische reviews.","Controleer de retourvoorwaarden.","check"),
("Opladers netjes bewaren","Sorteer op aansluiting.","Gebruik labels voor herkenning.","Vervang beschadigde kabels.","desk"),
("Een kleine kamer organiseren","Gebruik verticale ruimte.","Meet voor je iets koopt.","Bewaar spullen waar je ze gebruikt.","home"),
("Minder zoeken in je rugzak","Maak een vast vak voor sleutels.","Bundel kleine accessoires.","Controleer je tas voor vertrek.","bag"),
("Een slimme boodschappenlijst","Groepeer per winkelafdeling.","Check eerst wat je thuis hebt.","Zet hoeveelheden bij je lijst.","phone"),
("Een gadgetcadeau kiezen","Denk aan de dagelijkse routine.","Controleer compatibiliteit.","Kies iets dat echt gebruikt wordt.","check"),
("Een opgeruimde entree","Maak ruimte voor schoenen.","Geef tassen een vaste plek.","Houd de doorgang vrij.","home"),
("Handige reisvoorbereiding","Maak een korte paklijst.","Controleer stekkertype en opladers.","Bewaar belangrijke spullen apart.","bag"),
("Een digitale opruimronde","Verwijder dubbele downloads.","Maak duidelijke mapnamen.","Bewaar belangrijke bestanden veilig.","phone"),
("Je werkplek opnieuw indelen","Zet vaak gebruikte spullen dichtbij.","Laat voldoende bewegingsruimte.","Voorkom kabels op de looproute.","desk"),
("Een aankoop even uitstellen","Noteer waarom je het nodig hebt.","Vergelijk alternatieven.","Beslis pas daarna.","check"),
("Handige voorraadcheck","Groepeer vergelijkbare spullen.","Zet oudere voorraad vooraan.","Koop alleen wat ontbreekt.","home"),
("Een kabel meenemen op reis","Controleer je apparaten.","Kies passende aansluitingen.","Neem alleen benodigde accessoires.","bag"),
("Een sneller ochtendritueel","Leg spullen de avond ervoor klaar.","Maak een korte checklist.","Bewaar essentials bij elkaar.","home"),
("Kleine spullen terugvinden","Gebruik doorzichtige bakjes.","Label de inhoud.","Geef elke categorie een plek.","home"),
("Een handige schermroutine","Zet onnodige meldingen uit.","Orden je startscherm.","Maak belangrijke apps makkelijk vindbaar.","phone"),
("Goedkoop is niet altijd handig","Controleer materiaal en afmetingen.","Vergelijk de totale kosten.","Koop alleen als het probleem echt bestaat.","check"),
]
W,H=1080,1920
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(size): return ImageFont.truetype(FONT,size)
def wrap(draw, s, f, width):
    lines=[]; line=""
    for word in s.split():
        trial=(line+" "+word).strip()
        if line and draw.textlength(trial,font=f)>width: lines.append(line); line=word
        else: line=trial
    return lines+[line]
def text(draw,s,y,size,color,width=830):
    f=font(size)
    for line in wrap(draw,s,f,width):
        draw.text((W//2,y),line,font=f,fill=color,anchor="mt")
        y+=int(size*1.25)
def slide(idea,idx,step,path):
    title,*rest=idea
    tips=rest[:3]; kind=rest[3]
    bg=(10,15,20); mint=(53,239,149); white=(245,249,250)
    im=Image.new("RGB",(W,H),bg); d=ImageDraw.Draw(im)
    d.rounded_rectangle((76,110,1004,230),radius=44,fill=(27,40,44))
    d.text((120,170),"AF  /  AMIN FINDS",font=font(43),fill=mint,anchor="lm")
    text(d,title,340,86,white)
    d.rounded_rectangle((105,690,975,1200),radius=60,fill=(23,43,43),outline=mint,width=5)
    if kind=="desk":
        d.rounded_rectangle((270,830,810,1010),radius=24,outline=mint,width=14)
        d.line((360,1010,330,1130),fill=mint,width=18);d.line((720,1010,750,1130),fill=mint,width=18)
    elif kind=="bag":
        d.rounded_rectangle((340,820,740,1120),radius=65,outline=mint,width=15);d.arc((445,740,635,900),180,360,fill=mint,width=15)
    elif kind=="phone":
        d.rounded_rectangle((410,760,670,1140),radius=35,outline=mint,width=15);d.line((470,1090,610,1090),fill=mint,width=10)
    elif kind=="home":
        d.line([(320,935),(540,760),(760,935)],fill=mint,width=18);d.rectangle((365,935,715,1135),outline=mint,width=14)
    else:
        for j in range(3):
            y=830+j*110;d.line([(350,y),(380,y+25),(435,y-30)],fill=mint,width=13);d.line((480,y,740,y),fill=white,width=8)
    d.text((540,1240),f"TIP {step+1} / 3",font=font(45),fill=mint,anchor="mt")
    text(d,tips[step],1370,70,white)
    for j in range(3):
        d.rounded_rectangle((240+j*210,1640,420+j*210,1656),radius=8,fill=mint if j<=step else (65,82,83))
    im.save(path)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--date",default=datetime.now(ZoneInfo("Europe/Amsterdam")).date().isoformat())
    parser.add_argument("--count",type=int,default=8)
    parser.add_argument("--out",default="out")
    a=parser.parse_args()
    from datetime import date
    day=(date.fromisoformat(a.date)-date(2026,12,13)).days
    if day<0: raise ValueError("date before launch")
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    records=[]
    for i in range(day*8,min(day*8+max(0,min(a.count,8)),len(IDEAS))):
        idea=IDEAS[i]; stem=f"amin-{i+1:03d}"
        slides=[]
        for j in range(3):
            p=out/f"{stem}-{j}.png";slide(idea,i,j,p);slides.append(p)
        dest=out/f"{stem}.mp4"
        cmd=["ffmpeg","-hide_banner","-loglevel","error","-y"]
        for p in slides: cmd+=["-loop","1","-framerate","30","-t","4","-i",str(p)]
        cmd+=["-filter_complex","[0:v][1:v][2:v]concat=n=3:v=1:a=0[v]","-map","[v]","-c:v","libx264","-preset","fast","-crf","23","-pix_fmt","yuv420p","-movflags","+faststart",str(dest)]
        subprocess.run(cmd,check=True)
        for p in slides:p.unlink()
        records.append({"id":stem,"file":dest.name,"caption":idea[0]+". "+ " ".join(idea[1:4])+" #handigetips #aminfinds","duration":12})
    (out/"manifest.json").write_text(json.dumps({"date":a.date,"posts":records},ensure_ascii=False,indent=2))
    print(f"Rendered {len(records)} original posts. No publication performed.")
if __name__=="__main__":main()
