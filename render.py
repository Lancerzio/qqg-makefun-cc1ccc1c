"""The Bell of Tides. All geometry, color fields and music are synthesized here."""
import math
import random
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

W, H, FPS, SHOT = 480, 854, 24, 4
ROOT = Path(__file__).resolve().parent
PI = math.pi
sin, cos = math.sin, math.cos
# Horizon, sun position and apparent size, distance to the tide keeper.
SHOTS = [
    (620, 329, 282, 92, 160, 792, 2.1), (535, 150, 346, 64, 300, 710, .85),
    (690, 230, 235, 141, 95, 785, .95), (550, 336, 256, 85, 223, 806, 2.45),
    (610, 236, 340, 160, 332, 770, .62), (493, 134, 306, 113, 93, 830, 1.45),
    (641, 238, 230, 104, 215, 748, .9), (598, 318, 308, 60, 187, 793, 2.12),
]
PALETTES = [((21,13,54),(230,78,116)),((9,26,54),(62,178,180)),
            ((32,13,64),(170,83,198)),((21,26,55),(242,133,89)),
            ((29,12,61),(239,101,171)),((9,30,56),(78,184,173)),
            ((27,20,65),(182,142,217)),((17,32,69),(248,161,107))]


def landscape(i):
    horizon, sx, sy, r, *_ = SHOTS[i]
    high, low = np.array(PALETTES[i], dtype=float)
    y, x = np.mgrid[:H,:W]
    z = np.clip(y/horizon, 0, 1)
    haze = .1*np.sin(x/100+y/52+i)*np.sin(y/80-x/133)
    blend = np.clip(z**1.3 + haze, 0, 1)
    sky = high + (low-high)*blend[:,:,None]
    dist = np.hypot(x-sx,y-sy)
    halo = np.exp(-abs(dist-r)/40)
    sky += halo[:,:,None]*[40,27,18]
    disc = dist < r
    for k,(a,b) in enumerate(zip([255,234,168],[244,99,130])):
        sky[:,:,k] = np.where(disc, a+(b-a)*np.clip((y-sy+r)/(2*r),0,1),sky[:,:,k])
    img=Image.fromarray(np.uint8(np.clip(sky,0,255))); d=ImageDraw.Draw(img); rng=random.Random(630+i)
    for _ in range(230):
        px,py=rng.randrange(W),rng.randrange(horizon-40)
        if math.hypot(px-sx,py-sy)<r+4: continue
        c=rng.randrange(132,248); d.point((px,py), fill=(c,c,244))
        if c>232: d.line((px-2,py,px+2,py),fill=(c,c,229));d.line((px,py-3,px,py+3),fill=(c,c,229))
    # Teeth of a drowned mountain range, then its near-black reflection.
    for layer in range(3):
        ridge=[(x,horizon-100+layer*40-45*sin(x/87+layer+i)-rng.randrange(35)) for x in range(-12,W+15,12)]
        tone=[(97,69,117),(59,50,91),(38,39,66)][layer]; d.polygon(ridge+[(W,H),(0,H)],fill=tone)
        for a,b in zip(ridge,ridge[1:]):
            if a[1]<b[1]: d.polygon([a,b,(a[0]+8,a[1]+35)], fill=tuple(min(255,c+12) for c in tone))
    d.rectangle((0,horizon,W,H),fill=(26,30,59))
    for _ in range(1250):
        py=rng.randrange(horizon,H); px=rng.randrange(W); near=abs(px-sx)<(py-horizon)*.48+16
        color=(rng.randrange(151,224),104,143) if near else (51,58+rng.randrange(27),100)
        d.line((px,py,px+rng.randrange(2,16),py),fill=color)
    return img


def bell(d,x,y,r,t):
    # A hollow chrome bell: nested facets and an orbiting clapper of sea glass.
    shape=[(-.80,.46),(-.56,.2),(-.43,-.46),(-.18,-.72),(.18,-.72),(.43,-.46),(.56,.20),(.80,.46)]
    pts=[(x+a*r,y+b*r) for a,b in shape]
    d.polygon(pts, fill=(128,127,173)); d.line(pts,fill=(255,233,176),width=3)
    for a,b,col in [(-.55,-.36,(194,222,229)),(-.32,-.12,(255,227,172)),(-.04,.15,(62,58,111)),(.17,.36,(224,160,173))]:
        d.polygon([(x+a*r*.48,y-.65*r),(x+b*r*.48,y-.65*r),(x+b*r,y+.4*r),(x+a*r,y+.4*r)],fill=col)
    d.ellipse((x-.8*r,y+.32*r,x+.8*r,y+.61*r),fill=(44,37,75),outline=(251,217,166),width=2)
    cx=x+.22*r*sin(t); cy=y+.6*r
    d.line((x,y+.43*r,cx,cy),fill=(255,220,178),width=2)
    d.polygon([(cx,cy-.10*r),(cx+.075*r,cy),(cx,cy+.18*r),(cx-.075*r,cy)],fill=(147,255,228))


