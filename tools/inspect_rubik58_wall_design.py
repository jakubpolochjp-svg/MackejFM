"""Public 2018 PDPS exterior wall design geometry. Reads only C201-2 and C101-2
provided locally by the developer; never publishes the source drawings.
21 grid crosses per drawing produce an independent registration. Extract
the legend's cyan wall-sanace fills as exterior plan triangles; no game
geometry is changed by this script.
"""
from pathlib import Path
import argparse,hashlib,json,numpy as np,fitz
ap=argparse.ArgumentParser()
ap.add_argument('folder',type=Path)
ap.add_argument('--output',type=Path,required=True)
args=ap.parse_args()
project=Path(__file__).resolve().parents[1]
matrix=np.array(json.loads((project/'tools/rubik49_user_evidence.json').read_text())['orthoGrid']['gameToEPSG5514'])
def to_game(en):return (en-matrix[2])@np.linalg.inv(matrix[:2])
def register(pdf,origin):
    h=[];v=[]
    for d in pdf.get_drawings():
        r=d['rect'];col=d.get('color')
        if not col or max(col)>.1 or len(d['items'])!=6:continue
        if 10.9<r.width<11.7 and 1.2<r.height<1.6:h.append([(r.x0+r.x1)/2,(r.y0+r.y1)/2])
        if 10.9<r.height<11.7 and 1.2<r.width<1.6:v.append([(r.x0+r.x1)/2,(r.y0+r.y1)/2])
    h=np.array(h);v=np.array(v);a=h[np.min(np.linalg.norm(h[:,None,:]-v[None,:,:],axis=2),axis=1)<.25]
    k=np.round((a-origin)/283.464);d=np.linalg.norm(a-origin-k*283.464,axis=1)
    a=a[d<.5];k=k[d<.5]
    coords=np.column_stack([-467050+50*k[:,1],-1118900+50*k[:,0]])
    fit=np.linalg.lstsq(np.column_stack([a,np.ones(len(a))]),coords,rcond=None)[0]
    res=np.linalg.norm(np.column_stack([a,np.ones(len(a))])@fit-coords,axis=1)
    assert len(a)==21 and res.max()<.02
    return fit,{'sha256':hashlib.sha256(Path(pdf.parent.name).read_bytes()).hexdigest(),'count':len(a),'rmsM':float(np.sqrt(np.mean(res**2))),'maxM':float(res.max()),'pdfToEPSG5514':fit.tolist(),'grid':[{'pdf':p.tolist(),'epsg5514':q.tolist()} for p,q in zip(a,coords)]}
d1=fitz.open(args.folder/'C101_2_Situace_SO_101.pdf');d2=fitz.open(args.folder/'C201_2_Situace_SO_201.pdf')
fit1,g1=register(d1[0],np.array([763.64,99.16]));fit2,g2=register(d2[0],np.array([763.40,99.16]))
groups={'R1':(5757,5797,107.3,36.12,7.43),'R4':(5883,5927,105.37,36.68,6.90),'R3':(5993,6039,104.97,38.,7.17),'R2':(6097,6145,105.86,38.,7.57),'detached_unclassified':(6227,6231,None,None,None)}
rows=[]
for name,(lo,hi,length,transition,height) in groups.items():
    tris=[];area=0.
    for d in d2[0].get_drawings():
        if not lo<=d['seqno']<=hi or tuple(round(v,3) for v in d.get('fill') or [])!=(.6,.902,1.):continue
        # The PDF represents this hatch as individually closed small triangles.
        # Degenerate two-edge subpaths are ignored, never triangulate a concavity.
        start=None;path=[]
        for item in d['items']:
            assert item[0]=='l'
            a=np.array([item[1].x,item[1].y]);b=np.array([item[2].x,item[2].y])
            if start is None:start=a;path=[a]
            elif np.linalg.norm(path[-1]-a)>.02:
                start=a;path=[a]
            path.append(b)
            if np.linalg.norm(start-b)<.02:
                if len(path)==4:
                    en=np.column_stack([np.array(path[:-1]),np.ones(3)])@fit2
                    tri=to_game(en);v=tri[1]-tri[0];w=tri[2]-tri[0];ar=abs(v[0]*w[1]-v[1]*w[0])*.5
                    if ar>1e-7:tris.append(tri.tolist());area+=ar
                start=None;path=[]
    a=np.asarray(tris).reshape(-1,2)
    rows.append({'id':name,'cadVectorSeq':[lo,hi],'trianglesXZ':tris,'areaM2':area,'boundsXZ':[a.min(0).tolist(),a.max(0).tolist()],'designWallLengthM':length,'designTransitionLengthM':transition,'designMaxHeightAboveRoadM':height})
result={'source':'Public M7 P19V00000006 item 9, C201-2 and C101-2 ZDS/PDPS 11/2018, Geoengineering G2218. Separate from estakada 48-051. Georeferenced design exterior fills, not verified present as-built or wall centerlines. Detached fill unclassified and must not install.','C101_2':g1,'C201_2':g2,'designLowerClearWidthM':[15.16,16.59],'designRampLaneWidthM':3.5,'designRampMinimumBetweenCurbsM':7.5,'walls':rows}
args.output.write_text(json.dumps(result,indent=2)+'\n')
for r in rows:print(r['id'],'triangles',len(r['trianglesXZ']),'area',r['areaM2'],'bounds',r['boundsXZ'])
print('grid RMS',g1['rmsM'],g2['rmsM'])
