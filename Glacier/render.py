"""Orthographic alpine relief and explanatory graphics for the Blood time series."""
from pathlib import Path
import os,math,sys,shutil,subprocess,random,functools
import numpy as np
from PIL import Image,ImageDraw,ImageFont
os.chdir(Path(__file__).resolve().parent)
D=np.loadtxt('glacier.csv',delimiter=',',skiprows=1)
assert D.shape==(1440,16)
W,H=860,592
rng=np.random.default_rng(192)
R=random.Random(153)
pi=math.pi
def noise(h,w,scale):
    a=rng.normal(size=(max(2,int(h/scale)),max(2,int(w/scale)))).astype('f')
    return np.array(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def fbm(h,w):
    return sum(noise(h,w,k)*k**.78 for k in [2,4,8,16,32,64,128])
def img(a):return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def cx(z):return 401+.19*z+26*(math.sin(z/61) if np.isscalar(z) else np.sin(z/61))
def width(z):return 118+.12*z+(10*math.cos(z/34)+56*math.exp(-((z-27)/59)**2) if np.isscalar(z) else 10*np.cos(z/34)+56*np.exp(-((z-27)/59)**2))
def ground(z):return 158+z*.975
def side(z,u):return cx(z)+width(z)*u
def toe(L,u):return L-40*(1-math.sqrt(max(0,1-u*u)))
def scene():
    # Project a procedurally eroded height field along increasing valley distance.
    # The nearest sample wins occlusion, including the mountain skyline.
    h=2160
    yy,xx=np.indices((h,W),dtype='f')
    d=yy*.4-95
    z=(d-158)/.975
    dist=np.abs((xx-cx(z))/width(z))
    f=fbm(h,W)
    n=fbm(h,W)
    ridges=abs(n*.025+np.sin(xx*.035+yy*.008)*.4)
    apron=np.clip((dist-.94)/1.0,0,1)**1.25
    back=np.clip((193-d)/90,0,1)
    strength=np.maximum(back,apron)
    relief=(strength*(81+.52*f+16*ridges)+back*23+np.clip(dist-1,0,1)*24)
    relief*=np.clip((d+95)/155,0,1)*np.clip((765-d)/190,0,1)
    relief+=np.clip((dist-.85)*5,0,1)*(noise(h,W,8)*2+noise(h,W,3)*1.5)
    relief+=np.clip((d-170)/120,0,1)*(f*.048+noise(h,W,4)*1.25)
    y=d-relief
    dy,dx=np.gradient(relief)
    slope=np.sqrt(dx*dx+(dy/.4)**2)
    light=np.clip((1.8-dx*.85+dy*.4)/np.sqrt(3+slope**2*.45),-.4,1)
    grain=noise(h,W,2)*9
    shade=light*51+grain
    rock=np.array([91,91,94])+shade[...,None]+np.clip(d/600,0,1)[...,None]*[28,14,-7]
    snow=np.array([190,211,227])+(light*47+grain*.35)[...,None]
    # Inverse projection: nearest world sample above each image row.
    depth=np.maximum.accumulate((-y)[::-1],axis=0)
    ix=np.empty((H,W),int)
    for x in range(W): ix[:,x]=np.maximum(0,h-1-np.searchsorted(depth[:,x],-np.arange(H)))
    col=np.arange(W)
    sky=np.linspace([76,136,175],[220,235,239],180)
    full=[]
    for winter in [0,1]:
        amount=np.clip((relief-.27*d+6-15*slope+f*.36+114*winter)/16,0,1)
        amount=np.maximum(amount,np.clip((182-d)/32,0,1)*np.clip((8-slope)/5,0,1))
        a=rock*(1-amount[...,None])+snow*amount[...,None]
        haze=np.clip((280-d)/480,0,.5)
        a=a*(1-haze[...,None])+haze[...,None]*[170,200,220]
        a=a[ix,col]
        # Jagged skyline, atmospheric perspective and sunlit mountain faces.
        xs=np.arange(W)
        horizon=np.interp(xs,[0,88,125,162,210,274,347,399,465,493,542,595,671,707,752,789,860],[75,39,62,52,84,42,86,64,101,80,52,86,28,54,42,73,50])
        horizon+=noise(2,W,9)[0]*4+noise(2,W,3)[0]*1.7
        rows,cols=np.indices((H,W))
        depth2=rows-horizon
        skycolor=sky[np.minimum(rows,179)]
        skycolor=skycolor+noise(H,W,48)[:,:,None]*4
        far=82+noise(2,W,65)[0]*18+noise(2,W,14)[0]*5
        skycolor[rows>far]=[159,191,213]
        face=noise(190,W,22)*13+noise(190,W,6)*6
        for j in range(190):
            slope1=np.interp(xs-j*.36,xs,horizon)-np.interp(xs+11-j*.36,xs,horizon)
            colr=np.clip(165+5*slope1+face[j],60,238)
            mountain=colr[:,None]+[0,17,33]
            snowcap=(depth2[j]<35+face[j]*.72+winter*26)&(slope1>-5)
            mountain[snowcap]=np.minimum(255,mountain[snowcap]+46)
            blend=np.clip((depth2[j]-16)/52,0,1)[:,None]
            a[j]=a[j]*blend+mountain*(1-blend)
        a[depth2<0]=skycolor[depth2<0]
        full.append(img(a))
    return full
@functools.lru_cache(None)
def font(sz,b=True):return ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',sz)
white='#f3f8fb';mint='#68e4d3';amber='#ffbd70';gray='#a4bccb';navy='#102434'
def txt(p,x,y,s,size,color=white,b=True,anchor='la'):
    p.text((x,y),s,font=font(size,b),fill=color,anchor=anchor)
def ln(p,a,b,color,w=2):p.line((a,b),fill=color,width=w)
def dot(p,x,y,r,c):p.ellipse((x-r,y-r,x+r,y+r),fill=c)
def tag(p,x,y,t,pt,color=white):
    w=font(15).getlength(t)+22
    ln(p,(x+w/2,y+15),pt,color,2);dot(p,*pt,4,color)
    p.rounded_rectangle((x,y,x+w,y+31),6,fill='#122a3c')
    txt(p,x+11,y+5,t,15,color)
def arrow(p,x,y,X,Y,col,w=3):
    a=math.atan2(Y-y,X-x)
    ln(p,(x,y),(X,Y),col,w)
    p.polygon([(X,Y)]+[(X-10*math.cos(a+t),Y-10*math.sin(a+t)) for t in [-.52,.52]],fill=col)
def rock(p,x,y,r,j):
    p.polygon([(x-r,y),(x,y-r*.89),(x+r,y),(x+.44*r,y+.6*r),(x-r,y+.45*r)],fill=['#594737','#745844','#433e3c','#89684b'][j%4])
    ln(p,(x-r*.6,y-.2*r),(x,y-.82*r),'#c39e78',1)
def ridge(p,L,g,k):
    if not L:return
    pts=[(side(L-40,math.sin(a))*1.,ground(L)+7-40*(1-math.cos(a))) for a in np.linspace(-pi/2,pi/2,75)]
    for c,dy,w in [('#59463b',5,17),('#a27a54',0,14),('#d9ac74',-4,5)]:
        p.line([(x,y+dy*g) for x,y in pts],fill=c,width=max(1,int(w*g)),joint='curve')
    for j,(u,a,b,r) in enumerate(rubble[k][:int(670*g)]):
        x=side(L-40,u)+a*g;y=ground(toe(L,u))+8+b*g
        rock(p,x,y,r*(.4+.6*g),j)
def glacier(im,L,snow,flow,V,t):
    # Project the changing ice upper surface and front onto the valley.
    p=ImageDraw.Draw(im)
    thickness=(V/(L*96*12))**.82
    def pt(z,u):
        x=side(z,u)
        lift=thickness*(12+14*max(0,1-u*u))*(.7+.3*min(z/60,1))
        return x,ground(z)-lift
    us=np.linspace(-1,1,81)
    edge=[pt(toe(L,u),u) for u in us]
    base=[(x,ground(toe(L,u))+2+2*math.sin(x*.28)) for (x,y),u in zip(edge,us)]
    for i in range(80):
        p.polygon([edge[i],edge[i+1],base[i+1],base[i]],fill=(49+int(28*math.cos(i)),131+i%6*6,167+i%4*7))
    boundary=[pt(z,-1) for z in range(0,int(L-40))]+edge+[pt(z,1) for z in reversed(range(0,int(L-40)))]
    mask=Image.new('L',(W,H));ImageDraw.Draw(mask).polygon(boundary,fill=255)
    mask.paste(fade,(0,0),mask.crop((0,0,W,194)))
    im.paste(icecolors[round(snow*16)],(0,0),mask)
    # Strain features and longitudinal flow lines use material coordinates.
    for u in (-.90,-.84,.84,.90):
        a=toe(L,u)
        path=[pt(z,u+.007*math.sin(z*.12+u)) for z in range(55,int(a),8)]
        p.line(path,fill='#d4eaf2',width=1) if abs(u)>.73 and snow<.35 else None
    for j,(u,z0,r) in enumerate(cracks):
        z=(z0+flow*(1-.36*u*u))%420
        if z<38 or z>toe(L,u)-11:continue
        x,y=pt(z,u)
        frac=(1-snow)*min(1,z/180)
        if frac<.09:continue
        tone=tuple(int(a+(b-a)*frac) for a,b in zip((224,237,244),(54,129,160)))
        p.line([(x-r,y-2),(x-r*.3,y+1),(x,y),(x+r*.45,y+3),(x+r,y+1)],fill=tone,width=2)
        ln(p,(x-r*.3,y+2),(x,y+1),'#e4faff',1)
    for sign in (-1,1):
        # Older lateral ridges remain along the deglaciated trough.
        for j,(z,u,r) in enumerate(levees):
            x=side(z,sign*u)
            y=ground(z)-(13*thickness if z<toe(L,1) else 0)
            rock(p,x,y,r,j)
        for j,(q,u,r) in enumerate(tracers):
            z=(q+flow*(1-.34*u*u))%390
            if z>=toe(L,u):continue
            x,y=pt(z,sign*u)
            rock(p,x,y,r,j)
        for j in range(6):
            z=45+36*j
            if z>L-48:continue
            phase=(t*.56+j*.41+.21*sign)%1
            if phase>.56:continue
            f=phase/.56
            x,y=pt(z,sign*.95)
            rock(p,x+sign*72*(1-f),y-86*(1-f*f)-8*abs(math.sin(f*10)),5,j)
    for u in [-.43,0,.43]:
        z=83+(t*18)%52
        x,y=pt(z,u);X,Y=pt(z+34*(1-.7*u*u),u)
        arrow(p,x,y,X,Y,'#116382',4)
    return pt
def setup():
    global fade,bases,rubble,levees,tracers,cracks,flakes,icecolors
    bases=scene()
    fade=Image.fromarray(np.clip((np.indices((194,W))[0]-139+noise(194,W,22)*5)*5,0,255).astype('uint8'))
    rubble=[[(R.uniform(-1,1),R.gauss(0,3),R.gauss(0,6),R.uniform(.8,4.6)) for j in range(670)] for i in range(3)]
    levees=[(R.uniform(45,320),R.uniform(.98,1.074),R.uniform(1.0,4.3)) for _ in range(480)]
    tracers=[(R.uniform(0,390),R.uniform(.76,.98),R.uniform(1,4)) for _ in range(170)]
    cracks=[(R.uniform(-.71,.71),R.uniform(0,420),R.uniform(4,16)) for _ in range(98)]
    flakes=[(R.randrange(W),R.randrange(H),R.uniform(48,103)) for _ in range(340)]
    y,x=np.indices((H,W));z=(y-134)/.975
    u=(x-cx(z))/width(z)
    grain=fbm(H,W)*.24+noise(H,W,4)*3
    flowtex=noise(H,W,3)
    stripe=np.array(Image.fromarray(noise(15,430,2)).resize((W,H)))
    field=grain+stripe*6-25*u**2+10*u
    icecolors=[]
    for a in range(17):
        mix=np.clip((y-221-305*a/16+grain*1.6)/90,0,1)
        icecolors.append(img(np.array([238,248,252])+field[:,:,None]-mix[:,:,None]*[111,47,24]))
def panel(im,row,t,st):
    p=ImageDraw.Draw(im)
    frame,year,ph,V,L,net,snow,melt,ela,flow,*_=row
    accent=amber if st%2 else mint
    p.rectangle((860,0,1280,720),fill=navy)
    txt(p,892,26,'VALLEY GLACIER     /     0'+str(st+1)+'   OF   05',15,accent)
    txt(p,890,58,['Steady state I','First retreat','Steady state II','Second retreat','Steady state III'][st],32)
    for j in range(5):
        x=893+j*73
        p.rectangle((x,111,x+64,116),fill='#354b59')
        if j<=st:p.rectangle((x,111,x+64*min(1,t/12-j),116),fill=amber if j%2 else mint)
    txt(p,892,142,f'YEAR {int(year):02}    /    '+('WINTER' if ph<.55 else 'SUMMER'),17)
    txt(p,892,181,'Glacier length',17,gray,False)
    txt(p,1244,174,f'{L:.0f} m',24,white,True,'ra')
    txt(p,892,217,'Annual balance',17,gray,False)
    txt(p,1244,217,('0.00' if net==0 else f'{net:.2f}')+' m w.e.',18,accent,True,'ra')
    txt(p,892,254,'Stored mass  /  relative to start',15,gray,False)
    txt(p,1244,250,f'{100*V/D[0,3]:.0f}%',20,white,True,'ra')
    p.rounded_rectangle((892,284,1244,296),6,'#395262')
    p.rounded_rectangle((892,284,892+352*(V/D[0,3])/1.1,296),6,'#86cbe4')
    ln(p,(1212,280),(1212,300),white)
    txt(p,892,339,'ICE IN MOTION',15,mint)
    txt(p,892,369,'Longitudinal section',17,white,False)
    def bed(x):return 439+x*.30+4*math.sin(x*.025)
    end=332*L/360
    def surf(x):return bed(x)-(40*(V/D[0,3])**.36)*max(0,1-(x/end)**6)**.5
    p.polygon([(894+x,bed(x)) for x in range(350)]+[(1243,552),(894,552)],fill='#896e54')
    pts=[(894+x,surf(x)) for x in range(int(end)+1)]
    p.polygon(pts+[(894+x,bed(x)) for x in reversed(range(int(end)+1))],fill='#78c3db')
    p.line(pts,fill='#ecfcff',width=3)
    p.line(pts[:int(332*ela)],fill='white',width=5+int(snow*6))
    a=27+flow%41
    for f in [.18,.55,.91]:
        x=a+20*(1-f)
        X=x+51-30*f
        arrow(p,894+x,surf(x)*(1-f)+bed(x)*f,894+X,surf(X)*(1-f)+bed(X)*f,'#0b4d64',2)
    txt(p,892,566,'Deformation + basal sliding',16,gray,False)
    p.rectangle((0,592,1280,720),fill='#081b28')
    title,cap=scripts[min(14,int(t/4))]
    txt(p,34,609,title,26,accent)
    txt(p,34,649,cap,19,white,False)
    txt(p,34,691,'IDEALIZED MODEL    /    4 seconds = 1 year    /    m w.e. = meters of water equivalent    /    relief and debris exaggerated',14,gray,False)
def frame(i):
    r=D[i];_,year,ph,V,L,net,snow,melt,ela,flow,*_=r
    t=i/24;st=i//288
    im=Image.blend(*bases,float(snow*.84))
    p=ImageDraw.Draw(im)
    for j in range(3):
        ridge(p,r[13+j],r[10+j],j)
    if melt>.05:
        for j in [-1,0,1]:
            path=[(cx(z)+17*math.sin(z*.082+j)+j*(z-L)*.24+3*math.sin(z*.39+t*4),ground(z)) for z in np.arange(L-6,455,2)]
            p.line(path,fill='#407f99',width=2+int(melt*5))
            p.line(path,fill='#b5eff8',width=1+int(melt*2))
    pt=glacier(im,L,snow,flow,V,t)
    if ph<.55:
        for j,(x,y,v) in enumerate(flakes):
            dot(p,(x+t*19+10*math.sin(t*2+j))%W,(y+v*t)%H,1+int(v>89),'#f4fbff')
    if t<4:tag(p,32,77,'Accumulation area',pt(38,-.4))
    elif t<8:tag(p,44,326,'Melting tongue',pt(296,-.55))
    elif t<12 or 24<t<28:
        for s in [-1,1]:tag(p,28 if s<0 else 656,212,'Lateral moraine',pt(170,s))
    if 12<=t<24 or 36<=t<48:tag(p,35,316,'Downhill ice flow',pt(115,-.42))
    for j in range(3):
        if t<[8,29,50][j]:continue
        l=r[13+j]
        tag(p,585 if j!=1 else 42, int(ground(l)+16),['Terminal moraine','Recessional moraine 1','Recessional moraine 2'][j],(side(l-40,.61 if j!=1 else -.6),ground(l)-1),amber)
    p.rounded_rectangle((22,20,258,57),8,fill='#102434')
    txt(p,36,28,'UP-VALLEY VIEW   ↑',18)
    out=Image.new('RGB',(1280,720));out.paste(im);panel(out,r,t,st)
    return out
scripts=[
('Winter builds the glacier','Snow accumulates high in the valley. Buried snow compacts into firn and eventually becomes ice.'),
('Summer exposes the tongue','Melt removes snow and ice low on the glacier. Over a full year, snowfall replaces the mass lost.'),
('A stationary front still delivers rock','Rockfalls feed both margins. Debris carried on, in and beneath the ice builds a terminal moraine.'),
('Warming tips the balance','More ice melts than winter snowfall replaces. The glacier loses mass even though snow still falls.'),
('The front retreats while ice flows downhill','Ice deforms under gravity and slides over its wet bed. Melting now removes ice faster than it arrives.'),
('The first ridge stays behind','The shrinking tongue exposes sediment. Summer meltwater crosses the newly ice-free valley floor.'),
('A shorter glacier finds balance','Less ice remains at low elevations. Annual gains and losses balance again at a higher margin.'),
('Debris travels along both sides','Loose rock drops from the valley walls. Some rides the ice downhill and some remains along the margins.'),
('A second ridge rises','At this stillstand, debris accumulates at the new front. This smaller end ridge is a recessional moraine.'),
('Another warming step','Summer losses increase again. Snow temporarily adds mass each winter, but the yearly budget is negative.'),
('Thinner ice moves more slowly here','The model slows the flow as the glacier shrinks. Ice near the surface moves faster than ice near the bed.'),
('Two ridges mark former fronts','The old ridges remain downvalley. A real stream may cut through them and redistribute the sediment.'),
('The third steady state','The glacier now occupies a smaller, higher part of the valley. Its annual mass balance returns to zero.'),
('Another recessional moraine grows','Debris accumulates along the latest stable margin while ice continues moving through the glacier.'),
('Three ridges record two retreats','The outer ridge marks the greatest extent shown. The two inner ridges mark later pauses in retreat.')]
if __name__=='__main__':
    setup()
    if '--check' in sys.argv:
        for i in [43,268,462,798,1100,1422]:frame(i).save(f'check{i}.png')
    else:
        exe=shutil.which('ffmpeg')
        if not exe:
            import imageio_ffmpeg
            exe=imageio_ffmpeg.get_ffmpeg_exe()
        proc=subprocess.Popen([exe,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-framerate','24','-i','-','-c:v','libx264','-threads','4','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart','Glacier.mp4'],stdin=subprocess.PIPE)
        for i in range(len(D)):
            proc.stdin.write(frame(i).tobytes())
            if i%96==0:print('Year',i//96+1,flush=True)
        proc.stdin.close()
        if proc.wait():raise SystemExit('Video export failed')
