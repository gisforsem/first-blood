"""Independent geometry checks, with numpy and Pillow only."""
from render import data,years,np,json,Path
import csv
def verify():
    for k,rows in data.items():
        obj=json.load(open('data/'+k+'.json'))
        a=np.array(obj['a']);v=np.array(obj['b'])-a;v/=np.linalg.norm(v)
        w=np.array([-v[1],v[0]])
        original=None
        for j,g in enumerate(obj['outlines']):
            area=0;cross=[[],[],[]]
            for polygon in g:
                for idx,ring in enumerate(polygon):
                    p=np.array(ring)-a
                    assert np.array_equal(p[0],p[-1])
                    x,y=p.T
                    area+=(-1 if idx else 1)*abs((x[:-1]*y[1:]-x[1:]*y[:-1]).sum())/2
                    along=p@v
                    for i,off in enumerate([0,-25,25]):
                        u=p@w-off
                        ids=np.where((u[1:]>0)!=(u[:-1]>0))[0]
                        d=along[ids]-u[ids]*np.diff(along)[ids]/np.diff(u)[ids]
                        cross[i].extend(d[d>0])
            dist=np.array(list(map(min,cross)))
            if j==0:original=dist;initial=area
            r=rows[j]
            assert int(r['year'])==int(years[j].rstrip('*'))
            assert abs(r['polygon_ha']*10000-area)<5,(k,j,area)
            assert abs(r['area_loss_percent']-100*(1-r['hectares']/rows[0]['hectares']))<.01
            assert abs(dist[0]-r['station_m'])<.2,(k,j,dist)
            assert np.max(abs(original-dist-[r['retreat_m'],r['offset1_m'],r['offset2_m']]))<.2,(k,j,dist)
    print('Verified 48 polygon areas and 144 transect intersections.')
if __name__=='__main__':verify()
