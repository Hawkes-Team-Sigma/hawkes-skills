from PIL import Image, ImageDraw, ImageFont
import os
OUT="/sessions/fervent-exciting-cannon/mnt/Chapter 6"
D="/usr/share/fonts/truetype/dejavu/"
def F(n,s):
    try: return ImageFont.truetype(D+n,s)
    except: return ImageFont.load_default()
sans=lambda s:F("DejaVuSans.ttf",s); sansb=lambda s:F("DejaVuSans-Bold.ttf",s); mono=lambda s:F("DejaVuSansMono.ttf",s); monob=lambda s:F("DejaVuSansMono-Bold.ttf",s)
W,H=760,480
def hx(h):
    h=h.lstrip("#")
    if len(h)==3: h="".join(c*2 for c in h)
    return tuple(int(h[i:i+2],16) for i in (0,2,4))
def canvas(bg="#ffffff"):
    im=Image.new("RGB",(W,H),hx(bg)); return im,ImageDraw.Draw(im)
def rr(d,b,r,fill=None,outline=None,w=1): d.rounded_rectangle(b,radius=r,fill=fill,outline=outline,width=w)
def field(d,x,y,w,h,t,f,tc="#222",fill="#fff",ol="#b9c2cc"):
    rr(d,[x,y,x+w,y+h],5,fill=hx(fill),outline=hx(ol),w=2); d.text((x+12,y+h//2-f.size//2-1),t,font=f,fill=hx(tc))
def button(d,x,y,w,h,l,f,primary=False):
    fill="#1f6fb2" if primary else "#eef1f4"; tc="#fff" if primary else "#2b3a4a"
    rr(d,[x,y,x+w,y+h],6,fill=hx(fill),outline=hx("#9fb0c0"),w=1)
    tw=d.textlength(l,font=f); d.text((x+w/2-tw/2,y+h/2-f.size/2-1),l,font=f,fill=hx(tc))
def save(im,k): im.save(os.path.join(OUT,"Example_6.4.1_%s.png"%k))

def excel():
    im,d=canvas()
    rr(d,[0,0,W,64],0,fill=hx("#217346")); d.text((22,18),"Excel",font=sansb(28),fill="white"); d.text((150,22),"Book1",font=sans(22),fill=(210,232,220))
    d.rectangle([0,64,W,120],fill=hx("#f3f5f7")); d.line([0,120,W,120],fill=hx("#d4dae0"))
    field(d,20,76,90,34,"A1",sans(22)); d.text((124,80),"fx",font=sansb(24),fill=hx("#1e7e34"))
    field(d,168,76,W-190,34,"=NORM.S.INV(0.7357)",mono(22),tc="#0b3d91")
    gx0,gy0=52,128; cw,ch=130,52; cols=4
    rows=(H-gy0-30)//ch
    d.rectangle([0,gy0,W,gy0+32],fill=hx("#eef1f4")); d.rectangle([0,gy0,gx0,H-10],fill=hx("#eef1f4"))
    for c in range(cols+1):
        x=gx0+c*cw; d.line([x,gy0,x,H-10],fill=hx("#dfe4e9"))
        if c<cols:
            lab=chr(65+c); tw=d.textlength(lab,font=sansb(22)); d.text((x+cw/2-tw/2,gy0+6),lab,font=sansb(22),fill=hx("#5b6b7b"))
    for rrow in range(rows+1):
        y=gy0+32+rrow*ch; d.line([0,y,W,y],fill=hx("#dfe4e9"))
        if rrow<rows: d.text((16,gy0+32+rrow*ch+14),str(rrow+1),font=sans(20),fill=hx("#5b6b7b"))
    d.line([gx0,gy0,gx0,H-10],fill=hx("#cfd6dd"))
    ax,ay=gx0,gy0+32; d.rectangle([ax+2,ay+2,ax+cw-2,ay+ch-2],outline=hx("#1e7e34"),width=3)
    d.text((ax+16,ay+14),"0.63",font=monob(24),fill=hx("#173a17"))
    save(im,"xl")

def desmos():
    im,d=canvas()
    rr(d,[0,0,W,60],0,fill=hx("#2f9e44")); d.text((22,16),"Desmos",font=sansb(26),fill="white")
    pw=300; d.line([pw,60,pw,H],fill=hx("#e2e6ea"))
    d.rectangle([0,76,pw,210],outline=hx("#eef1f4"),width=1)
    d.ellipse([16,104,46,134],fill=hx("#2f9e44")); d.text((24,107),"1",font=sansb(22),fill="white")
    d.text((60,86),"normaldist(0,1)",font=mono(21),fill=hx("#222")); d.text((60,118),".inversecdf(0.7357)",font=mono(21),fill=hx("#222")); d.text((60,150),"= 0.63",font=monob(22),fill=hx("#1e7e34"))
    import math
    base=H-90; cx=pw+(W-pw)//2
    d.line([pw+24,base,W-20,base],fill=hx("#c4ccd4"),width=2); d.line([cx,90,cx,H-30],fill=hx("#c4ccd4"),width=2)
    pts=[]
    for i in range(0,W-pw-44):
        xx=pw+24+i; t=(i/(W-pw-44))*6-3; yy=base-int(230*math.exp(-t*t/2)); pts.append((xx,yy))
    d.line(pts,fill=hx("#2c5f9e"),width=4)
    mx=cx+58; d.line([mx,base-220,mx,base],fill=hx("#c0392b"),width=3)
    save(im,"ds")

def dialog(title,color,rows_fn,k,buttons=(("OK",True),("Cancel",False))):
    im,d=canvas("#eef0f2")
    rr(d,[40,40,W-40,H-40],10,fill=hx("#f6f7f9"),outline=hx("#b9c2cc"),w=1)
    rr(d,[40,40,W-40,92],8,fill=hx(color)); d.rectangle([40,80,W-40,92],fill=hx(color))
    d.text((62,52),title,font=sansb(24),fill="white"); d.text((W-72,52),"X",font=sansb(22),fill="white")
    rows_fn(d)
    bw=140; x=W-60-bw*len(buttons)-12*(len(buttons)-1)
    for lab,p in buttons:
        button(d,x,H-86,bw,42,lab,sans(20),primary=p); x+=bw+12
    save(im,k)

def minitab():
    def rows(d):
        bx=80;y=120
        for lab,sel in [("Probability density",False),("Cumulative probability",False),("Inverse cumulative probability",True)]:
            d.ellipse([bx,y,bx+22,y+22],outline=hx("#5b6b7b"),width=2,fill=hx("#fff"))
            if sel: d.ellipse([bx+5,y+5,bx+17,y+17],fill=hx("#1f6fb2"))
            d.text((bx+34,y-2),lab,font=sans(22),fill=hx("#222")); y+=48
        d.text((bx,y+10),"Mean:",font=sans(22),fill="#222"); field(d,bx+200,y+4,150,36,"0",mono(22))
        d.text((bx,y+62),"Standard deviation:",font=sans(22),fill="#222"); field(d,bx+260,y+56,150,36,"1",mono(22))
        yy=y+118; d.ellipse([bx,yy,bx+22,yy+22],outline=hx("#5b6b7b"),width=2,fill=hx("#fff")); d.ellipse([bx+5,yy+5,bx+17,yy+17],fill=hx("#1f6fb2"))
        d.text((bx+34,yy-2),"Input constant:",font=sans(22),fill="#222"); field(d,bx+250,yy-4,170,36,"0.7357",mono(22))
    dialog("Normal Distribution","#4b2e83",rows,"mt")

def spss():
    def rows(d):
        d.text((70,120),"Target Variable:",font=sans(22),fill="#222"); field(d,300,114,200,36,"z_value",mono(20))
        d.text((70,182),"Numeric Expression:",font=sans(22),fill="#222")
        rr(d,[70,216,W-70,330],6,fill=hx("#fff"),outline=hx("#b9c2cc"),w=2)
        d.text((86,236),"IDF.NORMAL(0.7357, 0, 1)",font=mono(22),fill=hx("#0b3d91")); d.text((86,280),"=  0.63",font=monob(24),fill=hx("#1e7e34"))
    dialog("Compute Variable","#1f5fa6",rows,"sp",buttons=(("OK",True),("Paste",False),("Cancel",False)))

def jmp():
    def rows(d):
        d.text((80,124),"Probability  >  Normal Quantile",font=sans(22),fill="#445")
        rr(d,[80,170,W-80,270],8,fill=hx("#fff7ef"),outline=hx("#e3b98a"),w=2)
        d.text((100,196),"Normal Quantile",font=mono(24),fill=hx("#222")); d.text((100,228),"(0.7357, 0, 1)",font=mono(24),fill=hx("#222"))
        d.text((100,320),"Result:",font=sans(22),fill="#445"); rr(d,[230,312,400,352],6,fill=hx("#eaf6ec"),outline=hx("#bfe3c6"),w=1); d.text((250,320),"0.63",font=monob(24),fill=hx("#1e7e34"))
    dialog("Formula Editor","#e36c0a",rows,"jmp",buttons=(("OK",True),))

def rguroo():
    def rows(d):
        bx=90;y=130
        d.text((bx,y),"Mean",font=sans(22),fill="#222"); field(d,bx+250,y-4,150,36,"0",mono(22))
        d.text((bx,y+56),"Standard deviation",font=sans(22),fill="#222"); field(d,bx+250,y+52,150,36,"1",mono(22))
        d.text((bx,y+112),"P(X ≤ x)",font=sans(22),fill="#222"); field(d,bx+250,y+108,150,36,"0.7357",mono(22))
        d.text((bx,y+176),"Solve for x:",font=sansb(22),fill="#222"); rr(d,[bx+250,y+168,bx+410,y+206],6,fill=hx("#eaf6ec"),outline=hx("#bfe3c6"),w=1); d.text((bx+270,y+174),"0.63",font=monob(24),fill=hx("#1e7e34"))
    dialog("Probability Calculator — Normal","#6f42c1",rows,"rg",buttons=(("Calculate",True),))

def hawkes():
    def rows(d):
        bx=90;y=130
        d.text((bx,y),"Area to the left",font=sans(22),fill="#222"); field(d,bx+280,y-4,160,40,"0.7357",mono(22))
        d.text((bx,y+64),"Mean",font=sans(22),fill="#222"); field(d,bx+280,y+60,160,40,"0",mono(22))
        d.text((bx,y+128),"Standard deviation",font=sans(22),fill="#222"); field(d,bx+280,y+124,160,40,"1",mono(22))
        d.text((bx+150,y+208),"z =",font=sansb(26),fill="#222"); rr(d,[bx+220,y+198,bx+380,y+242],6,fill=hx("#eaf6ec"),outline=hx("#bfe3c6"),w=1); d.text((bx+240,y+204),"0.63",font=monob(26),fill=hx("#1e7e34"))
    dialog("Inverse Normal","#b8121b",rows,"hk",buttons=(("Calculate",True),))

def rconsole():
    im,d=canvas("#1e1e1e")
    rr(d,[0,0,W,52],0,fill=hx("#2d2d2d")); d.text((22,12),"R Console",font=sansb(24),fill="#d6d6d6")
    for i,c in enumerate(["#ff5f57","#febc2e","#28c840"]): d.ellipse([W-96+i*26,16,W-80+i*26,32],fill=hx(c))
    y=90; lh=42
    d.text((24,y),"> ",font=monob(24),fill="#6fc3ff"); d.text((58,y),"qnorm(0.7357)",font=mono(24),fill="#e6e6e6"); y+=lh
    d.text((24,y),"[1] 0.6300108",font=mono(24),fill="#9cdcfe"); y+=lh
    d.text((24,y),"> ",font=monob(24),fill="#6fc3ff"); d.rectangle([58,y+2,72,y+30],fill=hx("#cccccc"))
    save(im,"r")

for fn in [excel,desmos,minitab,spss,jmp,rguroo,hawkes,rconsole]: fn()
print("regenerated taller mocks (600x560)")
