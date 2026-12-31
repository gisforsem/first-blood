"""GIS host for the Blood placer engine."""
import argparse, csv, re, datetime, sys
import wasmtime as wasm
from shapely.geometry import shape, box, Point
from shapely import transform
from shapely import clip_by_rect
from rasterio.features import rasterize
from scipy import ndimage as nd
from sources import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource, ListedColormap
from matplotlib.lines import Line2D

ROOT=Path(__file__).resolve().parent
crop=np.s_[PAD:-PAD,PAD:-PAD]
def engine(inputs):
    s=wasm.Store()
    ex=wasm.Instance(s,wasm.Module.from_file(s.engine,str(ROOT/'placer.wasm')),[]).exports(s)
    ex['__wasm_call_ctors'](s)
    count=15*M*M
    ptr=ex['blood_alloc'](s,count*8,16)
    if not ptr:raise MemoryError('Blood workspace allocation failed')
    a=np.frombuffer(ex['memory'].get_buffer_ptr(s,count*8,ptr),dtype='<f8').reshape(15,M,M)
    a.fill(0)
    for i,v in enumerate(inputs):a[i]=v
    ex['analyze'](s,ptr,count,M,DX)
    if a[9,0].sum()+a[9,-1].sum()+a[9,1:-1,0].sum()+a[9,1:-1,-1].sum()!=M*M:
        raise ValueError('Flow conservation check failed')
    return a[[5,6,9,10,11,12,14]].copy()

def unit(p):
    t=' '.join(str(p.get(k) or '') for k in ['UNIT_NAME','MAJOR1','MAJOR2','MAJOR3','GENERALIZED_LITH']).lower()
    if re.search(r'intrusi|porphyr|granito|granite|diorit|pluton|quartz vein|skarn|greenstone',t):host=1
    elif re.search('volcan|andesit|schist|rhyoli|metamorph|dacite|gneiss',t):host=.62
    elif re.search('limestone|dolomite|carbonate',t):host=.36
    else:host=.10
    gravel=1 if re.search('alluvi|stream deposit|river gravel|fluvial',t) else .72 if re.search('terrace|gravel|fan deposit|conglomerate|santa fe group',t) else .12
    return host,gravel

