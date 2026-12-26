from pathlib import Path
import json
p=Path('3529');raw=json.load(open(p/'roof-preliminary-next.json'));d=json.load(open(p/'roof-dormer-preliminary.json'));z=raw['zones'][0];z.update(mode='garageDormer',thresholdX=-4.5,thresholdY=-4.15,planes=d['mainGable']+d['garageGable']+d['dormerCandidate'],groups=[2,2,4]);raw['candidateOnly']=False;raw['limitations']='Native roof fit + photo-informed dormer setback; exact dimensions approximate.';(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
p=Path('3822');raw=json.load(open(p/'roof-preliminary-next.json'));raw['candidateOnly']=False;raw['limitations']='Roof fit with low rear projection, legal footprint preserved; front white portal approximate, no undocumented entry.';z=raw['zones'][0];z['mode']='stepYLow';(p/'roof-fit-east.json').write_text(json.dumps(raw,indent=2))
s=Path('merge-roof-next.py').read_text().replace('[3446,3915,3520,3522]','[3529,3822]').replace('{3446:.36,3915:.29,3520:.31,3522:.34}','{3529:.27,3822:.19}')
s=s.replace("  if z['mode']=='stepY':return",'''  if z['mode']=='garageDormer':
   if q[0]<z['thresholdX']:return 2+int(np.argmin(v[2:4]))
   j=int(np.argmin(v[:2]));k=4+int(np.argmin(v[4:]))
   return k if q[1]>z['thresholdY'] and v[k]>v[j] else j
  if z['mode']=='stepYLow':return 2 if q[1]<z['thresholdY'] else int(np.argmin(v[:2]))
  if z['mode']=='stepY':return''')
a=s.index(" if z['mode']=='stepY':\n");b=s.index(' groups={}',a)
s=s[:a]+''' for key,axis in [('thresholdX',0),('thresholdY',1)]:
  if key not in z:continue
  t=z[key];line=LineString([(t,-1000),(t,1000)] if axis==0 else [(-1000,t),(1000,t)]);polys=[v for q in polys for v in (split(q,line).geoms if q.intersects(line) else [q]) if v.area>1e-9]
'''+s[b:]
Path('merge-roof-complex.py').write_text(s)
s=Path('tex-next.py').read_text();a=s.index('spec=');b=s.index('\nfor cp,',a);s=s[:a]+"spec={3529:([222,205,177],[150,128,105],[114,77,64],[219,208,184]),3822:([231,230,224],[152,151,145],[70,73,76],[220,219,214])}"+s[b:];s=s.replace('if cp in (3915,):\n  im=Image.new','if cp in (3822,):\n  im=Image.new');Path('tex-complex.py').write_text(s)
s=Path('build-next.py').read_text()
s=s.replace(" if z['mode']=='stepY':return",''' if z['mode']=='garageDormer':
  if q.x<z['thresholdX']:return 2+int(np.argmin(vals[2:4]))
  j=int(np.argmin(vals[:2]));k=4+int(np.argmin(vals[4:]))
  return k if q.y>z['thresholdY'] and vals[k]>vals[j] else j
 if z['mode']=='stepYLow':return 2 if q.y<z['thresholdY'] else int(np.argmin(vals[:2]))
 if z['mode']=='stepY':return''')
a=s.index("  if z['mode']=='stepY' and abs(t.y)");b=s.index("  for q in z['r']:",a)
s=s[:a]+'''  for attr,idx in [('thresholdX',0),('thresholdY',1)]:
   if attr in z and abs(t[idx])>1e-8:
    xx=(z[attr]-a[idx])/t[idx]
    if 1e-7<xx<l-1e-7:xs.append(xx)
'''+s[b:]
a=s.index(" if z['mode']=='stepY' and abs(b.y-a.y)");b=s.index(' for ln in z',a)
s=s[:a]+''' for attr,idx in [('thresholdX',0),('thresholdY',1)]:
  if attr in z and abs(b[idx]-a[idx])>1e-8:
   tt=(z[attr]-a[idx])/(b[idx]-a[idx])
   if 0.<tt<1.:ts.append(tt)
'''+s[b:]
# add opening details after geometry setup
a=s.index('if cp==3446:\n plinth=');b=s.index('else:raise ValueError(cp)',a)
s=s[:a]+'''if cp==3529:
 plinth=B+.25;seen={1,2,3,4,5,6,7}
 add(1,.50,2.88,B+.08,B+2.35,'garage',1)
 add(5,.50,1.08,B+.10,B+2.36,'entry',1)
 add(7,.25,.64,B+1.00,B+2.40,'window',1)
 add(7,.48,.65,B+1.00,B+2.40,'window',1)
 add(7,.72,.69,B+1.00,B+2.40,'window',1)
elif cp==3822:
 plinth=B+.25;seen={3,4,5,6}
 add(3,.32,.72,B+1.14,B+2.72,'window',1)
 add(3,.69,.74,B+1.14,B+2.72,'window',1)
 add(3,.51,.38,B+5.4,B+5.90,'window',1)
 add(4,.25,2.35,B+1.20,B+2.74,'window',2)
 add(4,.75,2.35,B+1.20,B+2.74,'window',2)
 add(6,.25,3.15,B+.08,B+2.46,'garage',1)
 add(6,.72,1.92,B+.10,B+2.38,'window',2)
'''+s[b:]
s=s.replace("m=('brickfront' if cp==3590", "m=('brickfront' if cp==3822 and k0 in (3,4) else 'brickfront' if cp==3590")
s=s.replace(" if k in seen and z<pl:return 'plinthwarm'"," if cp==3822 and k in (3,4):return 'brickfront'\n if k in seen and z<pl:return 'plinthwarm'")
s=s.replace("frame='framewhite' if cp in (3446,3520) else 'framebrown'","frame='framewhite' if cp==3822 and k0==6 else 'framebrown'")
s=s.replace("if cp==3915:colors.update", "if cp==3822:colors.update({'garagebrown':(.18,.19,.20),'framebrown':(.10,.12,.13),'fascia':(.14,.15,.16)})\nif cp==3915:colors.update")
# add exact step-seal between adjacent winning planes; include windows directly in dormer-front seam
a=s.index('if cp==3446:\n pass');b=s.index('for k in ({3446:',a)
s=s[:a]+'''if cp==3529:
 chimney(4.5,.20,.43,.48,.66)
 rooflight(-1.35,-2.35,.72,1.12);rooflight(-2.40,-2.28,.72,1.12)
 # Build the two photographed dormer openings into the vertical face at the roof setback.
 z=Z[0];yy=z['thresholdY']
 def low(x):return min(value(Vector((x,yy)),p) for p in z['P'][:2])
 def high(x):return max(low(x),min(value(Vector((x,yy)),p) for p in z['P'][4:]))-.14
 xs=[float(x) for x in np.linspace(-.8,5.6,130)]
 good=[x for x in xs if high(x)>low(x)+.001]
 x0,x1=min(good),max(good);wins=[]
 for xx in (1.86,2.72):
  l,r=xx-.30,xx+.30;lo=max(low(l),low(r))+.08;hi=min(high(l),high(r))-.07
  assert hi-lo>.37,(lo,hi);wins.append((l,r,lo,hi))
 breaks=[x0,x1]+[x for l,r,_,_ in wins for x in (l,r)]
 for ln in z['lines']:
  if abs(ln[0])>1e-8:
   x=-(ln[1]*yy+ln[2])/ln[0]
   if x0<x<x1:breaks.append(x)
 def P(x,h,off=0):return Q(Vector((x,yy+off)),h)
 for aa,bb in zip(sorted(set(breaks)),sorted(set(breaks))[1:]):
  mid=(aa+bb)/2;win=next((v for v in wins if v[0]<mid<v[1]),None)
  if win:
   _,_,lo,hi=win
   quad(P(aa,low(aa)),P(bb,low(bb)),P(bb,lo),P(aa,lo),'beige')
   quad(P(aa,hi),P(bb,hi),P(bb,high(bb)),P(aa,high(aa)),'beige')
  else:quad(P(aa,low(aa)),P(bb,low(bb)),P(bb,high(bb)),P(aa,high(aa)),'beige')
 for l,r,lo,hi in wins:
  for xx in (l,r):quad(P(xx,lo),P(xx,hi),P(xx,hi,.12),P(xx,lo,.12),'beige')
  for hh in (lo,hi):quad(P(l,hh),P(r,hh),P(r,hh,.12),P(l,hh,.12),'beige')
  quad(P(l,lo,.12),P(r,lo,.12),P(r,hi,.12),P(l,hi,.12),'framebrown')
  quad(P(l+.04,lo+.04,.105),P(r-.04,lo+.04,.105),P(r-.04,hi-.04,.105),P(l+.04,hi-.04,.105),'glass2')
  checks.append((P((l+r)/2,(lo+hi)/2,-.34),V,.105,'dormer-window',.34))
elif cp==3822:
 chimney(3.0,.38,.45,.52,.62);dish(-2.8,.40)
 # Opaque insert between the two positively documented horizontal window groups.
 k=4;ss=L[k]*.5;rect(k,ss-.68,ss+.68,B+1.20,B+2.74,.008,'steel')
'''+s[b:]
s=s.replace('{3446:[2],3915:[3,4],3520:[0],3522:[9,11]}','{3529:[1,5,7],3822:[4,6]}')
# step seals from exact eave polygon intersections
a=s.index('floor=min(')
s=s[:a]+'''# Close discontinuous step seams of the fitted roofs. A separate front dormer face is handled below.
if cp in (3529,3822):
 z=Z[0];idx=0 if cp==3529 else 1;tt=z['thresholdX' if idx==0 else 'thresholdY'];other=1-idx
 vals=[]
 for aa,bb in zip(M,M[1:]+M[:1]):
  if (aa[idx]-tt)*(bb[idx]-tt)<0:vals.append(aa[other]+(bb[other]-aa[other])*(tt-aa[idx])/(bb[idx]-aa[idx]))
 def vec(s):return Vector((tt,s) if idx==0 else (s,tt))
 for aa,bb in zip(sorted(vals)[::2],sorted(vals)[1::2]):
  ss=[aa,bb]
  for ln in z['lines']:
   if abs(ln[other])>1e-9:
    v0=-(ln[idx]*tt+ln[2])/ln[other]
    if aa<v0<bb:ss.append(v0)
  for l,r in zip(sorted(set(ss)),sorted(set(ss))[1:]):
   q,w=vec(l),vec(r);mid=(q+w)/2;shift=Vector((.0001,0) if idx==0 else (0,.0001))
   j,k=which(z,mid-shift),which(z,mid+shift)
   a1,b1=value(q,z['P'][j]),value(w,z['P'][j]);a2,b2=value(q,z['P'][k]),value(w,z['P'][k])
   if max(abs(a1-a2),abs(b1-b2))>1e-6:quad(Q(q,a1),Q(w,b1),Q(w,b2),Q(q,a2),'neutral')
'''+s[a:]
s=s.replace('{3446:22,3915:23,3520:21,3522:22}','{3529:25,3822:29}').replace('cp in (3446,3915,3520) else','cp in (3822,) else')
Path('build-complex.py').write_text(s)
