"""Draw the original sunset lily study on a fine pixel grid.

No photographs, generated images, or 3D renders are used. All coordinates
are laid out on a 320 x 216 design grid and drawn on a 960 x 648 pixel canvas.
Requires Pillow and NumPy; run from the project directory.
"""
from PIL import Image, ImageDraw
from pathlib import Path
import random
import numpy as np
from math import sin, cos, pi

W, H = 320, 216
SCALE = 3
img = Image.new('RGB', (W*SCALE, H*SCALE))

class FineDraw:
    """Keep composition coordinates readable while placing fine-grid pixels."""
    def __init__(self, target):
        self.draw = ImageDraw.Draw(target)

    def coords(self, points):
        if points and isinstance(points[0], (int, float)):
            return tuple(round(p*SCALE) for p in points)
        return [(round(x*SCALE), round(y*SCALE)) for x, y in points]

    def polygon(self, points, fill, outline=None):
        self.draw.polygon(self.coords(points), fill=fill, outline=outline, width=2 if outline else 1)

    def line(self, points, fill, width=1, joint=None):
        self.draw.line(self.coords(points), fill=fill, width=max(1,round(width*SCALE*.65)), joint=joint)

    def rectangle(self, points, fill):
        self.draw.rectangle(self.coords(points), fill=fill)

    def ellipse(self, points, fill):
        self.draw.ellipse(self.coords(points), fill=fill)

    def point(self, point, fill):
        x,y = self.coords(point)
        self.draw.point((x,y), fill=fill)

d = FineDraw(img)
rng = random.Random(17)

# A small, deliberately selected palette. These colors recur throughout the art.
INK = '#160f17'
SHADOW = '#26151b'
BROWN = '#382019'
EARTH = '#563019'
RUSSET = '#7a3d20'
COPPER = '#a95524'
ORANGE = '#c7712a'
AMBER = '#e09637'
HONEY = '#f1b44f'
CREAM = '#f9ce78'
LEAF_DARK = '#242217'
LEAF = '#3a341c'
LEAF_LIT = '#6d5525'

# Closely spaced color steps create a fine, dithered sunset instead of broad bands.
bands = [
 (0, 28, '#27202d'), (28, 52, '#392532'), (52, 76, '#542d33'),
 (76, 100, '#703835'), (100, 125, '#934a35'), (125, 150, '#b96236'),
 (150, 173, '#d0803d'), (173, 194, '#e0a454'), (194, 216, '#b56d39'),
]
height, width = H*SCALE, W*SCALE
yy, xx = np.mgrid[0:height, 0:width]
stops = np.array([row[0]*SCALE for row in bands] + [height-1])
colors = np.array([tuple(bytes.fromhex(row[2][1:])) for row in bands] + [tuple(bytes.fromhex(bands[-1][2][1:]))])
bayer = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])
sky = np.empty((height,width,3),dtype=np.uint8)
for c in range(3):
    value = np.interp(yy, stops, colors[:,c]) + (bayer[yy%4,xx%4]-7.5)*.45
    sky[:,:,c] = np.clip(np.round(value/4)*4,0,255).astype(np.uint8)
img.paste(Image.fromarray(sky, 'RGB'))

# The low sun has several small color steps rather than three large rings.
for inset, color in [(0,'#df9944'),(2,'#e4a04a'),(4,'#e9a950'),(6,'#edb158'),
                     (8,'#f1b960'),(10,'#f4c169'),(12,'#f6c873'),(14,'#f9d080')]:
    d.ellipse((226+inset*.5,111+inset*.5,279-inset*.5,164-inset*.5),fill=color)

def cloud(x,y,parts,shadow,lit):
    for dx,dy,w,h in parts:
        d.rectangle((x+dx,y+dy,x+dx+w,y+dy+h),fill=shadow)
        if w>9:
            d.line((x+dx+2,y+dy,x+dx+w-2,y+dy),fill=lit)

cloud(-9,35,[(0,6,27,3),(17,3,21,4),(32,0,28,5),(54,4,30,3),(77,7,21,2)],'#34232e','#56313a')
cloud(181,48,[(0,5,28,3),(20,2,29,4),(43,0,32,4),(68,4,31,3),(95,7,25,2)],'#452733','#78403c')
cloud(-10,92,[(0,5,29,3),(23,2,25,4),(45,0,31,5),(71,5,23,2)],'#6c3330','#a45a39')
cloud(186,94,[(0,4,29,3),(24,1,34,3),(53,0,27,4),(78,3,30,2)],'#884431','#cc773f')
cloud(211,166,[(0,3,22,2),(18,0,23,3),(37,2,33,2),(68,4,18,2)],'#c87938','#f3b654')
cloud(-5,178,[(0,2,26,2),(20,0,31,3),(48,3,26,2)],'#c3753b','#ecae58')