def layers(s):
    xmin,ymin,xmax,ymax=s.bounds(M)
    affine=rio.transform.from_origin(xmin,ymax,DX,DX)
    geo=s.tr.transform_bounds(xmin,ymin,xmax,ymax,densify_pts=21,direction='INVERSE')
    clip=box(xmin,ymin,xmax,ymax)
    def shapes(k):
        for f in json.loads((s.path/(k+'.geojson')).read_text())['features']:
            g=shape(f['geometry'])
            if g.geom_type!='Point':g=clip_by_rect(g,*geo)
            if g.is_empty:continue
            if not g.is_valid:g=g.buffer(0)
            g=transform(g,s.tr.transform,interleaved=False).intersection(clip)
            if not g.is_empty:yield g,f['properties']
    def burn(items,allcells=False):
        items=list(items)
        return rasterize(items,out_shape=(M,M),transform=affine,all_touched=allcells,dtype='float32') if items else np.zeros((M,M),'f')
    def proximity(items,r):
        a=burn(items,True)
        return np.exp(-nd.distance_transform_edt(a==0)*DX/r) if a.any() else a
    rocks=list(shapes('geology'))
    if not rocks or not any(x.get('MAJOR1') or x.get('UNIT_NAME') for _,x in rocks):raise ValueError('Missing rock unit attributes')
    host,gravel=[burn((g,unit(p)[i]) for g,p in rocks) for i in (0,1)]
    if np.mean(host[crop]>0)<.75:raise ValueError('Insufficient mapped geology. Check coastline or border.')
    mines=[]
    for g,p in shapes('records'):
        if 'CODE_LIST' not in p:raise ValueError('MRDS schema changed')
        if re.search(r'\bAU\b',str(p['CODE_LIST']),re.I):mines.append((g,p))
    au=proximity(((g,1) for g,p in mines),400)
    structure=proximity(((g,1) for g,p in shapes('faults') if 'fault' in str(p.get('DESCRIPTION')).lower()),450)
    blm,fs,claims=[burn(((g,1) for g,p in shapes(k)),k=='claims')>0 for k in ('surface','forest','claims')]
    public=(blm^fs)
    land=np.where(blm,1,np.where(fs,2,0))
    land[blm&fs]=0
    eligible=nd.binary_erosion(public,iterations=3)&~nd.binary_dilation(claims,iterations=6,structure=np.ones((3,3)))
    with rio.open(s.path/'elevation.tif') as ds:
        z=ds.read(1,masked=True).filled(np.nan)
        if ds.crs.to_epsg()!=s.epsg or not np.allclose(ds.bounds,s.bounds(M),atol=1,rtol=0):raise ValueError('DEM misaligned')
    if not np.all(np.isfinite(z)&(z>-500)&(z<5000)) or np.ptp(z)==0:raise ValueError('DEM missing or flat. No inference made.')
    print('Running Blood priority flood, D8 drainage and source routing...',flush=True)
    fill,recv,acc,src,slope,score,linked=engine([z,host,gravel,au,structure])
    area=acc*DX**2/1e6
    eligible &= host>0
    core=score[crop]
    qualified=(core>=55)&eligible[crop]
    ranked=np.where(qualified,core,0)
    rows=[]
    yy,xx=np.ogrid[:N,:N]
    for k in range(8):
        i,j=np.unravel_index(ranked.argmax(),ranked.shape)
        if ranked[i,j]==0:break
        y,x=i+PAD,j+PAD
        east,north=affine*(x+.5,y+.5)
        lon,lat=s.tr.transform(east,north,direction='INVERSE')
        name=next((p['UNIT_NAME'] for g,p in rocks if g.covers(Point(east,north))),'unknown')
        rows.append([k+1,round(lat,6),round(lon,6),round(float(core[i,j]),1),'BLM' if blm[y,x] else 'USFS',name,round(float(area[y,x]),2),round(float(slope[y,x]*100),2),round(float(linked[y,x]),3),'UNVERIFIED'])
        ranked[((yy-i)**2+(xx-j)**2)*DX**2<750**2]=0
    with open(s.path/'targets.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['rank','lat','lon','index_0_100','surface','unit','drainage_km2','channel_grade_pct','routed_Au_proxy','panning_permission']);w.writerows(rows)
    status='REVIEW TARGETS' if rows else 'NO LAND MATCH' if core.max()>=55 else 'LOW EVIDENCE'
    if not rows and len(ids)>0 and core.max()<55 and not mines and host.max()<.62:status='FAIL! NO GOLD!'
    def tif(name,data):
        with rio.open(s.path/(name+'.tif'),'w',driver='GTiff',width=N,height=N,count=1,dtype='float32',compress='deflate',crs=s.epsg,transform=rio.transform.from_origin(*[s.bounds(N)[i] for i in (0,3)],DX,DX)) as ds:ds.write(data[crop].astype('f'),1)
    for k,v in [('drainage_km2',area),('channel_score',score),('surface_code',land),('claims_mask',claims),('host',host),('gravel',gravel),('routed_gold',linked),('review_mask',eligible)]:tif(k,v)
    # D8 centerline segments in geographic coordinates, split into contiguous reaches.
    cells=(area>=.25);mask=np.zeros_like(cells);mask[crop]=cells[crop]
    ids=np.flatnonzero(mask)
    down=recv.astype(int).ravel()
    incoming=np.bincount(down[ids],minlength=M*M)
    reaches=[]
    for start in ids[incoming[ids]!=1]:
        chain=[start];v=start
        while True:
            v=down[v]
            if not mask.flat[v]:break
            chain.append(v)
            if incoming[v]!=1:break
        if len(chain)<2:continue
        y,x=np.divmod(chain,M)
        lo,la=s.tr.transform(*affine.__mul__((x+.5,y+.5)),direction='INVERSE')
        reaches.append(dict(type='Feature',properties=dict(area_km2=round(float(area.flat[chain[-1]]),3)),geometry=dict(type='LineString',coordinates=np.round(np.c_[lo,la],6).tolist())))
    (s.path/'channels.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=reaches)))
    print(status,'|',len(mines),'Au records in buffered area |',len(rows),'review points')
    report=dict(status=status,center=[s.lat,s.lon],epsg=s.epsg,area_miles=[10,10],records=len(mines),channels=len(reaches),blm_pct=float(blm[crop].mean()*100),usfs_pct=float(fs[crop].mean()*100),claim_pct=float(claims[crop].mean()*100),highest_index=float(core.max()),targets=len(rows),permission='Unknown. Check surface and mineral ownership, claims, withdrawals, stream rules and legal access.',sources=sources)
    (s.path/'summary.json').write_text(json.dumps(report,indent=2))
    chart(s,rows,status,z[crop],area[crop],land[crop],claims[crop],core,mines,host[crop],gravel[crop])

def chart(s,rows,status,z,area,land,claims,score,mines,host,gravel):
    fig=plt.figure(figsize=(14,10),facecolor='#101e22')
    ax=fig.add_axes([.035,.092,.585,.819]); ax.set_axis_off()
    def paint(ax,data,**kw):ax.imshow(data,extent=(-5,5,-5,5),interpolation='nearest',**kw)
    shade=LightSource(azdeg=315,altdeg=42).hillshade(z,vert_exag=2,dx=DX,dy=DX)
    paint(ax,Image.open(s.path/'aerial.jpg'))
    paint(ax,shade,cmap='gray',alpha=.26)
    def overlay(mask,col,alpha):
        paint(ax,np.ma.masked_where(~mask,np.ones_like(mask)),cmap=ListedColormap([col]),alpha=alpha)
    overlay(land==1,'#34d397',.29);overlay(land==2,'#a1d459',.33);overlay(claims,'#ff5577',.47)
    overlay(area>=.25,'#65dfff',.86);overlay(score>=55,'#ffbe3c',1)
    ax.plot(0,0,'+',color='white',ms=14,mew=2)
    for g,_ in mines:ax.plot((g.x-s.x)/1609.344,(g.y-s.y)/1609.344,'^',ms=4,color='#ffe6a1',mec='#352913',mew=.6)
    for k,lat,lon,*_ in rows:
        x,y=s.tr.transform(lon,lat)
        ax.text((x-s.x)/1609.344,(y-s.y)/1609.344,str(k),fontsize=10,ha='center',va='center',weight='bold',bbox=dict(boxstyle='circle,pad=.3',fc='#ffcf54',ec='#172627',lw=1.5))
    ax.set(xlim=(-5,5),ylim=(-5,5))
    ax.plot([-4.65,-2.65],[-4.66,-4.66],lw=5,color='white')
    ax.text(-3.65,-4.49,'2 miles',ha='center',color='white',bbox=dict(fc='#12252c',alpha=.8,ec='none'))
    ax.text(4.62,4.38,'↑\nN',ha='center',color='white',weight='bold',bbox=dict(fc='#12252c',alpha=.8,ec='none'))
    def text(x,y,t,size=11,col='#e8f3ee',weight='normal'):fig.text(x,y,t,fontsize=size,color=col,weight=weight)
    text(.035,.945,'PLACER   /   10 × 10 MILES',20,'#ffc958','bold')
    text(.385,.949,f'{s.lat:.5f}°,  {s.lon:.5f}°    •    UTM {s.epsg-32600}N',11)
    text(.645,.95,status,18,'#ffcf54','bold')
    for i,(name,col) in enumerate([('BLM surface','#34d397'),('USFS surface','#a1d459'),('MLRS claim footprint','#ff5577'),('Modeled drainage','#65dfff'),('Channel score ≥55','#ffbe3c'),('▲  MRDS gold record','#ffe6a1')]):
        x=.645+.17*(i%2);y=.884-.036*(i//2)
        text(x,y,'■  '+name if i!=5 else name,11,col,'bold')
    text(.645,.755,'RANK     INDEX     LAND        LATITUDE       LONGITUDE',10,'#9fc5c7','bold')
    for j,(k,lat,lon,v,l,*_) in enumerate(rows):
        fig.text(.645,.719-.034*j,f'{k:>2}      {v:4.1f}     {l:<4}     {lat:9.5f}    {lon:10.5f}',family='monospace',fontsize=10.2,color='white')
    if not rows:text(.645,.69,'No review points passed both screens.',12)
    for i,(t,a,cmap) in enumerate([('Terrain',shade,'gray'),('Host-rock index',host,'copper'),('Gravel index',gravel,'YlGn')]):
        x=.645+i*.112
        aa=fig.add_axes([x,.235,.101,.142]);aa.axis('off');paint(aa,a,cmap=cmap,vmin=0,vmax=1);text(x,.211,t,10)
    text(.645,.154,'PANNING PERMISSION UNKNOWN',13,'#ffcf54','bold')
    text(.645,.092,'Verify mineral rights, claims, closures, stream rules\nand legal access before visiting. Untinted ground\nis outside the selected surface classes or unknown.',10)
    text(.035,.049,'USGS 3DEP  /  National Map imagery  /  SGMC  /  MRDS      •      BLM SMA  /  MLRS     +  input center     •     Relative index, not probability or grade.',10,'#acc5c8')
    fig.savefig(s.path/'map.png',dpi=160);plt.close(fig)
    if status=='FAIL! NO GOLD!':
        f=plt.figure(figsize=(12,7),facecolor='black')
        f.text(.5,.5,status,fontsize=78,ha='center',weight='bold',color='white')
        f.text(.5,.34,'No strong evidence in this screen. Gold absence is unproven.',ha='center',color='white',fontsize=16)
        f.savefig(s.path/'result.png');plt.close(f)
    else:(s.path/'result.png').write_bytes((s.path/'map.png').read_bytes())

def main():
    parser=argparse.ArgumentParser(description='Placer | 10-mile prospectivity reconnaissance')
    parser.add_argument('coordinates',nargs='*',type=float,metavar='DEGREES')
    parser.add_argument('--demo',action='store_true',help='Replay the bundled New Mexico survey without downloading data')
    args=parser.parse_args()
    if args.demo:
        lat,lon=32.919151,-107.530491
        if args.coordinates:parser.error('Demo has fixed coordinates')
    elif args.coordinates:
        if len(args.coordinates)!=2:parser.error('Use latitude longitude')
        lat,lon=args.coordinates
    else:
        print('PLACER    /    10 miles × 10 miles    /    contiguous USA')
        entry=input('Latitude, longitude (example 32.919151, -107.530491): ').replace(',',' ').split()
        if len(entry)==1:entry.append(input('Longitude: '))
        lat,lon=map(float,entry)
    states=json.loads((ROOT/'states.json').read_text())['features']
    if not (24<=lat<=50 and -125<=lon<=-66 and any(shape(f['geometry']).covers(Point(lon,lat)) for f in states)):
        raise ValueError('Center outside the approximate contiguous US boundary. Use decimal degrees and negative western longitude.')
    now=datetime.datetime.now(datetime.timezone.utc)
    path=ROOT/'results'/now.strftime('%Y%m%d_%H%M%S_%f')
    s=Site(lat,lon,path)
    print('Output folder:',path)
    if args.demo:
        import shutil
        print('Replaying a saved survey. Do not use archived land records to determine access.')
        for name in ['elevation.tif','aerial.jpg']+[k+'.geojson' for k in sources if k not in ('elevation','aerial')]:
            shutil.copy2(ROOT/'demo'/name,path/name)
    else:
        print('Sending the area of interest to USGS, ArcGIS and BLM services. Large datasets can take several minutes.')
        errors=s.get()
        if errors:raise RuntimeError('Incomplete data. No verdict. Unavailable layers: '+', '.join(errors))
    (path/'run.txt').write_text(f'Run UTC {now.isoformat()}\n'+('Offline archived data, December 2026' if args.demo else 'Live request')+'\n')
    layers(s)
    print('Open',path/'result.png')
    print('Treat every target as unverified. Check current records, local rules and access.')
    if sys.platform=='darwin':
        import subprocess
        subprocess.run(['open',str(path/'result.png')],check=False)
if __name__=='__main__':
    try:main()
    except (Exception,KeyboardInterrupt) as exc:
        print('Analysis stopped. No conclusion about gold or access.',type(exc).__name__,exc,file=sys.stderr)
        sys.exit(1)
