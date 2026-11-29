"""Speaker-anchored vector balloons. Coordinates are final page pixels.

Bodies, mouth/face anchors, optional routing waypoints and protected hand/face
rectangles are authored from the inspected art. No semantic left/right preset
is accepted as a substitute for the actual speaker position.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

def distance(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
def unit(v):
    n=math.hypot(*v)
    return [v[0]/n,v[1]/n] if n else [1.,0.]
def inside(p,r,pad=0):
    x,y,w,h=r
    return x-pad<p[0]<x+w+pad and y-pad<p[1]<y+h+pad
def _rounded(points,radius=14):
    out=[points[0]]
    for i in range(1,len(points)-1):
        a,b,c=points[i-1:i+2]
        r=min(radius,distance(a,b)/3,distance(b,c)/3)
        u=unit([a[0]-b[0],a[1]-b[1]]);v=unit([c[0]-b[0],c[1]-b[1]])
        p=[b[0]+u[0]*r,b[1]+u[1]*r];q=[b[0]+v[0]*r,b[1]+v[1]*r]
        prev=out[-1]
        for j in range(1,max(2,int(distance(prev,p)/5))+1):
            t=j/max(2,int(distance(prev,p)/5));out.append([prev[0]+(p[0]-prev[0])*t,prev[1]+(p[1]-prev[1])*t])
        for j in range(1,13):
            t=j/12;s=1-t
            out.append([s*s*p[0]+2*s*t*b[0]+t*t*q[0],s*s*p[1]+2*s*t*b[1]+t*t*q[1]])
    prev=out[-1];last=points[-1];count=max(2,int(distance(prev,last)/4))
    for j in range(1,count+1):
        t=j/count;out.append([prev[0]+(last[0]-prev[0])*t,prev[1]+(last[1]-prev[1])*t])
    return out

def plan_balloon(body,mouth,face=None,via=None,obstacles=None,gap=16):
    x,y,w,h=map(float,body);cx=x+w/2;cy=y+h/2;rx=w/2-2;ry=h/2-2
    protected=list(obstacles or [])
    if mouth is None:
        outline=[[cx+rx*math.cos(i*math.tau/240),cy+ry*math.sin(i*math.tau/240)] for i in range(241)]
        outline[-1]=outline[0]
        return dict(body=body,mouth=None,tip=None,terminal_direction=None,outline=outline,tail=[],collisions=[])
    mx,my=map(float,mouth)
    if face:protected.append(face)
    preferred=math.atan2((my-cy)/ry,(mx-cx)/rx)
    solution=None
    # Short tails indicate direction; they do not travel all the way to a face.
    # Search alternative attachment angles when a raised hand blocks the direct one.
    for offset in (0,-15,15,-30,30,-45,45,-60,60,-75,75):
        theta=preferred+math.radians(offset);delta=min(.14,12/min(rx,ry))
        arc=[[cx+rx*math.cos(theta+delta+(math.tau-2*delta)*i/240),cy+ry*math.sin(theta+delta+(math.tau-2*delta)*i/240)] for i in range(241)]
        a,b=arc[0],arc[-1];root=[(a[0]+b[0])/2,(a[1]+b[1])/2]
        heading=unit([mx-root[0],my-root[1]])
        length=min(88.,distance(root,[mx,my])-gap)
        # Stop before the speaker face rather than crossing eyes to reach lips.
        for t in range(1,max(2,math.ceil(max(0,length))+1)):
            q=[root[0]+heading[0]*t,root[1]+heading[1]*t]
            if any(inside(q,r,3) for r in protected):length=min(length,t-12);break
        if length<10:continue
        tip=[root[0]+heading[0]*length,root[1]+heading[1]*length]
        outward=unit([(root[0]-cx)/(rx*rx),(root[1]-cy)/(ry*ry)])
        c1=[root[0]+outward[0]*length*.38,root[1]+outward[1]*length*.38]
        c2=[tip[0]-heading[0]*length*.28,tip[1]-heading[1]*length*.28]
        center=[]
        for i in range(61):
            t=i/60;s=1-t
            center.append([s**3*root[0]+3*s*s*t*c1[0]+3*s*t*t*c2[0]+t**3*tip[0],s**3*root[1]+3*s*s*t*c1[1]+3*s*t*t*c2[1]+t**3*tip[1]])
        if any(inside(p,r,3) for p in center for r in protected):continue
        solution=(arc,a,b,root,heading,tip,center)
        break
    if solution is None:raise ValueError('No short unobstructed tail route: move the balloon body away from protected art.')
    arc,a,b,root,heading,tip,center=solution
    accum=[0.]
    for p,q in zip(center,center[1:]):accum.append(accum[-1]+distance(p,q))
    total=accum[-1];bw=distance(a,b)/2
    tangent=unit([center[1][0]-center[0][0],center[1][1]-center[0][1]])
    normal=[-tangent[1],tangent[0]]
    sign=1 if normal[0]*(b[0]-root[0])+normal[1]*(b[1]-root[1])>=0 else -1
    sideb=[];sidea=[]
    for i,p in enumerate(center):
        prev=center[max(0,i-1)];nxt=center[min(len(center)-1,i+1)]
        t=unit([nxt[0]-prev[0],nxt[1]-prev[1]]);n=[-t[1]*sign,t[0]*sign]
        radius=bw*max(0,1-accum[i]/total)**.82
        sideb.append([p[0]+n[0]*radius,p[1]+n[1]*radius]);sidea.append([p[0]-n[0]*radius,p[1]-n[1]*radius])
    sideb[0]=b;sidea[0]=a;sideb[-1]=tip;sidea[-1]=tip
    outline=arc+sideb[1:]+list(reversed(sidea[:-1]));outline.append(outline[0])
    collisions=[]
    for j,r in enumerate(protected):
        if any(inside(p,r) for p in sidea+sideb+center):collisions.append({'obstacle':j,'box':r})
    return dict(body=body,mouth=mouth,face=face,tip=tip,terminal_direction=heading,outline=outline,tail=center,collisions=collisions,tail_length=total)

def render_balloon(name,body,mouth=None,face=None,via=None,obstacles=None,out_dir='.',gap=16):
    g=plan_balloon(body,mouth,face,via,obstacles,gap)
    if g['collisions']:raise ValueError(f'Balloon tail crosses protected art: {g["collisions"]}')
    pts=g['outline'];pad=4
    x0=math.floor(min(p[0] for p in pts))-pad;y0=math.floor(min(p[1] for p in pts))-pad
    x1=math.ceil(max(p[0] for p in pts))+pad;y1=math.ceil(max(p[1] for p in pts))+pad
    W=x1-x0;H=y1-y0;scale=3
    im=Image.new('RGBA',(W*scale,H*scale),(0,0,0,0));d=ImageDraw.Draw(im)
    p=[(round((px-x0)*scale),round((py-y0)*scale)) for px,py in pts]
    d.polygon(p,fill='white');d.line(p,fill='#14202A',width=round(2.2*scale),joint='curve')
    folder=Path(out_dir);folder.mkdir(exist_ok=True,parents=True)
    path=folder/f'{name}.png';im.resize((W,H),Image.Resampling.LANCZOS).save(path)
    commands='M '+' L '.join(f'{px-x0:.2f} {py-y0:.2f}' for px,py in pts)+' Z'
    (folder/f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><path d="{commands}" fill="white" stroke="#14202A" stroke-width="2.2" stroke-linejoin="round"/></svg>',encoding='utf-8')
    g['asset_box']=[x0,y0,W,H];g['path']=str(path)
    return g
