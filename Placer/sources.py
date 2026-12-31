"""Public ArcGIS sources. All requests use a projected envelope."""
import requests, json, time, concurrent.futures as futures
from pathlib import Path
from pyproj import Transformer
from PIL import Image
from io import BytesIO
import rasterio as rio
import numpy as np
USGS='https://services.arcgis.com/v01gqwM5QqNysAAi/arcgis/rest/services/'
BLM='https://gis.blm.gov/arcgis/rest/services/lands/BLM_Natl_SMA_Cached_with_PriUnk/MapServer/1'
sources={
 'geology':USGS+'SGMC_featureservice/FeatureServer/0',
 'records':USGS+'Mineral_Resources_Data_System_MRDS_Compact_Version/FeatureServer/0',
 'faults':USGS+'SB_5888bf4fe4b05ccb964bab9d_USGS_SGMC_feature/FeatureServer/1',
 'surface':BLM[:-1]+'7','forest':BLM[:-1]+'9',
 'claims':'https://nlsdbpubgis.blm.gov/arcgishub/rest/services/HUB/BLM_Natl_MLRS_Mining_Claims_Not_Closed/FeatureServer/0',
 'elevation':'https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage',
 'aerial':'https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/export'}
N=800
PAD=100
DX=16093.44/N
M=N+2*PAD
class Site:
 def __init__(self,lat,lon,folder):
    self.lat,self.lon=lat,lon
    self.epsg=32601+int((lon+180)//6)
    self.tr=Transformer.from_crs(4326,self.epsg,always_xy=True)
    self.x,self.y=self.tr.transform(lon,lat)
    self.path=Path(folder)
    self.path.mkdir(parents=True,exist_ok=True)
 def bounds(self,n):
    d=DX*n/2
    return self.x-d,self.y-d,self.x+d,self.y+d
 def fetch(self,k):
    raster=k in ('elevation','aerial')
    path=self.path/(k+('.jpg' if k=='aerial' else '.tif' if raster else '.geojson'))
    url=sources[k]
    box=','.join('%.4f'%v for v in self.bounds(N if k=='aerial' else M))
    if raster:
        p=dict(bbox=box,bboxSR=self.epsg,imageSR=self.epsg,f='image')
        if k=='aerial':p.update(size='1600,1600',format='jpg')
        else:p.update(size=f'{M},{M}',format='tiff',pixelType='F32',interpolation='RSP_BilinearInterpolation')
    else:
        url+='/query'
        p=dict(f='geojson',geometry=box,inSR=self.epsg,geometryType='esriGeometryEnvelope',spatialRel='esriSpatialRelIntersects',outFields='*',outSR=4326,where='1=1',returnGeometry='true',geometryPrecision=6)
    if k in ('surface','forest'):
        p.update(maxAllowableOffset=0.00004,outFields='ADMIN_AGENCY_CODE,ADMIN_UNIT_NAME')
    features=[]
    for page in range(100):
        for attempt in range(3):
            try:
                r=requests.get(url,params=p,timeout=(12,100))
                r.raise_for_status()
                if raster:
                    if k=='aerial':
                        im=Image.open(BytesIO(r.content));im.load()
                        assert im.size==(1600,1600)
                    else:
                        with rio.MemoryFile(r.content) as mem,mem.open() as ds:
                            assert ds.shape==(M,M) and ds.count==1 and ds.dtypes[0]=='float32',str(ds.profile)
                            assert np.allclose(ds.bounds,self.bounds(M),atol=1,rtol=0)
                    path.write_bytes(r.content)
                    print(k,len(r.content),flush=True)
                    return
                j=r.json()
                if 'features' not in j: raise ValueError(str(j)[:300])
                break
            except Exception as ex:
                print(k,ex,flush=True)
                if attempt==2: raise
                time.sleep(2+attempt)
        batch=j['features']
        features.extend(batch)
        if not (j.get('exceededTransferLimit') or j.get('properties',{}).get('exceededTransferLimit')):break
        if not batch or (page and features[0]==batch[0]):raise ValueError('incomplete pagination')
        p['resultOffset']=len(features)
    else:raise ValueError('pagination limit')
    path.write_text(json.dumps(dict(type='FeatureCollection',features=features)))
    print(k,len(features),flush=True)
 def get(self):
    errors={}
    with futures.ThreadPoolExecutor(6) as pool:
        jobs={pool.submit(self.fetch,k):k for k in sources}
        for j in futures.as_completed(jobs):
            try:j.result()
            except Exception as ex:errors[jobs[j]]=str(ex)
    return errors
if __name__=='__main__':print(Site(32.919151,-107.530491,'demo').get())
