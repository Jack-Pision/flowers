"""Paint an original pixel-art study of seven white tulips in a green field.

All pixels are generated from shapes and seeded color fields, without a photo.
Run with Python, Pillow, and NumPy: python3 tools/draw_white_tulips.py
"""
from pathlib import Path
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

W,H=368,552
rng=random.Random(44021)
rng_np=np.random.default_rng(554)
yy,xx=np.mgrid[0:H,0:W]

def noise(width,height):
    cells=rng_np.integers(0,256,(height,width),dtype=np.uint8)
    return np.asarray(Image.fromarray(cells).resize((W,H),Image.Resampling.BILINEAR),dtype=np.float32)/255-.5

# Large, medium and pixel-sized fields combine into a painted meadow.
large=noise(18,27)
medium=noise(92,138)
small=np.asarray(Image.fromarray(rng_np.integers(0,256,(H//2,W//2),dtype=np.uint8)).resize((W,H),Image.Resampling.NEAREST),dtype=np.float32)/255-.5
vignette=np.clip(((xx-W*.5)/(W*.77))**2+((yy-H*.45)/(H*.88))**2,0,1)
y=yy/H
base=np.stack([87-19*y,116-20*y,18+4*y],axis=-1)
strength=31*large+24*medium+10*small-25*vignette
arr=np.clip(base+strength[:,:,None]*np.array([.8,1,.22]),0,255)
# A restrained set of steps keeps the texture painterly at pixel resolution.
arr=np.round(arr/4)*4
image=Image.fromarray(np.uint8(arr),'RGB')
d=ImageDraw.Draw(image)

# Broken grass fragments provide the reference's soft, block-painted field.
for i in range(2700):
    x=rng.randrange(W); y=rng.randrange(H)
    r,g,b=image.getpixel((x,y)); bright=rng.choice([-13,-9,-5,5,9,13])
    c=(max(0,min(255,r+bright)),max(0,min(255,g+bright)),max(0,min(255,b+round(bright*.3))))
    rw=rng.choice([1,2,2,3,4]);rh=rng.choice([2,3,4,6])
    d.rectangle((x,y,x+rw,y+rh),fill=c)

# Save the painted field separately so the flowers can move over it.
assets=Path(__file__).resolve().parents[1]/'assets'
assets.mkdir(exist_ok=True)
background=image.copy()
background.save(assets/'white-tulips-background.png',optimize=True)

def save_changed_pixels(before, after, path):
    """Store only painted pixels as a transparent animation layer."""
    old=np.asarray(before.convert('RGB'))
    new=np.asarray(after.convert('RGB'))
    changed=np.any(old!=new,axis=2)
    rgba=np.zeros((H,W,4),dtype=np.uint8)
    rgba[changed,:3]=new[changed]
    rgba[changed,3]=255
    Image.fromarray(rgba,'RGBA').save(path,optimize=True)

# Curved stems use several thin lines instead of heavy black outlines.
flowers=[
    (172,49,68,87,'top'), (88,106,68,85,'left'), (254,107,71,84,'right'),
    (185,163,69,85,'center'), (68,207,69,82,'lowerleft'),
    (294,207,69,82,'lowerright'), (145,262,65,77,'bottom')
]
for idx,(cx,top,fw,fh,name) in enumerate(flowers):
    base=top+fh-1
    target=178+(idx-3)*3
    bendx=cx+(target-cx)*.48
    points=[(cx,base-3),(cx+(target-cx)*.15,base+38),(bendx,base+(515-base)*.65),(target,523)]
    points=[tuple(map(int,p)) for p in points]
    d.line(points,fill=(18,56,24),width=10,joint='curve')
    d.line([(x+2,y) for x,y in points],fill=(33,83,28),width=3,joint='curve')
    d.line([(x-3,y) for x,y in points],fill=(16,48,24),width=2,joint='curve')

# Smooth polygon edges remain crisp when magnified; long, bowed leaves overlap.
def cubic(p0,p1,p2,p3,count=28):
    out=[]
    for i in range(count+1):
        t=i/count;u=1-t
        out.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    return out

def leaf(base,tip,width,shade,curve=0):
    bx,by=base;tx,ty=tip
    dx,dy=tx-bx,ty-by;length=math.hypot(dx,dy);nx=-dy/length;ny=dx/length
    p1=(bx+dx*.25+nx*width*.50+curve,by+dy*.25)
    p2=(bx+dx*.74+nx*width*1.15+curve,by+dy*.74)
    q1=(bx+dx*.75-nx*width*1.05+curve,by+dy*.75)
    q2=(bx+dx*.20-nx*width*.56+curve,by+dy*.20)
    edge=cubic(base,p1,p2,tip)+cubic(tip,q1,q2,base)
    leafmask=Image.new('L',(W,H));ImageDraw.Draw(leafmask).polygon([(int(x),int(y)) for x,y in edge],fill=255)
    inside=np.asarray(leafmask)>0
    # Layered green tonal patches give each blade a broad, curved surface.
    local=((xx-bx)*nx+(yy-by)*ny)/max(width,1)
    along=np.clip(((xx-bx)*dx+(yy-by)*dy)/(length*length),0,1)
    highlight=np.exp(-((local-.20)/.50)**2)*(.32+.25*np.sin(along*math.pi))
    grain=medium*.13+small*.08
    brightness=np.clip(.84+highlight+grain,.65,1.36)
    colors=np.clip(brightness[:,:,None]*np.array(shade),0,255)
    current=np.asarray(image).copy();current[inside]=np.uint8(colors[inside]);image.paste(Image.fromarray(current,'RGB'))
    # Muted streak follows the midrib and catches a little green light.
    line=cubic((bx,by),(bx+dx*.27+curve,by+dy*.27),(bx+dx*.75+curve,by+dy*.75),(tx,ty),22)
    lite=tuple(min(255,int(c*1.25)) for c in shade)
    d.line([(int(x),int(y)) for x,y in line],fill=lite,width=1)
    # A few short stepped strokes add the painted texture inside the silhouette.
    for i in range(18):
        t=rng.uniform(.12,.87);spread=width*math.sin(math.pi*t)*.35
        px=bx+dx*t+curve*math.sin(math.pi*t)+nx*rng.uniform(-spread,spread)
        py=by+dy*t+ny*rng.uniform(-spread,spread)
        d.rectangle((int(px),int(py),int(px)+rng.choice([1,2]),int(py)+rng.choice([3,5])),fill=lite if rng.random()>.42 else shade)

leaf_specs=[
 ((166,526),(20,291),25,(16,57,28),-12),((175,528),(25,371),24,(15,52,26),-21),
 ((175,530),(73,329),22,(23,70,29),-10),((180,527),(110,195),19,(20,72,29),-8),
 ((180,527),(122,195),18,(20,72,28),-2),((182,527),(138,271),20,(21,74,29),-7),
 ((181,528),(136,375),28,(72,103,25),-10),((183,530),(226,248),24,(20,68,27),11),
 ((184,527),(263,282),22,(18,65,28),12),((183,530),(346,277),24,(18,63,26),22),
 ((185,529),(346,338),24,(16,55,24),25),((183,531),(298,374),26,(21,69,28),22),
 ((183,528),(233,346),21,(34,88,27),8),((182,526),(166,250),14,(24,73,28),-2),
 ((180,529),(108,291),18,(21,65,28),-11),((180,530),(239,215),17,(26,76,28),10),
]
for args in leaf_specs: leaf(*args)

# Stems and leaves share one layer so they bend together in the breeze.
save_changed_pixels(background,image,assets/'white-tulips-foliage.png')

# Petal masks are separately painted so the natural overlaps remain visible.
def curve_path(start,segments,tx,ty,fw,fh,variant):
    def point(p):
        # Slightly different asymmetry on each head keeps the flowers organic.
        lean=.035*math.sin(variant*1.37)*(p[1]-.45)
        wobble=.012*math.sin(p[1]*8+variant)*math.sin(math.pi*min(1,max(0,p[1])))
        return (tx+(p[0]+lean+wobble)*fw,ty+p[1]*fh)
    current=point(start);out=[current]
    for c1,c2,end in segments:
        curve=cubic(current,point(c1),point(c2),point(end),18)
        out.extend(curve[1:]);current=point(end)
    return out

def paint_petal(cx,top,fw,fh,start,segments,base,light,variant=0,overlap_shadow=False):
    points=curve_path(start,segments,cx,top,fw,fh,variant)
    mask=Image.new('L',(W,H));md=ImageDraw.Draw(mask);md.polygon([(round(x),round(y)) for x,y in points],fill=255)
    mask_np=np.asarray(mask)>0
    if overlap_shadow:
        # A narrow, soft occlusion shadow separates overlapping white petals.
        shadow=ImageChops.offset(mask.filter(ImageFilter.GaussianBlur(2)),1,2)
        shadow_np=np.asarray(shadow,dtype=np.float32)/255
        current=np.asarray(image).astype(np.float32).copy()
        current*=1-shadow_np[:,:,None]*.09
        image.paste(Image.fromarray(np.uint8(np.clip(current,0,255)),'RGB'))
    ux=(xx-cx)/fw;vy=(yy-top)/fh
    # Broad body light plus subtle directional ridges simulate thin curved petals.
    center=np.exp(-((ux-light[0])/.21)**2-((vy-light[1])/.53)**2)
    lower=np.clip((vy-.54)*23,0,15)
    veins=np.sin(ux*40+vy*3.8+variant)*2.4
    grain=small*7+medium*12+large*4
    rim=mask_np & (np.asarray(mask.filter(ImageFilter.MinFilter(5))) == 0)
    illumination=center*light[2]-lower+veins+grain-rim*5
    col=np.array(base)[None,None,:]+illumination[:,:,None]*np.array([1,.97,.72])
    # Color levels remain clustered rather than producing smooth photographic gradients.
    col=np.round(col/2)*2
    current=np.asarray(image).copy()
    current[mask_np]=np.uint8(np.clip(col[mask_np],0,255))
    image.paste(Image.fromarray(current,'RGB'))
    return points

# Each coordinate is normalized within a head: x is centered, y goes top to base.
BACK_START=(-.43,.18)
BACK=[((-.53,.10),(-.52,.42),(-.46,.65)),((-.43,.85),(-.22,.99),(0,.99)),((.24,.99),(.43,.86),(.47,.65)),((.52,.44),(.52,.16),(.42,.14)),((.37,.11),(.36,.20),(.32,.20)),((.29,.02),(.19,.00),(.12,.08)),((.05,-.01),(-.05,-.01),(-.12,.07)),((-.20,-.01),(-.30,.03),(-.33,.18)),((-.37,.22),(-.39,.12),(-.43,.18))]
LEFT_START=(-.44,.16)
LEFT=[((-.53,.18),(-.50,.59),(-.42,.76)),((-.36,.91),(-.17,.99),(-.03,.94)),((-.22,.85),(-.29,.69),(-.31,.50)),((-.33,.33),(-.34,.12),(-.39,.11)),((-.43,.08),(-.45,.10),(-.44,.16))]
RIGHT_START=(.42,.14)
RIGHT=[((.52,.14),(.53,.49),(.45,.72)),((.40,.89),(.20,.99),(.04,.94)),((.23,.84),(.30,.67),(.30,.48)),((.32,.29),(.35,.12),(.39,.12)),((.41,.10),(.43,.10),(.42,.14))]
CENTER_START=(-.22,.20)
CENTER=[((-.28,.27),(-.31,.54),(-.24,.73)),((-.19,.90),(-.10,.94),(0,.94)),((.14,.95),(.23,.87),(.26,.71)),((.31,.48),(.26,.22),(.19,.16)),((.15,.12),(.10,.08),(.04,.10)),((-.05,.06),(-.16,.12),(-.22,.20))]
CURL_START=(-.38,.18)
CURL=[((-.36,.17),(-.33,.22),(-.32,.30)),((-.30,.41),(-.31,.56),(-.27,.68)),((-.24,.77),(-.16,.88),(-.10,.90)),((-.22,.90),(-.34,.79),(-.37,.64)),((-.41,.47),(-.41,.25),(-.38,.18))]

def tulip(cx,top,fw,fh,variant):
    paint_petal(cx,top,fw,fh,BACK_START,BACK,(181,183,153),(-.08,.28,26),variant)
    paint_petal(cx,top,fw,fh,LEFT_START,LEFT,(203,204,174),(-.31,.40,23),variant+1)
    paint_petal(cx,top,fw,fh,RIGHT_START,RIGHT,(210,209,178),(.25,.35,23),variant+2)
    paint_petal(cx,top,fw,fh,CENTER_START,CENTER,(222,220,190),(-.05,.37,25),variant+3,True)
    paint_petal(cx,top,fw,fh,CURL_START,CURL,(197,198,170),(-.35,.4,22),variant+4)
    # Short, broken petal marks add texture without drawing hard outlines.
    for offset in [-.12,-.055,.035,.11]:
        startx=int(cx+offset*fw);starty=int(top+fh*(.40+abs(offset)*.3))
        color=(224,220,192) if offset<0 else (238,234,207)
        d.line([(startx,starty),(startx,starty+int(fh*.13))],fill=color,width=1)
    # Tiny broken highlights along the petal tip.
    for k in range(7):
        px=round(cx+rng.uniform(-.22,.22)*fw);py=round(top+rng.uniform(.10,.18)*fh)
        d.point((px,py),fill=(241,237,211))

for i,(cx,top,fw,fh,name) in enumerate(flowers):
    before=image.copy()
    tulip(cx,top,fw,fh,i*1.7)
    save_changed_pixels(before,image,assets/f'white-tulips-flower-{i}.png')

# A fringe of irregular grass in front of the stems.
before_grass=image.copy()
d=ImageDraw.Draw(image)
for i in range(500):
    x=rng.randrange(W);y=rng.randrange(484,H);height=rng.randint(3,24)
    color=rng.choice([(43,87,22),(52,98,22),(66,108,23),(78,116,24),(31,75,24)])
    d.line([(x,y+height),(x+rng.randrange(-3,4),y)],fill=color,width=rng.choice([1,2,2]))
save_changed_pixels(before_grass,image,assets/'white-tulips-foreground.png')

out=Path(__file__).resolve().parents[1]/'assets'/'white-tulips.png'
image.save(out,optimize=True)
print(f'Saved {out} ({W}x{H})')
