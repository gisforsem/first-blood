"""Render dated map observations without interpolating unobserved ice positions."""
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
fps=12
@functools.lru_cache(None)
def font(z,b):return ImageFont.truetype('DejaVuSans'+('-Bold' if b else '')+'.ttf',z)
def text(p,x,y,s,z=18,col=white,b=True,anchor='la'):
    p.text((x,y),s,font=font(z,b),fill=col,anchor=anchor)
def line(p,x,y,u,v,col,w=2):p.line([(x,y),(u,v)],fill=col,width=w)
def circle(p,x,y,r,col):p.ellipse((x-r,y-r,x+r,y+r),fill=col)
def mask_for(shapes,xy):
    mask=Image.new('L',(1440,1440))
    for patch in shapes:
        layer=Image.new('L',mask.size)
        for i,ring in enumerate(patch):
            ImageDraw.Draw(layer).polygon([(2*x,2*y) for x,y in xy(ring)],fill=0 if i else 255)
        mask=ImageChops.lighter(mask,layer)
    return mask.resize((720,720),Image.Resampling.LANCZOS)
def outline(p,shapes,xy,col,w):
    for patch in shapes:
        for ring in patch:p.line(list(map(tuple,xy(ring))),fill=col,width=w,joint='curve')
def num(v):return f'{v:.0f}'
def setup(k):
    obj=json.load(open('data/'+k+'.json')); rows=data[k]
    x,y,X,Y=obj['bounds'];scale=720/(X-x)
    def xy(points):return (np.asarray(points)-[x,Y])*[scale,-scale]
    base=Image.open('data/'+k+'.jpg').convert('RGB').resize((720,720),Image.Resampling.LANCZOS)
    base=ImageEnhance.Brightness(base).enhance(.78)
    shapes=obj['outlines']
    masks=[mask_for(g,xy) for g in shapes]
    a,b=xy([obj['a'],obj['b']]);v=(b-a)/np.linalg.norm(b-a)
    coords=[a+v*r['station_m']*scale for r in rows]
    inst=[]
    for scene in range(6):
        idx=min(scene,3);r=rows[idx];year=years[idx]
        im=Image.new('RGB',(1280,720),navy);im.paste(base,(0,0))
        p=ImageDraw.Draw(im)
        if scene<4:
            im.paste('#57d7ee',(0,0,720,720),masks[idx].point(lambda v:v*.41))
        else:
            im.paste('#d28c38',(0,0,720,720),ImageChops.subtract(masks[0],masks[3]).point(lambda v:v*.66))
            im.paste('#36b6cf',(0,0,720,720),masks[3].point(lambda v:v*.48))
        if idx: outline(p,shapes[0],xy,gold,2)
        outline(p,shapes[idx],xy,ice,3)
        line(p,*a,*b,'#10283d',5);line(p,*a,*b,white,2)
        circle(p,*a,5,white)
        if idx:circle(p,*coords[0],6,gold)
        circle(p,*coords[idx],8,navy);circle(p,*coords[idx],5,ice)
        p.rounded_rectangle((22,20,287,66),9,fill=navy)
        text(p,38,31,'GLACIER NATIONAL PARK',16,white)
        p.rounded_rectangle((649,20,696,91),10,fill=navy)
        text(p,672,30,'N',18,white,True,'ma');p.polygon([(672,53),(662,79),(672,74),(682,79)],white)
        dist=500 if scale*500<222 else 200
        p.rectangle((0,655,720,720),fill=navy)
        line(p,28,691,28+dist*scale,691,white,4)
        text(p,28,663,f'{dist} m',15)
        text(p,697,671,'USGS reference imagery   /   undated backdrop',15,light,False,'ra')
        text(p,697,694,'Grid north   •   WGS 84 / UTM zone 12N',13,light,False,'ra')
        text(p,757,30,'MONTANA    /    ICE MARGINS                         '+str(scene+1).zfill(2)+'   /   06',16,ice)
        title=k.replace('_',' ')+' Glacier'
        text(p,755,67,title,39 if len(title)<19 else 35)
        lon,lat=obj['center']
        text(p,758,126,f'{lat:.3f}° N   {abs(lon):.3f}° W     •     1966 centroid',17,light,False)
        line(p,757,164,1240,164,gray)
        if scene<4:
            text(p,752,181,year,64)
            text(p,1237,193,f"{r['hectares']:.1f} ha",36,ice,True,'ra')
            text(p,1237,244,'Mapped ice area',17,light,False,'ra')
            text(p,757,306,'AREA BY INVENTORY YEAR',15,light)
            for j in range(4):
                yy=351+j*46
                text(p,758,yy-6,years[j],18,white if j<=idx else '#718693')
                p.rounded_rectangle((830,yy,1149,yy+12),4,fill=gray)
                if j<=idx:
                    ar=rows[j]['hectares']
                    p.rounded_rectangle((830,yy,830+319*ar/rows[0]['hectares'],yy+12),4,fill=ice if j==idx else '#7195aa')
                    text(p,1239,yy-6,f'{ar:.1f}',18,white,True,'ra')
            text(p,757,544,'Reference footprint' if not idx else f"{r['area_loss_percent']:.1f}% less area than in 1966",23,gold)
            text(p,757,592,'White line   /   fixed measurement transect',17,light,False)
            text(p,757,615,'Cyan   /   '+year+' ice margin'+('       Gold   /   1966' if idx else ''),17,white)
        elif scene==4:
            text(p,757,190,'1966 to 2015*',36)
            text(p,757,264,f"{rows[0]['hectares']-r['hectares']:.1f} ha",48,ice)
            text(p,757,336,f"Net area lost   /   {r['area_loss_percent']:.1f}% of the 1966 footprint",19)
            text(p,757,407,'Gold shows ground inside the 1966 outline',18,gold)
            text(p,757,437,'that was outside the 2015* outline.',18,gold)
            text(p,757,497,'Cyan shows the mapped 2015* footprint.',18,ice)
            text(p,757,553,f"Little Ice Age maximum: {r['lia_ha']:.1f} ha",20,white)
            text(p,757,590,'Reconstructed from moraine evidence.',18,light,False)
        else:
            vals=[r[f] for f in ['retreat_m','offset1_m','offset2_m']]
            text(p,757,186,'Ice-edge shift   /   1966–2015*',25)
            text(p,755,227,'≈ '+num(vals[0])+' m',47,ice)
            text(p,757,298,'Inward along the marked transect',19)
            text(p,757,337,f'At 25 m either side: {num(vals[1])} m and {num(vals[2])} m',17,light,False)
            text(p,757,390,'REFERENCE TERRAIN   /   USGS 3DEP',15,light)
            prof=np.array(obj['profile']);span=max(1,prof.max()-prof.min())
            yline=492-64*(prof-prof.min())/span
            p.line(list(zip(np.linspace(758,1235,len(prof)),yline)),fill=light,width=3)
            for n,c in [(0,gold),(3,ice)]:
                f=rows[n]['station_m']*scale/np.linalg.norm(b-a)
                circle(p,758+477*f,np.interp(f,np.linspace(0,1,len(prof)),yline),6,c)
            text(p,757,513,f"1966 point   ≈ {rows[0]['terrain_m']:.0f} m",16,gold)
            text(p,1000,513,f"2015* point   ≈ {r['terrain_m']:.0f} m",16,ice)
            text(p,757,559,'These are DEM samples at outline crossings.',17,white,False)
            text(p,757,587,'Moraine crest elevations are unverified.',17,white,False)
        text(p,757,646,'Areas: USGS table   /   Outlines: EPA archive',15,light,False)
        text(p,757,675,'* 2015 inventory includes some 2016 imagery.',15,light,False)
        inst.append((im,coords[idx],coords[0],a))
    return inst
