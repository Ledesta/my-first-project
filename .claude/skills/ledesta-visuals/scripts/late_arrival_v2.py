# OUR GUY opening "The Late Arrival" - cut-out animation timed to Happy Bridge beats.
import math, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import os
D = os.environ.get('LEDESTA_WORK', '/tmp/ledesta-work').rstrip('/') + '/'
W,H,FPS,DUR=1920,1080,30,17.1
STAGE=(251,249,243); GROUND=960; S=1.12          # pose scale
BEATS=[0.74,1.28,1.76,2.28,2.79,3.27,3.76,4.27,4.78,5.27,5.76,6.27,6.78,7.27,7.76,8.27]
L=lambda n: Image.open(D+f'cut/{n}.png').convert('RGBA')
P={k:L(k) for k in ['P1','P2','P3','P4','P5','P6','P6bare','sandal','P7','P8','P9','P10']}
for k in P:
    sc=S if k!='sandal' else 1.0
    P[k]=P[k].resize((int(P[k].width*sc),int(P[k].height*sc)),Image.LANCZOS)
SAND_W=150
P['sandal']=P['sandal'].resize((SAND_W,int(P['sandal'].height*SAND_W/P['sandal'].width)),Image.LANCZOS)
bg=Image.new('RGBA',(W,H),STAGE+(255,))
# faint paper vignette (no drawn objects)
v=Image.new('L',(W,H),0); dv=ImageDraw.Draw(v); dv.ellipse((-300,-250,W+300,H+250),fill=255)
v=v.filter(ImageFilter.GaussianBlur(180)); shade=Image.new('RGBA',(W,H),(225,220,208,255)); bg=Image.composite(bg,shade,v)
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def place(fr,img,cx,bottom,rot=0,sx=1,sy=1,pivot='bottom'):
    im=img
    if sx!=1 or sy!=1: im=im.resize((max(1,int(im.width*sx)),max(1,int(im.height*sy))),Image.LANCZOS)
    if rot: 
        # rotate around bottom-centre
        pad=Image.new('RGBA',(im.width,im.height*2),(0,0,0,0)); pad.alpha_composite(im,(0,0))
        pad=pad.rotate(rot,resample=Image.BICUBIC,center=(im.width/2,im.height)); 
        fr.alpha_composite(pad,(int(cx-pad.width/2),int(bottom-im.height))); return
    fr.alpha_composite(im,(int(cx-im.width/2),int(bottom-im.height)))
def shadow(fr,cx,w,alpha=40):
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(sh)
    d.ellipse((cx-w/2,GROUND-14,cx+w/2,GROUND+14),fill=(90,80,60,alpha)); sh=sh.filter(ImageFilter.GaussianBlur(9)); fr.alpha_composite(sh)
def hop(t,b0,b1,h): # parabola hop between beats
    u=(t-b0)/(b1-b0); return -4*h*u*(1-u) if 0<=u<=1 else 0
BEATS2=[0.74,1.28,1.76,2.28,2.79,3.27,3.76,4.27,4.78,5.27,5.76,6.27,6.78,7.27,7.76,8.27,8.78,9.26,9.75,10.29,10.77,11.28,11.75,12.28,12.77,13.28,13.77,14.28,14.77,15.28,15.77,16.28]
SANDX=1000
P['P1m']=P['P1'].transpose(Image.FLIP_LEFT_RIGHT)
def sandal_at(fr,x,y,r=0):
    sd=P['sandal'].rotate(r,resample=Image.BICUBIC,expand=True)
    fr.alpha_composite(sd,(int(x-sd.width/2),int(y-sd.height/2)))
def hops(t,t0,t1,beats,h):
    pts=[t0]+[b for b in beats if t0<b<t1]+[t1]
    for a,b in zip(pts,pts[1:]):
        if a<=t<b: u=(t-a)/(b-a); return -4*h*u*(1-u), 6*math.sin(u*math.pi)
    return 0,0
