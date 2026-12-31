"""Render oblique terrain illustrations without interpolating unobserved ice positions."""
import json,csv,math,functools,sys,os,subprocess,shutil
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw,ImageEnhance,ImageChops
import numpy as np
os.chdir(Path(__file__).resolve().parent)
data={}
for row in csv.DictReader(open('results.csv')):
    data.setdefault(row.pop('glacier'),[]).append({k:float(v) for k,v in row.items()})
years=['1966','1998','2005','2015*']
white='#f0f7fa';light='#b3c9d3';ice='#86eee8';gold='#ffc676';navy='#0b1c28';gray='#244051'
fps=24
@functools.lru_cache(None)
def font(z,b):return ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',z)
def text(p,x,y,s,z=18,col=white,b=True,anchor='la'):
    p.text((x,y),s,font=font(z,b),fill=col,anchor=anchor)
def line(p,x,y,u,v,col,w=2):p.line([(x,y),(u,v)],fill=col,width=w)
def circle(p,x,y,r,col):p.ellipse((x-r,y-r,x+r,y+r),fill=col)
W,H=860,592
def pixels(a): return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def grain(rng,w,h,n):
    return np.array(Image.fromarray(rng.normal(size=(max(2,h//n),max(2,w//n))).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
def silhouette(rng):
    # Distant painted scenery beyond the DEM, never used for measurements.
    y,x=np.indices((H,W))
    sky=np.array([58,133,178])+np.clip(y/196,0,1)[:,:,None]*[176,104,59]
    for i in range(3):
        ridge=np.interp(x[0],np.arange(0,W+95,95),rng.uniform(18,104,len(np.arange(0,W+95,95))))+i*38
        for n in (45,15,5,2):ridge+=grain(rng,W,4,n)[0]*n**.72
        above=y-ridge
        lr=np.roll(ridge,9)-np.roll(ridge,-9)
        shade=np.clip(lr*1.6,-31,31)
        a=np.array([158,186,205])-i*24+shade[:,None]
        sky=np.where((above>=0)[:,:,None],a,sky)
        cap=(above>=0)&(above<27+shade*.6+grain(rng,W,H,15)*9)
        sky[cap]=np.clip((sky[cap]+[105,96,76]),0,251)
    return sky

def surface(k):
    obj=json.load(open('data/'+k+'.json'))
    xmin,ymin,xmax,ymax=obj['bounds'];L=xmax-xmin
    z=np.asarray(Image.open('terrain/'+k+'.tif')).astype('f')
    assert z.shape==(480,480) and np.isfinite(z).all()
    # Look uphill, with the transect angled slightly across the stage.
    axis=np.subtract(obj['b'],obj['a']);axis/=np.linalg.norm(axis)
    theta=math.atan2(axis[1],axis[0])+.29
    dx,dy=np.cos(theta),np.sin(theta)
    side=np.array([-dy,dx]);toward=np.array([dx,dy])
    center=np.array([(xmin+xmax)/2,(ymin+ymax)/2])
    def elev(u,v):
        px=np.clip(u*480-.5,0,478.9999);py=np.clip(v*480-.5,0,478.9999)
        i=px.astype(int);j=py.astype(int);fx=px-i;fy=py-j
        return (z[j,i]*(1-fx)+z[j,i+1]*fx)*(1-fy)+(z[j+1,i]*(1-fx)+z[j+1,i+1]*fx)*fy
    pts=np.concatenate([np.array(r) for g in obj['outlines'] for patch in g for r in patch])
    xx=(pts-center)@side;dd=(pts-center)@toward
    zz=elev((pts[:,0]-xmin)/L,(ymax-pts[:,1])/L)
    # Orthographic camera. Fit the same transform to all four years.
    ang=.68
    q=dd*math.sin(ang)-(zz-z.mean())*math.cos(ang)
    zoom=min(710/np.ptp(xx),392/np.ptp(q),1700/L)
    origin=(xx.max()+xx.min())/2
    offset=335-zoom*(q.max()+q.min())/2
    x=(np.arange(W)-W/2)/zoom+origin
    depth=np.linspace(-L*.72,L*.72,1840,dtype='f')[:,None]
    u=(side[0]*x+toward[0]*depth)/L+.5
    v=.5-(side[1]*x+toward[1]*depth)/L
    alt=elev(u,v)
    sy=offset+zoom*(depth*math.sin(ang)-(alt-z.mean())*math.cos(ang))
    inside=(u>=0)&(v>=0)&(u<1)&(v<1)
    sy[~inside]=1e7
    front=np.maximum.accumulate(-sy[::-1],axis=0)
    yi=np.empty((H,W),int)
    for j in range(W):
        yi[:,j]=len(depth)-1-np.searchsorted(front[:,j],-np.arange(H))
    col=np.arange(W)
    valid=yi>=0
    yi[~valid]=0
    # Surface normals from the actual terrain, quantized into painted facets.
    dz,du=np.gradient(alt,L*1.44/1839,1/zoom)
    dz=dz[yi,col];du=du[yi,col]
    u=u[yi,col];v=v[yi,col];a=alt[yi,col]
    rng=np.random.default_rng(500+list(data).index(k))
    brush=grain(rng,W,H,8)*.074+grain(rng,W,H,3)*.042
    shade=np.clip((.58+.77*du-.22*dz)/np.sqrt(1+du**2+dz**2)+brush,0,1)
    shade=np.round(shade*6)/6
    slope=np.hypot(du,dz)
    rock=np.array([46,58,75])+shade[:,:,None]*[145,118,86]
    rock+=np.clip(1-slope*2,0,1)[:,:,None]*[-12,8,1]
    rock+=grain(rng,W,H,2)[:,:,None]*3
    # Thin contour strokes follow the terrain.
    rock[(a%40<1.5)&(slope>.13)]*=.87
    sky=silhouette(rng)
    rock[~valid]=sky[~valid]
    top=np.clip((a-zz.min())/max(1,np.ptp(zz)),0,1)
    icepaint=np.array([59,156,194])+top[:,:,None]*[104,54,33]+shade[:,:,None]*[89,51,36]
    icepaint+=grain(rng,W,H,10)[:,:,None]*4
    icepaint[(a%18<1)&(slope>.08)]*=[.83,.94,.97]
    # Drape mapped polygons onto terrain before visibility testing.
    X=np.clip((u*1600).astype(int),0,1599);Y=np.clip((v*1600).astype(int),0,1599)
    masks=[]
    for g in obj['outlines']:
        mask=Image.new('1',(1600,1600))
        for patch in g:
            layer=Image.new('1',mask.size)
            for j,r in enumerate(patch):
                uv=(np.array(r)-[xmin,ymax])*[1600/L,-1600/L]
                ImageDraw.Draw(layer).polygon(list(map(tuple,uv)),fill=int(j==0))
            mask=ImageChops.logical_or(mask,layer)
        masks.append(np.asarray(mask)[Y,X]&valid)
    return rock,icepaint,masks,valid

def edge(mask,w):
    from PIL import ImageFilter
    im=Image.fromarray(mask.astype('uint8')*255)
    return np.asarray(im.filter(ImageFilter.MaxFilter(2*w+1)))>0
def art(model,idx):
    terrain,frost,masks,valid=model
    m=masks[idx];old=masks[0];a=terrain.copy()
    if idx:
        a[old&~m]=a[old&~m]*.74+np.array([255,181,89])*.26
    rim=edge(m,3)&~m
    a[rim]=[28,101,128]
    a[m]=frost[m]
    a[edge(m,1)&~m]=[239,255,255]
    if idx:a[edge(old,2)&~old]=[255,196,99]
    return pixels(a)

def arrow(p,x,y,X,Y,c):
    line(p,x,y,X,Y,c,3)
    a=math.atan2(Y-y,X-x)
    p.polygon([(X,Y)]+[(X-10*math.cos(a+v),Y-10*math.sin(a+v)) for v in (-.52,.52)],fill=c)
def block(p,x,y,r):
    p.polygon([(x-r,y),(x,y-r),(x+r,y),(x+r*.7,y+r*.6),(x-r,y+r*.45)],'#865439')
    line(p,x-r,y,x,y-r,'#edbb84',2)
def section(p,t,wide=False):
    # Standalone conceptual side section. Unrelated to any measured scale.
    x0=890
    def bed(x):return 397+x*.346+6*math.sin(x*.023)
    ph=(t%6)/6
    win=ph<.5
    snow=(1-math.cos(2*math.pi*ph))*.5
    def surf(x):return bed(x)-(47+12*snow)*math.sqrt(max(0,1-(x/288)**6))
    if not wide:text(p,x0,286,'HOW ICE MOVES   /   SCHEMATIC',16,ice)
    p.polygon([(x0+i,bed(i)) for i in range(360)]+[(1249,537),(890,537)],'#755543')
    p.polygon([(x0+i,bed(i)) for i in range(360)]+[(1249,526),(890,411)],'#ae8463')
    p.polygon([(x0+i,surf(i)) for i in range(289)]+[(x0+i,bed(i)) for i in range(288,-1,-1)],'#70c9e2')
    for f in [.33,.67]:
        p.line([(x0+i,surf(i)*(1-f)+bed(i)*f) for i in range(287)],'#a7e2ee',2)
    p.line([(x0+i,surf(i)) for i in range(285)],'#ecffff',3)
    p.line([(x0+i,surf(i)) for i in range(int(85+178*snow))],white,4+int(9*snow))
    if win:
        for i in range(40):
            x=(i*71+t*8)%217;dy=(t*36+i*23)%93
            if wide or surf(x)-8-dy>313: circle(p,x0+x,surf(x)-8-dy,1+i%2,white)
    else:
        p.line([(x0+i,surf(i)-3+math.sin(i*.21+t*4)) for i in range(208,288)],'#2980ac',3)
        p.line([(x0+i,bed(i)-1+math.sin(i*.24-t*4)) for i in range(290,360)],'#7bdafa',3)
    for f in (.17,.50,.86):
        x=30+((t*16)%58)+14*(1-f);X=x+55-33*f
        arrow(p,x0+x,surf(x)*(1-f)+bed(x)*f,x0+X,surf(X)*(1-f)+bed(X)*f,'#10536e')
    for i in range(11):
        x=(t*12+i*27)%288
        block(p,x0+x,surf(x)-6,3+i%3)
    for i in range(32):
        x=287+((i*13)%37)
        block(p,x0+x,bed(x)-4-(1-abs(x-305)/20)*(i%5)*4,5)
    if wide:return
    text(p,1239,324,'Winter snow' if win else 'Summer melt',16,white,True,'ra')
    text(p,890,557,'Illustration only   •   no measured velocity',15,light,False)
def captions(i,r):
    return [
    ('Snow feeds the glacier','Snow that survives the summer can compact into firn and eventually become glacier ice.'),
    ('Ice flows downhill','Gravity deforms the ice. Where the bed is wet, sliding can also move the glacier forward.'),
    ('The margin can move uphill','When melt removes ice faster than flow supplies it, the front retreats even as ice continues downhill.'),
    ('Rock travels with the ice','Rockfall supplies debris along the sides. Material carried on, inside and beneath ice can reach the front.'),
    ('Reading a former ice margin','An end moraine can build during a stillstand. A past ice outline alone cannot establish that a ridge formed.'),
    ('Area and mass are different','A glacier can thin without much change in its outline. These surveys measure footprint. Ice volume requires thickness data.'),
    ('Four views of the same valley','The ice boundaries change only on survey dates. The surrounding terrain is held fixed for comparison.'),
    ('What the surveys record','Gold traces the 1966 margin. The final inventory includes some images taken in 2016.'),
    ('Retreat depends on where you measure','The distance is a local ice-edge shift along one fixed line. Nearby lines can give different results.'),
    ('What the ridges tell us','The Little Ice Age area comes from moraine evidence. Individual moraine crest elevations remain unverified.')
    ][i]
def panel(k,idx,model,summary=False):
    rows=data[k];r=rows[idx]
    im=Image.new('RGB',(1280,720),navy);im.paste(art(model,idx))
    p=ImageDraw.Draw(im)
    p.rounded_rectangle((21,20,262,63),9,fill=navy)
    text(p,36,30,'MONTANA   /   '+years[idx],18)
    if idx:
        p.rounded_rectangle((24,539,258,575),8,fill=navy)
        line(p,40,557,72,557,gold,3);text(p,85,546,'1966 ice margin',17,gold)
    text(p,889,25,'GLACIER NATIONAL PARK',16,ice)
    name=k.replace('_',' ')+' Glacier'
    text(p,887,58,name, min(34,int(355/font(34,True).getlength(name)*34)))
    text(p,889,114,'Mapped area',18,light,False)
    text(p,1245,106,f"{r['hectares']:.1f} ha",26,white,True,'ra')
    text(p,889,154,'Area lost since 1966',18,light,False)
    text(p,1245,152,f"{r['area_loss_percent']:.1f}%",21,gold,True,'ra')
    for i,year in enumerate(years):
        x=890+i*92
        line(p,x,205,x+78,205,ice if i<=idx else gray,5)
        text(p,x,221,year,17,ice if idx==i else light)
    line(p,890,264,1246,264,gray)
    if summary:
        text(p,890,288,'1966 TO FINAL INVENTORY',16,ice)
        text(p,890,322,f"≈ {r['retreat_m']:.0f} m",34)
        text(p,890,375,'Inward shift on one transect',18,light,False)
        text(p,890,418,'Parallel lines, 25 m either side',16,light,False)
        text(p,890,445,f"{r['offset1_m']:.0f} m   /   {r['offset2_m']:.0f} m",23)
        text(p,890,499,'Little Ice Age maximum',16,light,False)
        text(p,890,526,f"{r['lia_ha']:.1f} ha",23,gold)
        # Show the measured transect in a separate plan inset.
        o=json.load(open('data/'+k+'.json'));x,y,X,Y=o['bounds']
        def xy(a):return (np.asarray(a)-[x,Y])*[192/(X-x),-192/(X-x)]+[20,320]
        p.rounded_rectangle((19,319,213,513),10,fill=navy)
        for n,color in [(0,gold),(3,ice)]:
            for poly in o['outlines'][n]:
                for ring in poly:p.line(list(map(tuple,xy(ring))),color,2)
        start=xy(o['a']);end=xy(o['b'])
        line(p,*start,*end,white,2)
        for n,col in [(0,gold),(3,ice)]:
            q=start+(end-start)/np.linalg.norm(end-start)*rows[n]['station_m']*192/(X-x)
            circle(p,*q,3,col)
        text(p,32,327,'TRANSECT   /   N ↑',13)
    return im
def frame(still,i):
    t=i/fps
    im=still.copy();p=ImageDraw.Draw(im)
    if t<48:section(p,t)
    p.rectangle((0,H,1280,720),fill='#071925')
    title,cap=captions(int(t/6),None)
    text(p,35,605,title,27,ice)
    text(p,35,648,cap,19,white,False)
    text(p,35,691,'USGS / EPA    •    Fixed 3DEP relief with illustrated skyline    •    * 2015 inventory includes 2016 imagery    •    ha = hectares',14,light,False)
    line(p,0,718,1280*(t+12)/72,718,ice,3)
    return im
def opening(k):
    bg=Image.new('RGB',(1280,720),navy)
    mountains=pixels(silhouette(np.random.default_rng(77))).resize((1280,820))
    bg.paste(mountains,(0,78))
    p=ImageDraw.Draw(bg)
    p.rectangle((0,0,1280,84),navy)
    text(p,32,19,k.replace('_',' ')+' Glacier',32)
    text(p,1246,30,'GLACIER MECHANICS   /   SCHEMATIC',19,ice,True,'ra')
    return bg

def lesson(bg,i):
    t=i/fps
    im=bg.copy()
    layer=Image.new('RGBA',(1250,540))
    section(ImageDraw.Draw(layer),t,True)
    layer=layer.crop((890,250,1250,538)).resize((1280,860),Image.Resampling.BILINEAR)
    layer=layer.crop((0,124,1280,860))
    im.paste(layer,(0,84),layer)
    p=ImageDraw.Draw(im)
    p.rounded_rectangle((985,104,1246,155),12,navy)
    text(p,1115,115,'Winter snowfall' if t%6<3 else 'Summer melt',21,white,True,'ma')
    p.rectangle((0,H,1280,720),navy)
    title,cap=[
        ('A winter layer builds up','Snow collects above the ice. Some of it may survive the next melt season.'),
        ('Meltwater drains downhill','A stream carries meltwater away as the seasonal snow cover thins.'),
        ('Ice carries rock downslope','The arrows show ice deformation and sliding. Surface debris travels toward the front.'),
        ('An end moraine can grow','A margin that stays in roughly the same place can accumulate a ridge of debris.')
    ][int(t/3)]
    text(p,35,605,title,27,ice)
    text(p,35,648,cap,19,white,False)
    text(p,35,691,'Conceptual section   /   Terrain, timing, ice thickness and moraine position are illustrative.',15,light,False)
    line(p,0,718,1280*t/72,718,ice,3)
    return im

def encode(k):
    import imageio_ffmpeg
    folder=Path('films');folder.mkdir(exist_ok=True)
    target=folder/(k+'.mp4');tmp=folder/(k+'.part.mp4')
    model=surface(k)
    exe=imageio_ffmpeg.get_ffmpeg_exe()
    cmd=[exe,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-framerate',str(fps),'-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        try:
            bg=opening(k)
            for i in range(12*fps):proc.stdin.write(lesson(bg,i).tobytes())
            for scene in range(5):
                still=panel(k,min(scene,3),model,scene==4)
                for i in range(scene*12*fps,(scene+1)*12*fps):
                    proc.stdin.write(frame(still,i).tobytes())
        finally:
            proc.stdin.close()
    if proc.returncode:raise RuntimeError('FFmpeg failed for '+k)
    tmp.replace(target)
def main():
    args=[s for s in sys.argv[1:] if s not in ('--from-blood','--dry-run')]
    names=list(data)
    if args:pick=args[0].lower()
    else:
        for j,k in enumerate(names,1):print(j,k.replace('_',' '))
        pick=input('Glacier number or all: ').strip().lower()
    if pick=='all': selected=names
    elif pick.isdigit() and 1<=int(pick)<=len(names):selected=[names[int(pick)-1]]
    else:sys.exit('Choose 1 to 12 or all.')
    for j,k in enumerate(selected,1):
        print(f'[{j}/{len(selected)}] {k} → films/{k}.mp4',flush=True)
        if '--dry-run' not in sys.argv:encode(k)
    print('Dry run only.' if '--dry-run' in sys.argv else 'Finished.')
if __name__=='__main__':main()