# Dark horizon; the space behind the bouquet stays open.
d.polygon([(0,197),(16,190),(27,194),(39,187),(53,194),(68,191),(84,198),(106,193),(127,198),(148,192),(170,198),(190,192),(209,197),(227,190),(245,195),(263,190),(280,196),(300,188),(319,194),(319,216),(0,216)],fill='#683b29')
d.polygon([(0,207),(23,200),(37,204),(55,198),(74,204),(93,199),(111,205),(137,200),(154,206),(177,201),(198,207),(220,199),(239,205),(263,198),(283,204),(304,198),(319,201),(319,216),(0,216)],fill='#3f2923')

# A pixel-perfect line helper: all outlines and veins land on integer pixels.
def line(points, color, width=1):
    d.line(points,fill=color,width=width,joint='curve')
smooth_petals = False
def poly(points, fill, outline=None):
    if smooth_petals and len(points) >= 4:
        # A small corner cut rounds the petal silhouettes on the fine grid.
        for _ in range(2):
            rounded = []
            for a,b in zip(points,points[1:]+points[:1]):
                rounded.append((a[0]*.78+b[0]*.22,a[1]*.78+b[1]*.22))
                rounded.append((a[0]*.22+b[0]*.78,a[1]*.22+b[1]*.78))
            points=rounded
    d.polygon(points, fill=fill, outline=outline)

def leaf(x,y,dx,dy,w=3,lit=False):
    # Pointed tapered shape with a single angular bend, deliberately asymmetrical.
    length=max(abs(dx),abs(dy),1)
    nx=-dy/length; ny=dx/length
    bx=x+dx*.47; by=y+dy*.47
    pts=[(x,y),(round(bx+nx*w),round(by+ny*w)),(x+dx,y+dy),(round(bx-nx*w*.62),round(by-ny*w*.62))]
    poly(pts,LEAF_DARK,INK)
    poly([(x,y),(round(bx+nx*w),round(by+ny*w)),(x+dx,y+dy)],LEAF if not lit else '#51441f')
    line([(x,y),(round(x+dx*.53),round(y+dy*.53)),(x+dx,y+dy)],LEAF_LIT if lit else '#51421f')

def bud(x,y,dx,dy,width=4,lit=True):
    length=max(abs(dx),abs(dy),1); nx=-dy/length; ny=dx/length
    bx=x+dx*.48; by=y+dy*.48
    poly([(x,y),(round(bx+nx*width),round(by+ny*width)),(x+dx,y+dy),(round(bx-nx*width),round(by-ny*width))],EARTH,INK)
    poly([(x,y),(round(bx+nx*width*.8),round(by+ny*width*.8)),(x+dx,y+dy)],'#816029' if lit else '#48361e')
    line([(x,y),(round(x+dx*.50),round(y+dy*.50)),(x+dx,y+dy)],'#b2853a' if lit else '#705127')
    line([(round(x+dx*.28+nx*width*.42),round(y+dy*.28+ny*width*.42)),(round(x+dx*.69+nx*width*.28),round(y+dy*.69+ny*width*.28))], '#d2a046' if lit else '#806028')

# Individual cut stems gather together at the bottom, then fan out to flowers.
for points in [
 [(135,220),(131,195),(121,174),(105,157)],
 [(139,220),(138,187),(136,144),(133,84)],
 [(143,220),(148,182),(163,130),(185,82)],
 [(148,220),(158,183),(188,139),(228,91)],
 [(151,220),(169,181),(211,122),(254,68)],
 [(134,220),(122,184),(100,139),(81,105),(69,87)],
 [(137,220),(132,174),(119,119),(113,69),(104,42)],
 [(142,220),(143,159),(145,101),(145,55),(142,29)],
 [(146,220),(154,158),(177,100),(193,51),(207,30)],
 [(150,220),(168,160),(201,111),(226,69),(238,40)]]:
    line(points,INK,2);line(points,'#4b3820')

