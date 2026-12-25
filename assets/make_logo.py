from PIL import Image, ImageDraw, ImageFilter
import math
S=1024
mask=Image.new("L",(S,S),0); md=ImageDraw.Draw(mask)
md.rounded_rectangle([200,90,824,640],radius=80,fill=255)
md.polygon([(200,560),(824,560),(512,950)],fill=255)
body=Image.new("RGBA",(S,S),(0,0,0,0)); bd=ImageDraw.Draw(body)
for y in range(S):
    t=y/S; bd.line([(0,y),(S,y)],fill=(int(12+8*t),int(118-52*t),int(128-42*t),255))
im=Image.new("RGBA",(S,S),(0,0,0,0)); im.paste(body,(0,0),mask)
d=ImageDraw.Draw(im)
# gold border: draw mask outline approx
d.rounded_rectangle([200,90,824,640],radius=80,outline=(245,197,66,255),width=20)
d.line([(212,580),(512,938),(812,580)],fill=(245,197,66,255),width=20)
# drop
d.ellipse([422,230,602,520],fill=(242,249,255,255))
d.polygon([(512,150),(435,340),(589,340)],fill=(242,249,255,255))
d.ellipse([465,315,525,455],fill=(155,212,240,255))
for k,col in enumerate([(245,197,66,255),(255,255,255,255),(95,205,225,255)]):
    pts=[(330+i*5.5,600+k*52+24*math.sin(i/5.5+k)) for i in range(66)]
    d.line(pts,fill=col,width=24)
gl=Image.new("RGBA",(S,S),(0,0,0,0)); gd=ImageDraw.Draw(gl)
gd.ellipse([240,100,580,450],fill=(255,255,255,90)); gl=gl.filter(ImageFilter.GaussianBlur(50))
# clip gloss to shield
gl.putalpha(Image.composite(gl.split()[3],Image.new("L",(S,S),0),mask))
im.alpha_composite(gl)
out=im.resize((512,512),Image.LANCZOS)
out.save("/home/hatch/workspace/grants/clickhouse-data-for-good/banjirsiaga/web/logo.png")
out.save("/home/hatch/workspace/grants/clickhouse-data-for-good/banjirsiaga/assets/logo.png")
print("ok")