def frame(t):
    fr=bg.copy(); B=BEATS2
    GY=GROUND-28
    # ===== PHRASE 1 =====
    # 0.74-1.76 sandal arcs in, lands with a thump on the strong beat 1.76
    if 0.74<=t<5.27:
        if t<1.76:
            u=(t-0.74)/1.02; x=-150+(SANDX+150)*u; y=GY-420*4*u*(1-u); r=-720*u
        elif t<2.0:
            u=(t-1.76)/0.24; x=SANDX; y=GY-35*4*u*(1-u); r=0
        else: x,y,r=SANDX,GY,0
        shadow(fr,x,140,30); sandal_at(fr,x,y,r)
    # 1.76-3.76 he hops in from the left... and overshoots the sandal
    if 1.76<=t<3.76:
        u=(t-1.76)/2.0; cx=-450+(1500+450)*u
        dy,rot=hops(t,1.76,3.76,BEATS2,75)
        shadow(fr,cx,260); place(fr,P['P1'],cx,GROUND+8+dy,rot=rot)
    # 3.76 accent: P7 hard skid - slides on, dust, looks back at the sandal he ran past
    elif 3.76<=t<4.27:
        u=min((t-3.76)/0.35,1); x=1450+90*(1-(1-u)**3)
        shadow(fr,x,300); place(fr,P['P7'],x,GROUND+8,rot=-2*(1-u))
    # 4.27-5.27 hops BACK (mirrored) to the sandal
    elif 4.27<=t<5.27:
        u=(t-4.27)/1.0; cx=1540+(SANDX-1540)*ease(u)
        dy,rot=hops(t,4.27,5.27,BEATS2,60)
        shadow(fr,cx,260); place(fr,P['P1m'],cx,GROUND+8+dy,rot=-rot)
    # 5.27-5.76 P8 wobbles on one leg, tugging the sandal on
    elif 5.27<=t<5.76:
        w=4*math.sin((t-5.27)*2*math.pi/0.32); hopy=-14*abs(math.sin((t-5.27)*2*math.pi/0.48))
        shadow(fr,SANDX,200); place(fr,P['P8'],SANDX+w*3,GROUND+8+hopy,rot=w)
    # 5.76-7.76 sandal on, doubled over panting (breath in the silence at 7.27)
    elif 5.76<=t<7.76:
        k=math.sin((t-5.76)*2*math.pi/0.5)
        amp=0.025 if t<7.27 else 0.005
        shadow(fr,SANDX,280); place(fr,P['P2'],SANDX,GROUND+8,sx=1+amp*0.6*k,sy=1-amp*k)
    # ===== PHRASE 2 =====
    # 7.76 downbeat: out comes the stopwatch; shakes on 8.27, 8.78; listens; shakes hard 9.75
    elif 7.76<=t<11.28:
        cx=960 if t>7.95 else SANDX+(960-SANDX)*ease((t-7.76)/0.19)
        jit=rot=0
        img='P3'
        for b,s in ((8.27,10),(8.78,10),(9.75,18),(10.03,18)):
            if b<=t<b+0.24: jit=s*math.sin((t-b)*90); rot=s/5*math.sin((t-b)*70); img='P9'
        lean=-3 if (9.26<=t<9.75 or 10.4<=t<11.28) and img=='P3' else 0   # leans in to listen
        shadow(fr,cx,250); place(fr,P[img],cx+jit,GROUND+8,rot=rot+lean)
    # 11.28 double take: flash of surprise, back to the watch, then BIG surprise on 11.75
    elif 11.28<=t<12.77:
        if t<11.40: img,pop,dy='P4',1.0,0
        elif t<11.75: img,pop,dy='P3',1.0,0
        else:
            img='P4'; u=(t-11.75); pop=1+0.08*math.sin(min(u/0.18,1)*math.pi); dy=-55*math.sin(min(u/0.32,1)*math.pi)
        trem=3*math.sin(t*60) if t>12.05 else 0
        shadow(fr,960,250); place(fr,P[img],960+trem,GROUND+8+dy,sx=pop,sy=pop)
    # 12.77-13.77 sheepish shrug, bouncing on 12.77 and 13.28
    elif 12.77<=t<13.77:
        b=0
        for s in (12.77,13.28):
            if s<=t<s+0.25: b=math.sin((t-s)/0.25*math.pi)
        shadow(fr,960,260); place(fr,P['P5'],960,GROUND+8,sx=1+0.015*b,sy=1+0.035*b)
    # 13.77-14.77 swings down into the grand bow, landing on 14.77; holds through the silence at 15.28
    # 15.77 the big downbeat: the sandal shoots off. He stays frozen in his bow.
    elif t>=13.77:
        if t<14.77: u=ease((t-13.77)/1.0); rot=16*(1-u); img='P6'
        else: rot=0; img='P6' if t<15.77 else ('P6bare' if t<16.15 else 'P10')
        settle=-6*math.sin(min((t-14.77)/0.2,1)*math.pi) if 14.77<=t<14.97 else 0
        cx=960; shadow(fr,cx,330); place(fr,P[img],cx,GROUND+8+settle,rot=rot)
        if t>=15.77:
            u=(t-15.77)/0.6
            fx=cx+P['P6'].width*0.42; fy=GROUND-30
            x=fx+1000*u; y=fy-600*u+520*u*u; r=-900*u
            if x<W+200: sandal_at(fr,x,y,r)

    # final soft fade
    if t>DUR-0.5:
        a=int(255*ease((t-(DUR-0.5))/0.5)); fr.alpha_composite(Image.new('RGBA',(W,H),STAGE+(a,)))
    return fr.convert('RGB')

if __name__=='__main__':
    out=sys.argv[1]; only=sys.argv[2:] 
    if only:
        for s in only: frame(float(s)).save(D+f'anim/still_{s}.png')
        sys.exit()
    n=int(DUR*FPS)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-ss','0','-t',str(DUR),'-i',D+'audio/happy-bridge.mp3',
        '-af',f'afade=t=out:st={DUR-0.45}:d=0.45','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','medium',
        '-c:a','aac','-b:a','192k','-shortest',out],stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait(); print('done',out)
