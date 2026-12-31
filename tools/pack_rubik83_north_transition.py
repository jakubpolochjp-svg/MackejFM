"""Conservative source-derived north approach continuation, visual material only.
Native public CUZK ortho reference was registered into the existing EPSG5514
game transform; the acquisition date is not verified. The shadow-obscured
outer curb and joining side street are deliberately NOT reconstructed.
No pixels of the reference are distributed. Image-derived conservative
interior waypoints are listed below, not survey coordinates.
"""
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
P=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior=P/'tools/rubik80_north_road_mask_qa.json';a=json.loads(prior.read_text())
oldp=P/'world/rubik80_north_road_mask.fm';old=np.asarray(Image.open(oldp));assert sha(oldp)==a['maskSHA256']
# z, conservatively INSIDE readily identifiable paved area; no inferred curb.
# Northernmost shadow / branch is excluded. More inset than the visible paint.
samples=np.array([[216.,501.35,511.45],[218.,501.45,512.05],[220.,501.70,512.55],
                  [223.,502.05,513.35],[226.,502.65,514.25],[229.,503.35,515.30],
                  [232.,503.95,516.60],[233.,504.15,517.15]])
cad=np.array(a['bounds'])
# The new contribution may overlap the exact source CAD region, but never
# exceed its line boundaries from z=233 onward.
origin=np.array([496.,214.]);size=np.array([35.,47.]);scale=8
w,h=(size*scale).astype(int);nx=origin[0]+(np.arange(w)+.5)/scale;nz=origin[1]+(np.arange(h)+.5)/scale
mask=np.zeros((h,w),dtype=np.uint8);ox,oz=np.rint((np.array(a['originXZ'])-origin)*scale).astype(int)
oh,ow=old.shape;mask[oz:oz+oh,ox:ox+ow]=old
before=mask.copy();rows=[]
def sm(t):
    t=np.clip(t,0.,1.);return t*t*(3.-2*t)
for i,z in enumerate(nz):
    if not 216<=z<235:continue
    if z<233:
        lo,hi=np.interp(z,samples[:,0],samples[:,1]),np.interp(z,samples[:,0],samples[:,2])
    else:
        lo,hi=np.interp(z,cad[:,0],cad[:,1])+.18,np.interp(z,cad[:,0],cad[:,2])-.18
    edge=np.minimum(nx-lo,hi-nx)
    new=np.rint(sm(edge/.30)*sm((z-216)/2.)*sm((235-z)/1.0)*255).astype('uint8')
    mask[i]=np.maximum(mask[i],new)
    rows.append([float(z),float(lo),float(hi)])
assert np.all(mask>=before) and np.array_equal(mask[nz>=235],before[nz>=235])
p=P/'world/rubik83_north_transition_mask.fm'
Image.fromarray(mask,'L').save(p,format='PNG')
delta=(mask.astype(float)-before.astype(float))/255.
report={'source':'Public CUZK ORTOFOTO native registered reference retrieved 2026-12-31, acquisition date not established, conservative manually measured visible paved interior (not curb/as-built), plus exact C401.02 overlap. No orthophoto pixels distributed. C201.02 does not extend farther north than C401.02.',
 'sourceURL':'https://ags.cuzk.gov.cz/arcgis1/rest/services/ORTOFOTO/MapServer/export',
 'sourceRequest':{'bbox':[-466920,-1118882,-466830,-1118785],'bboxSR':5514,'imageSR':5514,'size':[720,776],'format':'jpg','f':'image'},
 'sourceReferenceSHA256':'2b93f7fa4a219301dd623a61e93664fb2079103a2d6b683080ff935956b88bfe',
 'registrationSHA256':sha(P/'tools/rubik49_user_evidence.json'),
 'existingReportSHA256':sha(prior),'existingMaskSHA256':sha(oldp),
 'maskSHA256':sha(p),'originXZ':origin.tolist(),'sizeM':size.tolist(),
 'pixelSizeM':1/scale,'pixels':[int(w),int(h)],'sourceInteriorWaypointsXZ':samples.tolist(),
 'zRange':[216,235],'newWeightedAreaM2':float(delta.sum()/scale**2),
 'changedPixels':int((delta>0).sum()),'bounds':rows,
 'oldMaskCoverageNeverReduced':True,'oldMaskAtOrSouthOf235Exact':True}
(P/'tools/rubik83_north_transition_qa.json').write_text(json.dumps(report,indent=2)+'\n')
print({k:v for k,v in report.items() if k!='bounds'})
