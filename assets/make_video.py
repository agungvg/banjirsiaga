from PIL import Image, ImageDraw, ImageFont
import pathlib, textwrap
R=pathlib.Path(__file__).resolve().parent.parent
W,H=1280,720; PAPER=(247,242,231); INK=(18,51,50); TEAL=(11,94,99)
serif="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
sans="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
sansb="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def slide(title,lines,img=None,img_h=560):
    im=Image.new("RGB",(W,H),PAPER); d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,10],fill=TEAL)
    d.text((60,44),title,font=ImageFont.truetype(serif,52),fill=INK)
    y=130
    for ln in lines:
        for w in textwrap.wrap(ln,52 if img else 72):
            d.text((60,y),w,font=ImageFont.truetype(sans,30),fill=INK); y+=42
        y+=14
    if img:
        p=Image.open(R/img).convert("RGB"); p.thumbnail((520,img_h))
        im.paste(p,(W-p.width-50,(H-p.height)//2))
    return im
scenes=[
 slide("BanjirSiaga",["Hujan 72 jam ke depan,","jadi warna siaga untuk warga.","", "Untuk perangkat desa, RT/RW,","dan relawan — tanpa paham data."],"assets/logo.png",420),
 slide("Masalahnya",["Malam hari, hujan naik.","Aplikasi cuaca menunjukkan milimeter —","tidak ada yang tahu harus apa.","", "Yang bergerak pertama bukan analis data."],"assets/screenshot-mobile.png"),
 slide("Medan: ORANYE",["80.9 mm dalam 72 jam ke depan.","", "Pantau sungai tiap 3 jam, bersihkan","saluran, ingatkan warga dataran rendah.","", "Satu warna. Satu tindakan."],"assets/screenshot-mobile.png"),
 slide("12 kota, data nyata",["Open-Meteo: hujan per jam,","30 hari lalu + 7 hari prakiraan.","10.656 baris, provenance tersimpan.","", "Pontianak 64.4 · Palembang 60.5","Jakarta 43.3 mm — KUNING."],"assets/screenshot-desktop.png"),
 slide("ClickHouse di baliknya",["MergeTree: banjirsiaga.rain_hourly","Query akumulasi 72 jam: ~18 ms.","Engine ClickHouse 26.12.1.1 (chdb),","SQL sama untuk ClickHouse Cloud.","", "AWS Lambda→S3 blueprint ·","Langfuse trace tiap saran siaga."]),
 slide("Bukan pengganti BMKG",["Heuristik transparan, dikalibrasi","bersama BPBD per daerah aliran sungai.","", "Warna + tindakan, untuk yang","bergerak pertama.","", "github.com/agungvg/banjirsiaga"],"assets/logo.png",420),
]
out=R/"assets"/"scenes"; out.mkdir(exist_ok=True)
for i,s in enumerate(scenes): s.save(out/f"s{i}.png")
print(len(scenes),"scenes")
