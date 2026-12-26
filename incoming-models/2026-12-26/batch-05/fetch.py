from urllib.request import urlopen
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
bbox=(-467225,-1117390,-467025,-1117190)
root='https://ags.cuzk.gov.cz/'
q=urlencode(dict(bbox=','.join(map(str,bbox)),bboxSR=5514,imageSR=5514,size='400,400',format='tiff',pixelType='F32',interpolation='RSP_NearestNeighbor',f='image'))
qort=urlencode(dict(bbox=','.join(map(str,bbox)),bboxSR=5514,imageSR=5514,size='1600,1600',format='png32',f='image'))
p=dict(service='wfs',version='2.0.0',request='getFeature',typeNames='Building',BBOX=','.join(map(str,bbox))+',urn:ogc:def:crs:EPSG::5514',srsName='urn:ogc:def:crs:EPSG::5514')
urls={'dmp.tif':root+'arcgis2/rest/services/dmp/ImageServer/exportImage?'+q,'dmr.tif':root+'arcgis/rest/services/3D/dmr5g/ImageServer/exportImage?'+q,'wfs.xml':'https://services.cuzk.cz/wfs/inspire-bu-wfs.asp?'+urlencode(p),'ortho.png':root+'arcgis1/rest/services/ORTOFOTO/MapServer/export?'+qort}
urls['adr.zip']='https://vdp.cuzk.gov.cz/vymenny_format/csv/20261130_OB_598003_ADR.csv.zip'
def get(k):
 if not Path(k).exists():
  with urlopen(urls[k],timeout=20) as fd:Path(k).write_bytes(fd.read())
with ThreadPoolExecutor() as e: list(e.map(get,urls))