# Dark, clustered foliage behind flowers.
leaves=[
 (121,201,-32,-27,4,0),(119,191,-34,-16,4,0),(115,178,-37,-24,4,0),
 (119,164,-30,-34,4,1),(111,148,-32,-18,4,0),(105,130,-30,-28,3,1),
 (103,115,-29,-18,3,0),(112,108,-16,-30,3,1),(121,101,-13,-25,3,0),
 (134,134,-22,-31,4,0),(137,121,20,-31,4,1),(141,101,-11,-28,3,0),
 (151,126,19,-28,3,0),(157,111,20,-29,3,1),(166,102,20,-30,3,0),
 (166,153,24,-27,4,1),(171,169,30,-22,4,0),(163,187,32,-17,4,0),
 (153,202,30,-16,4,0),(190,126,24,-26,4,0),(202,109,23,-26,3,1),
 (216,104,22,-24,3,0),(223,87,17,-23,3,1),(178,70,20,-25,3,1),
 (139,72,-10,-27,3,1),(126,67,-17,-24,3,0),(148,210,-19,-26,4,0)]
for x,y,dx,dy,w,lit in leaves: leaf(x,y,dx,dy,w,lit)

for b in [(69,87,-9,-29,4,1),(88,98,4,-31,4,1),
          (110,60,-13,-25,4,1),(142,47,-1,-26,3,1),
          (165,58,6,-24,3,0),(193,50,14,-24,4,1),
          (227,59,11,-22,3,1),(211,93,18,-22,4,0)]: bud(*b)

# Dark, partly hidden flower cluster on the right: every petal is offset.
def shade_flower(cx,cy):
    poly([(cx,cy),(cx-26,cy-5),(cx-38,cy-18),(cx-27,cy-22),(cx-9,cy-16)],'#3c241b',INK)
    poly([(cx,cy),(cx-17,cy-22),(cx-18,cy-37),(cx-10,cy-34),(cx+3,cy-14)],'#44281b',INK)
    poly([(cx,cy),(cx+6,cy-24),(cx+19,cy-33),(cx+17,cy-13),(cx+7,cy+2)],'#4c2c1b',INK)
    poly([(cx,cy),(cx+20,cy-11),(cx+35,cy-5),(cx+24,cy+2),(cx+5,cy+5)],'#3c241a',INK)
    poly([(cx,cy),(cx+10,cy+14),(cx+11,cy+27),(cx+2,cy+21),(cx-4,cy+4)],'#332017',INK)
    poly([(cx,cy),(cx-15,cy+13),(cx-25,cy+17),(cx-18,cy+4),(cx-5,cy-2)],'#2c1c17',INK)
    for dx,dy in [(-9,-13),(-3,-17),(5,-14),(12,-9)]:
        line([(cx,cy),(cx+dx,cy+dy)],'#7a5027');d.point((cx+dx,cy+dy),fill='#ad7232')
shade_flower(228,88)
shade_flower(255,65)
shade_flower(247,118)

# Upper left bloom, with distinct folded, overlapping petals.
# Back petals
def upper_left():
    poly([(134,82),(122,73),(112,58),(109,48),(114,48),(125,58),(134,73)],EARTH,INK)
    poly([(130,76),(122,61),(121,47),(126,43),(132,46),(138,60),(137,75)],RUSSET,INK)
    poly([(134,76),(137,61),(144,48),(152,46),(155,51),(153,63),(143,78)],COPPER,INK)
    # Wide left petal and its reflected fold.
    poly([(133,81),(119,77),(108,76),(99,79),(93,84),(94,89),(107,91),(124,88),(133,86)],COPPER,INK)
    poly([(96,84),(104,80),(115,79),(127,82),(118,84),(103,85)],AMBER)
    line([(98,86),(110,84),(123,84)],HONEY)
    # Curving right petal.
    poly([(134,79),(144,72),(156,71),(169,75),(176,81),(174,85),(162,83),(150,87),(139,87)],RUSSET,INK)
    poly([(144,78),(154,74),(165,76),(172,80),(161,79),(150,81)],AMBER)
    # Lower two petals fold back in different directions.
    poly([(131,85),(124,94),(116,101),(108,105),(110,96),(117,86),(125,82)],COPPER,INK)
    poly([(127,86),(121,96),(113,101),(117,92)],AMBER)
    poly([(135,84),(142,91),(145,102),(142,109),(134,105),(128,96),(129,88)],RUSSET,INK)
    poly([(136,89),(141,96),(142,104),(137,100),(133,94)],COPPER)
    # Individually stepped petal details.
    line([(122,75),(119,64),(116,57)],AMBER)
    line([(126,76),(125,62),(126,53)],COPPER)
    line([(139,76),(144,63),(150,54)],AMBER)
    line([(140,80),(153,77),(164,78)],HONEY)
    line([(116,87),(105,88),(99,87)],'#eeac4a')
    poly([(127,82),(130,78),(136,77),(140,81),(137,87),(130,88)],EARTH)
    for pts in [[(133,83),(129,75),(128,68)],[(133,83),(132,74),(133,67)],[(133,83),(137,75),(140,70)],[(134,83),(140,78),(145,75)],[(132,83),(125,79),(121,75)]]:
        line(pts,HONEY);d.rectangle((pts[-1][0]-1,pts[-1][1]-1,pts[-1][0]+1,pts[-1][1]+1),fill='#3b1e13')