def keeper(d,x,y,s,t):
    def poly(points,color): d.polygon([(x+a*s,y+b*s) for a,b in points],fill=color)
    # Split-tail mantle, pearl-white hood seam and the crescent visor.
    sway=3*sin(t)
    poly([(-14,-87),(8,-95),(33,-68),(51+sway,-4),(20,-14),(10,0),(-8,-13),(-45,0),(-29,-59)],(34,28,65))
    poly([(-14,-85),(-4,-66),(-25,-13),(-44,-1)],(106,83,135))
    poly([(11,-87),(27,-67),(46+sway,-8),(30,-20),(9,-62)],(196,114,144))
    poly([(-23,-89),(-16,-117),(3,-136),(20,-122),(24,-95),(7,-82)],(208,177,176))
    poly([(-18,-91),(-11,-113),(4,-127),(15,-116),(20,-96),(6,-86)],(27,34,66))
    poly([(-10,-102),(4,-99),(16,-106),(6,-95)],(144,254,229))
    poly([(-19,-87),(10,-91),(30,-76),(47,-78),(63,-90),(51,-69),(30,-66)],(244,180,125))


def frame(bg,i,u):
    horizon,sx,sy,r,kx,ky,scale=SHOTS[i]; t=i*SHOT+u; img=bg.copy();d=ImageDraw.Draw(img)
    bx=[357,178,258,376,238,199,225,361][i]; by=[524,390,422,483,390,371,352,505][i]+6*sin(t*1.4)
    size=[24,64,99,32,141,82,50,28][i]
    for n in range(3):
        rx=size*(.98+.31*((u/2.8+n/3)%1));ry=rx*.23
        d.arc((bx-rx,by-ry,bx+rx,by+ry),190,342,fill=(189,232,223),width=2)
    # The keeper's call wakes an instrument hidden in the sky. Its ribs
    # rise from the tide, pivot into a dial, then scatter into a constellation.
    if 2 <= i <= 6:
        center = (bx, by)
        spread = [68, 105, 175, 143, 122][i-2]
        for spoke in range(12):
            angle = spoke*PI/6 + .06*t
            ux, uy = cos(angle), sin(angle)
            reach = spread*(1.15+.055*sin(u+spoke))
            tip = (center[0]+reach*ux, center[1]+reach*uy)
            base = (center[0]+spread*.82*ux, center[1]+spread*.82*uy)
            wing = (base[0]-uy*8, base[1]+ux*8)
            d.polygon([tip,wing,base],fill=(247,212,170))
            d.polygon([tip,base,(base[0]+uy*6,base[1]-ux*6)],fill=(107,169,189))
        if i in (4,5):
            for inset in (0,8):
                rr=spread+inset
                d.arc((bx-rr,by-rr,bx+rr,by+rr),15+u*3,328+u*3,fill=(232,199,178))
    if i == 7:
        stars=[(48,218),(104,168),(152,184),(199,135),(241,169),(285,120),(333,142)]
        d.line(stars,fill=(168,162,183),width=3)
        for j,(px,py) in enumerate(stars):
            length=5+2*sin(t+j)
            d.polygon([(px,py-length),(px+2,py),(px,py+length),(px-2,py)],fill=(244,232,188))
    bell(d,bx,by,size,t)
    for n in range(8):
        depth=(u/8+n/8)%1; width=20+depth**2*360; py=horizon+5+depth**2*200
        d.arc((sx-width,py-8*depth,sx+width,py+8*depth),5,175,fill=(120,154,167))
    d.polygon([(kx-130*scale,H),(kx-33*scale,ky-3),(kx+18*scale,ky-5),(kx+107*scale,H)],fill=(30,26,53))
    keeper(d,kx+2*sin(t),ky,scale,t);return img


def score(path):
    rate=44100;dur=len(SHOTS)*SHOT;t=np.arange(rate*dur)/rate; music=np.zeros_like(t)
    for i,root in enumerate([50,46,53,48,55,51,46,50]):
        local=t-i*SHOT; beat=np.maximum(local,0); env=np.minimum(beat/.65,1)*np.exp(-np.maximum(beat-3,0)/1.0)
        for interval in [0,7,12,16,21]:
            freq=440*2**((root+interval-69)/12);music+=.038*env*(np.sin(2*PI*freq*beat)+.6*np.sin(2*PI*(freq+.7)*beat))
        for j,step in enumerate([12,19,16,24]):
            q=np.maximum(local-.25-j*.83,0); freq=440*2**((root+step-69)/12)
            music+=.12*np.minimum(q/.012,1)*np.exp(-q*2.6)*(np.sin(2*PI*freq*q)+.28*np.sin(2*PI*freq*2.73*q))
    music*=np.clip((dur-t)/2,0,1); stereo=np.column_stack((music,.82*music+.18*np.roll(music,890)))
    with wave.open(str(path),'wb') as f:
        f.setparams((2,2,rate,0,'NONE','NONE'));f.writeframes((stereo*30000).astype('<i2').tobytes())


def render():
    with tempfile.TemporaryDirectory() as tmp:
        audio=Path(tmp)/'score.wav';score(audio);dest=ROOT/'video.mp4'
        args=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(audio),'-vf','scale=720:1280:flags=lanczos,setsar=1','-c:v','libx264','-crf','19','-threads','3','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(dest)]
        with subprocess.Popen(args,stdin=subprocess.PIPE) as encoder:
            for i in range(len(SHOTS)):
                bg=landscape(i)
                for f in range(FPS*SHOT): encoder.stdin.write(frame(bg,i,f/FPS).tobytes())
            encoder.stdin.close()
            if encoder.wait(): raise RuntimeError('Video encoding failed')
        print(dest)

if __name__=='__main__': render()