def render(k,check=False):
    print('Drawing',k,flush=True)
    shots=setup(k)
    if check:
        for j,(im,*_) in enumerate(shots):im.save(f'{k}{j}.png')
        return
    exe=shutil.which('ffmpeg')
    if not exe:
        import imageio_ffmpeg
        exe=imageio_ffmpeg.get_ffmpeg_exe()
    folder=Path('films');folder.mkdir(exist_ok=True)
    target=folder/(k+'.mp4');tmp=folder/(k+'.part.mp4')
    proc=subprocess.Popen([exe,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-framerate',str(fps),'-i','-','-c:v','libx264','-preset','veryfast','-threads','4','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)],stdin=subprocess.PIPE)
    for scene,(im,point,first,a) in enumerate(shots):
        for i in range(5*fps):
            t=i/(5*fps)
            out=im.copy();p=ImageDraw.Draw(out)
            # Trace each observed edge with a moving highlight. No shape morphing.
            if scene<4 and i==0:
                obj=json.load(open('data/'+k+'.json'))
                x0,_,x1,y1=obj['bounds']
                pts=(np.array(max(obj['outlines'][scene],key=lambda q:len(q[0]))[0])-[x0,y1])*[720/(x1-x0),-720/(x1-x0)]
                dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
            if scene<4:
                along=np.linspace(max(0,t*dist[-1]-55),t*dist[-1],55)
                pp=list(zip(*(np.interp(along,dist,pts[:,j]) for j in (0,1))))
                p.line(pp,fill='white',width=4);circle(p,*pp[-1],4,white)
            # Only guides move. Every perimeter is a fixed mapped polygon.
            r=13+4*math.cos(t*4*math.pi)
            x,y=point
            p.ellipse((x-r,y-r,x+r,y+r),outline=white,width=2)
            if scene>=4:
                q=first+(point-first)*min(1,t*1.8)
                line(p,*first,*q,white,4);circle(p,*q,5,white)
            line(p,0,717,1280*(scene+t)/6,717,ice,4)
            proc.stdin.write(out.tobytes())
    proc.stdin.close()
    if proc.wait():raise RuntimeError('FFmpeg export failed')
    tmp.replace(target)
    print('Saved',target,flush=True)
if __name__=='__main__':
    names=list(data)
    if len(sys.argv)<2:
        for i,k in enumerate(names,1):print(i,k.replace('_',' '))
        pick=input('Choose 1–12 or all: ').strip().lower()
    else:pick=sys.argv[1].lower()
    if pick=='all':selected=names
    elif pick.isdigit() and 1<=int(pick)<=len(names):selected=[names[int(pick)-1]]
    else:sys.exit('Choose a number from 1 to 12 or all.')
    if len(selected)>1 and '--check' not in sys.argv:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=2) as pool:list(pool.map(render,selected))
    else:
        for k in selected:render(k,'--check' in sys.argv)