smooth_petals = True
upper_left()

# Upper right bloom: narrower and turned toward the right.
def upper_right():
    poly([(181,78),(170,68),(165,56),(168,51),(174,54),(182,65)],RUSSET,INK)
    poly([(181,75),(181,61),(187,51),(193,49),(196,53),(193,65),(188,76)],COPPER,INK)
    poly([(184,76),(194,65),(206,65),(214,71),(213,74),(203,73),(193,80)],AMBER,INK)
    poly([(185,80),(200,78),(213,82),(222,89),(218,92),(207,87),(195,87),(187,85)],COPPER,INK)
    poly([(185,83),(194,90),(197,100),(194,104),(189,99),(181,88)],RUSSET,INK)
    poly([(181,83),(173,91),(163,95),(160,93),(165,85),(176,78)],COPPER,INK)
    poly([(174,72),(170,62),(170,57),(176,61),(181,74)],AMBER)
    poly([(185,72),(187,60),(192,54),(193,60),(190,72)],HONEY)
    poly([(190,76),(200,69),(209,70),(203,73),(195,78)],HONEY)
    line([(193,81),(207,82),(216,87)],AMBER)
    line([(179,86),(169,91),(164,93)],AMBER)
    poly([(178,78),(182,75),(188,76),(191,80),(188,85),(182,86)],EARTH)
    for pts in [[(184,81),(180,71),(179,65)],[(184,81),(184,70),(186,64)],[(185,81),(190,73),(193,69)],[(185,81),(193,77),(198,74)]]:
        line(pts,HONEY);d.rectangle((pts[-1][0]-1,pts[-1][1]-1,pts[-1][0]+1,pts[-1][1]+1),fill='#472210')
upper_right()

