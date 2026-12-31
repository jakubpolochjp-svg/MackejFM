"""Classify actual bounded low/missing upper road in fixed 5cm sections.
Do not fill high obstacles, an unbounded edge or any nonlocal opening."""
import json,sys,hashlib
from pathlib import Path
src=Path(sys.argv[1]); rows=json.loads(src.read_text()); out=[]
for r in rows:
 samples=r['samples']; i=0
 while i<len(samples):
  a=samples[i]
  if a[2] is not None and a[2]>=-17.24: i+=1; continue
  j=i
  while i<len(samples) and (samples[i][2] is None or samples[i][2]<-17.24):i+=1
  if not j or i==len(samples):continue
  l,b=samples[j-1],samples[i]; n=i-j
  if l[4]<.85 or b[4]<.85 or abs(l[2]-b[2])>.25 or max(l[2],b[2])>-16.75 or n>60:continue
  out.append({'s':r['s'],'side':-1,'gaps':[{'innerSupported':l,'outerSupported':b,'dropM':max(-17.-(x[2] if x[2] is not None else -25.) for x in samples[j:i]),'maxWidthM':abs(l[0]-b[0]),'missingSamples':samples[j:i]}],'isOpen':True})
data={'source':'Actual stage90d first-pass fixed cross sections, 2.5cm longitudinal/transverse; low/missing floor bounded by two same-grade surfaces. High obstacles and unbounded edges excluded.','candidate':'66ececc4ce807bc4841bacd90ea84f08f91492a0','rawProbeSHA256':hashlib.sha256(src.read_bytes()).hexdigest(),'qualifiedRows':len(out),'openRows':len(out),'missingSamples':sum(len(r['gaps'][0]['missingSamples']) for r in out),'qualified':out}
Path(__file__).with_name('rubik90_east_finer_evidence.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
print({k:v for k,v in data.items() if k!='qualified'})
