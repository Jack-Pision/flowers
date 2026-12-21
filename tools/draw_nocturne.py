"""Generate the original Nocturne artwork from curved parametric flower surfaces.

The image is drawn locally from geometry; it contains no photographic assets.
The browser scales the resulting artwork using nearest-neighbour pixels.
"""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import math
import random
from pathlib import Path

S = 2
W, H = 735, 496
rng = random.Random(408)

def sunset_background():
    """Paint a deep amber sky with a low sun and softly layered clouds."""
    yy, xx = np.mgrid[0:H*S, 0:W*S].astype(np.float32)
    x, y = xx / S, yy / S
    stops = [
        (0.00, (30, 21, 31)),
        (0.30, (67, 33, 39)),
        (0.58, (121, 55, 43)),
        (0.78, (183, 91, 45)),
        (0.95, (214, 143, 65)),
        (1.00, (120, 68, 39)),
    ]
    channels = [np.interp(y / H, [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(3)]
    sky = np.stack(channels, axis=-1)

    # A wide, warm halo, with a defined sun in the open space to the right.
    sun_x, sun_y = 508, 325
    distance = np.sqrt(((x - sun_x) / 1.15) ** 2 + ((y - sun_y) / .95) ** 2)
    glow = np.exp(-((distance / 150) ** 2))
    sky += glow[:, :, None] * np.array([38, 31, 14])
    disc = np.clip((37 - distance) / 2, 0, 1)
    sky = sky * (1 - disc[:, :, None] * .8) + np.array([255, 205, 121]) * disc[:, :, None] * .8

    # Darken the corners slightly to retain contrast around the foliage.
    vignette = np.clip(((x - W*.48) / (W*.8))**2 + ((y - H*.55) / (H*.9))**2, 0, 1)
    sky *= (1 - .25*vignette[:, :, None])
    background = Image.fromarray(np.uint8(np.clip(sky, 0, 255)), 'RGB')

    clouds = Image.new('RGBA', background.size, (0, 0, 0, 0))
    cloud_draw = ImageDraw.Draw(clouds)
    cloud_rng = random.Random(681)
    # Broken clusters build cloud shapes rather than full-width stripes.
    for cx, cy, width, height, color in [
        (89, 82, 160, 23, (44, 27, 38, 112)),
        (458, 103, 175, 27, (70, 35, 39, 105)),
        (188, 151, 145, 20, (98, 43, 39, 95)),
        (619, 196, 148, 21, (116, 50, 36, 85)),
        (69, 248, 155, 23, (122, 49, 35, 90)),
        (421, 251, 114, 16, (146, 68, 36, 73)),
        (664, 278, 123, 17, (153, 68, 33, 73)),
        (454, 383, 155, 13, (182, 100, 44, 65)),
    ]:
        for _ in range(11):
            ex = cx + cloud_rng.uniform(-.52, .52) * width
            ey = cy + cloud_rng.uniform(-.34, .34) * height
            ew = cloud_rng.uniform(.16, .40) * width
            eh = cloud_rng.uniform(.35, .9) * height
            cloud_draw.ellipse(((ex-ew/2)*S, (ey-eh/2)*S, (ex+ew/2)*S, (ey+eh/2)*S), fill=color)
    clouds = clouds.filter(ImageFilter.GaussianBlur(3*S))
    return Image.alpha_composite(background.convert('RGBA'), clouds).convert('RGB')

image = sunset_background()
draw = ImageDraw.Draw(image)

def path(points, color, width=1):
    draw.line([(int(x*S),int(y*S)) for x,y in points], fill=color, width=max(1,int(width*S)), joint='curve')

def bezier(p0,p1,p2,p3,steps=32):
    result=[]
    for i in range(steps+1):
        t=i/steps; u=1-t
        result.append(tuple(u**3*p0[k]+3*u*u*t*p1[k]+3*u*t*t*p2[k]+t**3*p3[k] for k in range(2)))
    return result

def shape(points, fill):
    draw.polygon([(int(x*S),int(y*S)) for x,y in points], fill=fill)

def leaf(x,y,angle,length,width,brightness):
    # Curved lance-shaped blade with a raised central vein.
    vx,vy=math.sin(angle),-math.cos(angle)
    px,py=-vy,vx
    bend=rng.uniform(-.25,.25)*length
    def point(t,u):
        curve=bend*math.sin(t*math.pi)*t
        w=width*math.sin(math.pi*t)**.72
        return x+vx*length*t+px*(curve+w*u), y+vy*length*t+py*(curve+w*u)
    edge=[point(t/16,1) for t in range(17)]+[point(t/16,-1) for t in range(16,-1,-1)]
    shape(edge,(int(30*brightness),int(25*brightness),int(12*brightness)))
    side=[point(t/16,0) for t in range(17)]+[point(t/16,1) for t in range(16,-1,-1)]
    shape(side,(int(53*brightness),int(37*brightness),int(13*brightness)))
    path([point(t/20,0) for t in range(21)],(int(91*brightness),int(59*brightness),int(19*brightness)),.45)
    for u in (-.55,.55):
        path([point(t/20,u) for t in range(2,19)],(int(61*brightness),int(42*brightness),int(15*brightness)),.35)

def bud(x,y,angle,length,width,brightness):
    vx,vy=math.sin(angle),-math.cos(angle); px,py=-vy,vx
    def point(t,u):
        bulge=math.sin(math.pi*t)**.65 * (1-.25*t)
        return x+vx*length*t+px*width*bulge*u, y+vy*length*t+py*width*bulge*u
    shape([point(t/24,1) for t in range(25)]+[point(t/24,-1) for t in range(24,-1,-1)],tuple(int(c*brightness) for c in (50,35,14)))
    for i in range(10):
        u=-.9+i*.18
        strength=(.23+.77*max(0,1-abs(u+.3))**1.7)*brightness
        path([point(t/30,u) for t in range(1,30)],tuple(int(c*strength) for c in (130,83,30)),max(.5,width*.13))
    path([point(t/30,-.18) for t in range(2,29)],tuple(int(c*brightness) for c in (160,103,42)),.55)

# Shadowy stems: hand-placed around the reference's open central void.
stems=[((22,500),(4,368),(37,212),(20,95)),((77,500),(53,380),(67,252),(66,144)),((102,500),(110,390),(136,302),(160,211)),((142,500),(144,367),(232,228),(274,92)),((219,500),(202,377),(290,202),(308,37)),((294,500),(316,352),(373,150),(380,15)),((420,500),(436,355),(496,174),(548,56)),((539,500),(564,361),(622,170),(632,42)),((671,500),(652,346),(692,211),(706,92))]
for i,curve in enumerate(stems):
    pts=bezier(*curve)
    path(pts,(22,21,13),2.8)
    path([(x-.7,y) for x,y in pts],(49,34,15),.7)

# Many occluded blades form irregular clusters along the left and right edges.
for i in range(77):
    side=rng.choice(['left','left','right','bottom'])
    if side=='left': x=rng.uniform(-20,190); y=rng.uniform(215,520)
    elif side=='right': x=rng.uniform(510,760); y=rng.uniform(180,510)
    else: x=rng.uniform(30,705); y=rng.uniform(390,535)
    a=rng.uniform(-1.15,1.15); length=rng.uniform(32,126); width=rng.uniform(3,13)
    leaf(x,y,a,length,width,rng.uniform(.25,.78))

buds=[(19,142,-.06,80,10,.62),(60,202,.16,93,11,.69),(111,240,-.12,67,7,.45),(152,231,.52,97,10,.75),(279,131,-.47,79,8,.72),(309,77,-.46,84,8,.63),(375,86,.14,85,8,.52),(407,113,.75,102,10,.63),(554,108,-.78,89,7,.62),(618,78,-.14,81,7,.38),(699,115,.45,68,7,.43)]
for b in buds: bud(*b)

triangles=[]
flower_count=0
def norm(v):
    v=np.array(v,dtype=float); length=np.linalg.norm(v)
    return v/length if length else v

def flower(cx,cy,size,normal,rotation,light=1,seed=1,spread=1):
    # A separate curved mesh for every tepal. The two whorls overlap and use
    # different lengths, widths and curl; normals drive diffuse/rim lighting.
    global flower_count
    flower_count += 1
    local=random.Random(seed)
    n=norm(normal)
    right=norm(np.cross([0,1,0],n))
    up=norm(np.cross(n,right))
    phi=math.radians(rotation)
    bx=right*math.cos(phi)+up*math.sin(phi)
    by=-right*math.sin(phi)+up*math.cos(phi)
    lightdir=norm([-.5,.75,1.1])
    for k in range(6):
        whorl=k//3; angle=k%3*2*math.pi/3+whorl*math.pi/3+local.uniform(-.14,.14)
        radial=bx*math.cos(angle)+by*math.sin(angle)
        lateral=-bx*math.sin(angle)+by*math.cos(angle)
        length=size*local.uniform(.88,1.18)*(1.03 if whorl else 1)
        width=size*local.uniform(.24,.34)*(1.05 if whorl else 1)
        curve=local.uniform(-.28,.28)*size
        phase=local.uniform(0,6)
        mesh=[]
        for i in range(49):
            t=i/48
            # Steep initial cup that flares out and recurves towards the tip.
            r=length*(.07*t+.93*t**1.30)*spread
            z=size*(.76*t-.72*max(0,(t-.62)/.38)**1.4)
            w=width*math.sin(math.pi*t)**.74*(.82+.28*t)
            row=[]
            for j in range(25):
                u=j/12-1
                edge=(abs(u)**1.65)*(.055*size)*math.sin(math.pi*t)
                wrinkle=.025*size*math.sin(3*math.pi*t+phase+u*2)*abs(u)*math.sin(math.pi*t)
                shift=curve*math.sin(math.pi*t)*t
                pos=radial*r+lateral*(u*w+shift)+n*(z-edge+wrinkle+.025*size*(1-u*u)*math.sin(math.pi*t))
                row.append(pos)
            mesh.append(row)
        for i in range(48):
            for j in range(24):
                a,b,c,d=mesh[i][j],mesh[i+1][j],mesh[i+1][j+1],mesh[i][j+1]
                normalvec=norm(np.cross(b-a,d-a))
                diffuse=abs(float(np.dot(normalvec,lightdir)))
                t=(i+.5)/48; u=(j+0.5)/12-1
                central=math.exp(-(u/.18)**2)*.09
                veins=(math.sin(u*31+phase)+math.sin(u*57+t*4))*.012
                shadow=1-.58*(1-t)**2
                variation=.92+.10*math.sin(t*8+phase)+.045*math.sin(t*35+u*8)
                luminance=light*shadow*variation*(.40+.55*diffuse+central+veins)
                col=tuple(max(0,min(255,int(ch*luminance))) for ch in (222,132,45))
                coords=[(cx+v[0],cy-v[1]) for v in (a,b,c,d)]
                depth=sum(v[2] for v in (a,b,c,d))/4
                triangles.append((flower_count,depth,coords,col))
    # Stamens are added after the surface pass in screen coordinates below.
    return (cx,cy,size,bx,by,n,light)

# Shadow flowers are low contrast and disappear into the right edge.
flowers=[]
flowers.append(flower(624,181,84,(-.32,.05,.95),-18,.20,31,.89))
flowers.append(flower(724,138,66,(-.4,.1,.9),12,.18,32,.9))
flowers.append(flower(703,255,74,(-.3,-.2,.93),-6,.15,33,.9))
flowers.append(flower(308,181,92,(.28,.05,.96),-15,.82,11,1))
flowers.append(flower(418,176,82,(-.45,.15,.88),25,.88,22,.98))
flowers.append(flower(244,356,116,(.38,.2,.9),10,1.23,45,1.06))
# Painter's order is stable across the local mesh depth; petals overlap naturally.
for group,depth,points,color in sorted(triangles,key=lambda t:(t[0],t[1])): shape(points,color)

# Fine tubular filaments and dark elongated anthers, individually curved.
for cx,cy,size,bx,by,n,light in flowers:
    if light < .3: continue
    for i in range(6):
        a=2*math.pi*i/6+.2
        start=n*(size*.25)+ (bx*math.cos(a)+by*math.sin(a))*size*.035
        end=n*(size*.74)+(bx*math.cos(a)+by*math.sin(a))*size*(.25+(i%2)*.045)
        mid=(start+end)*.5+n*size*.05
        p0=(cx+start[0],cy-start[1]); p1=(cx+mid[0],cy-mid[1]); p2=(cx+end[0],cy-end[1])
        path(bezier(p0,p1,p1,p2,15),tuple(int(c*light) for c in (195,143,67)),1.1)
        ex,ey=p2; r=size*.035
        draw.ellipse(((ex-r)*S,(ey-r*1.35)*S,(ex+r)*S,(ey+r*1.35)*S),fill=tuple(int(c*light) for c in (80,38,13)))
        path([(ex-r*.3,ey-r*.6),(ex+r*.3,ey-r*.65)],tuple(int(c*light) for c in (164,99,40)),.5)

# Sparse thin stems and leaves in the deepest foreground.
for i in range(25):
    x=rng.choice([rng.uniform(-20,170),rng.uniform(560,770)])
    y=rng.uniform(360,530)
    leaf(x,y,rng.uniform(-1.3,1.3),rng.uniform(35,100),rng.uniform(2,8),rng.uniform(.15,.42))

out=Path(__file__).resolve().parents[1]/'assets'/'nocturne-generated.png'
image.save(out,optimize=True)
print(f'Saved {out}')