# Main foreground lily, side-facing; its petals are explicitly drawn separately.
def foreground():
    # Backward curling upper left petal.
    poly([(98,153),(87,148),(77,138),(72,126),(74,117),(78,114),(75,125),(79,133),(90,139),(101,146)],RUSSET,INK)
    poly([(75,121),(77,117),(77,127),(82,134),(91,140),(86,139),(79,135),(75,128)],AMBER)
    # Tall cupped inner petal.
    poly([(99,153),(92,139),(91,126),(94,118),(99,116),(106,119),(111,127),(112,140),(107,151)],COPPER,INK)
    poly([(95,120),(100,118),(105,121),(108,130),(107,141),(103,147),(99,138),(96,130)],HONEY)
    poly([(95,121),(97,121),(98,130),(101,139),(103,145),(99,139),(96,130)],CREAM)
    # Petal behind the stamens sweeps upward and right.
    poly([(102,151),(111,139),(121,128),(131,124),(138,125),(139,129),(133,134),(128,139),(117,151),(109,157)],AMBER,INK)
    poly([(110,146),(121,133),(130,128),(135,128),(128,134),(118,145)],HONEY)
    line([(112,148),(123,136),(132,131)],CREAM)
    # Long horizontal right petal.
    poly([(104,153),(117,150),(130,149),(144,151),(157,156),(168,161),(168,165),(154,166),(142,165),(128,168),(114,165),(103,160)],COPPER,INK)
    poly([(109,154),(125,152),(140,153),(153,157),(162,161),(150,160),(137,160),(123,161),(112,159)],AMBER)
    poly([(117,153),(135,153),(147,156),(153,158),(138,157),(124,157)],HONEY)
    line([(121,161),(139,162),(153,163)],'#d88b31')
    # Bottom petal turns and falls away.
    poly([(103,158),(115,163),(127,169),(137,178),(143,189),(144,199),(141,204),(137,194),(133,187),(123,182),(113,175),(104,166)],RUSSET,INK)
    poly([(108,162),(122,168),(133,177),(139,188),(140,196),(134,186),(124,179),(113,173)],COPPER)
    line([(111,164),(125,173),(134,183),(138,193)],AMBER)
    # Left lower petal curls across the cup.
    poly([(101,154),(90,152),(80,154),(71,159),(69,166),(74,170),(84,168),(95,165),(105,163),(110,158)],COPPER,INK)
    poly([(74,162),(80,157),(90,155),(101,156),(96,160),(87,163),(77,164)],HONEY)
    poly([(72,165),(77,163),(87,164),(94,161),(101,160),(96,165),(84,168),(76,168)],AMBER)
    # Flower throat with tiny pollen flecks.
    poly([(96,152),(100,149),(106,149),(111,152),(112,158),(107,163),(100,162),(96,158)],EARTH)
    poly([(100,153),(104,151),(108,152),(109,157),(106,160),(101,159)],RUSSET)
    for x,y in [(98,157),(100,160),(104,160),(108,159),(110,157),(97,155)]: d.point((x,y),fill='#e9a341')
    # Stamen filaments terminate in slim, dark pollen heads.
    stems=[[(104,157),(103,147),(100,137)],[(105,157),(107,146),(106,136)],[(106,157),(112,146),(115,138)],[(106,158),(117,150),(123,144)],[(106,158),(119,153),(128,149)],[(105,158),(99,150),(96,145)]]
    for pts in stems:
        line(pts,'#f3bf66');x,y=pts[-1];poly([(x-1,y+1),(x-2,y-2),(x-1,y-4),(x+1,y-4),(x+2,y-1),(x+1,y+1)],'#563018');d.point((x-1,y-3),fill='#c7883a')
foreground()
smooth_petals = False

# A handful of near leaves gather around the bundled stems.
for item in [(130,216,-32,-29,4,0),(136,216,-26,-36,4,0),(143,216,-15,-29,4,0),
             (149,216,21,-31,4,0),(154,216,32,-28,4,0),(156,211,34,-20,4,0)]: leaf(*item)

# Fine color clusters describe folds without replacing the hand-drawn petals.
# The mask targets only the flower pigments within each flower's bounds.
pixels = np.asarray(img).astype(np.int16).copy()
original = pixels.copy()
flower_pigments = np.array([tuple(bytes.fromhex(c[1:])) for c in
    (EARTH, RUSSET, COPPER, AMBER, HONEY, CREAM, '#eeac4a', '#d88b31')])
mask_color = np.zeros((height,width),dtype=bool)
for pigment in flower_pigments:
    mask_color |= np.all(original == pigment, axis=2)
small_rng = np.random.default_rng(334)
noise = small_rng.integers(-2, 3, (height,width))
for cx, cy, rx, ry in [(133,79,46,37),(185,79,40,33),(112,157,60,49)]:
    dx = (xx/SCALE-cx)/rx
    dy = (yy/SCALE-cy)/ry
    in_bloom = (abs(dx)<1) & (abs(dy)<1) & mask_color
    # Fine radial threads and light changes follow the direction of each petal.
    angle = np.arctan2(dy,dx)
    radial = np.sqrt(dx*dx+dy*dy)
    threads = np.sin(angle*48 + radial*3.2)*2.7 + np.sin(angle*91-radial*2)*1.2
    light = 5*np.clip(-dy, -.5, .8) + 3*np.sin(radial*pi*1.6)
    variation = np.rint((threads+light+noise)/3)*3
    for channel, strength in enumerate((1,.65,.3)):
        layer=pixels[:,:,channel]
        layer[in_bloom] += np.rint(variation[in_bloom]*strength).astype(np.int16)
img = Image.fromarray(np.uint8(np.clip(pixels,0,255)), 'RGB')

out = Path(__file__).resolve().parents[1] / 'assets' / 'nocturne-pixel.png'
img.save(out,optimize=True)
print(f'Saved {out} ({W*SCALE}x{H*SCALE})')
