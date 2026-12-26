from pathlib import Path
import json
cps=[3536,3804,3630,1785]
for cp in cps:
 p=Path(str(cp));r=json.load(open(p/'roof-preliminary-candidates.json'));R=r['ring']
 if cp==1785:
  f=json.load(open(p/'roof-dormer-east.json'));z=dict(name='cross gable with street-facing documented shed dormer',ring=R,planes=f['planes'],mode='crossShed',thresholdY=f['thresholdY'],rearThreshold=f['rearThreshold'],groups=[2,2,4]);fit=dict(p90=f['p90'],max=f['max'],p50=f['p50'])
 else:
  f=next(m for m in r['models'] if m['type']=={3536:'hip',3804:'mono',3630:'gableY'}[cp]);z=dict(name=f['type'],ring=R,planes=f['planes'],mode='min',groups=[len(f['planes'])]);fit={k:f[k] for k in ('P50','P90','max')}
 (p/'roof-fit-east.json').write_text(json.dumps(dict(candidateOnly=False,zones=[z],seams=[],fit=fit,limitations='Photo-informed roof envelope, native point fit, hidden areas neutral.'),indent=2))
s=Path('merge-roof-complex.py').read_text().replace('[3822]','[3536,3804,3630,1785]').replace('{3529:.27,3822:.19}','{3536:.31,3804:.06,3630:.25,1785:.30}')
s=s.replace("  if z['mode']=='garageDormer':",'''  if z['mode']=='crossShed':
   ids=[int(np.argmin(v[:2]))]
   if q[1]>z['rearThreshold']:ids.append(2+int(np.argmin(v[2:4])))
   if q[1]>z['thresholdY']:ids.append(4+int(np.argmin(v[4:])))
   return max(ids,key=lambda i:v[i])
  if z['mode']=='garageDormer':''')
s=s.replace("('thresholdYHigh',1)]","('thresholdYHigh',1),('rearThreshold',1)]")
Path('merge-roof-east-next.py').write_text(s)
s=Path('tex-next.py').read_text();a=s.index('spec=');b=s.index('\nfor cp,',a);s=s[:a]+"spec={3536:([225,162,94],[162,133,103],[82,86,84],[214,183,146]),3804:([222,224,225],[113,118,123],[80,82,84],[130,131,129]),3630:([207,221,196],[153,151,131],[82,81,79],[224,219,199]),1785:([171,177,150],[157,152,127],[124,66,47],[219,215,155])}"+s[b:];s=s.replace('if cp in (3915,):\n  im=Image.new','if cp in (3804,):\n  im=Image.new')
# woodface diagonal grain impression on the photographed dormer only
s=s.replace("if nm=='woodface' and cp in (3830,):","if nm=='woodface' and cp in (1785,):")
Path('tex-east-next.py').write_text(s)
s=Path('build-next.py').read_text()
s=s.replace(" if z['mode']=='stepY':return",''' if z['mode']=='crossShed':
  ids=[int(np.argmin(vals[:2]))]
  if q.y>z['rearThreshold']:ids.append(2+int(np.argmin(vals[2:4])))
  if q.y>z['thresholdY']:ids.append(4+int(np.argmin(vals[4:])))
  return max(ids,key=lambda i:vals[i])
 if z['mode']=='stepY':return''')
a=s.index("  if z['mode']=='stepY' and abs(t.y)");b=s.index("  for q in z['r']:",a)
s=s[:a]+'''  for attr,idx in [('thresholdY',1),('rearThreshold',1)]:
   if attr in z and abs(t[idx])>1e-8:
    xx=(z[attr]-a[idx])/t[idx]
    if 1e-7<xx<l-1e-7:xs.append(xx)
'''+s[b:]
a=s.index(" if z['mode']=='stepY' and abs(b.y-a.y)");b=s.index(' for ln in z',a)
s=s[:a]+''' for attr,idx in [('thresholdY',1),('rearThreshold',1)]:
  if attr in z and abs(b[idx]-a[idx])>1e-8:
   tt=(z[attr]-a[idx])/(b[idx]-a[idx])
   if 0.<tt<1.:ts.append(tt)
'''+s[b:]
# Adjust skin palette for known dark brown trim and facade horizontal belt.
s=s.replace("if cp==3915:colors.update", "if cp==3804:colors.update({'framebrown':(.09,.11,.13),'fascia':(.13,.14,.15),'garagebrown':(.16,.18,.19),'darkwood':(.14,.16,.17)})\nif cp==1785:colors.update({'framebrown':(.45,.26,.12),'fascia':(.15,.16,.15)})\nif cp==3915:colors.update")
a=s.index('if cp==3446:\n plinth=');b=s.index('else:raise ValueError(cp)',a)
s=s[:a]+'''if cp==3536:
 plinth=B+.25;seen={0,1,2,3,4,5,6}
 add(0,.51,1.30,B+.92,B+2.35,'window',2)
 add(1,.51,.51,B+1.50,B+2.34,'window',1)
 add(3,.51,.91,B+.08,B+2.39,'entry',1)
 add(5,.50,.48,B+1.48,B+2.38,'window',1)
 add(6,.50,1.21,B+.94,B+2.39,'window',1)
elif cp==3804:
 plinth=B+.32;seen={0,2,3}
 add(0,.22,1.71,B+4.45,B+5.73,'window',2)
 add(0,.78,1.70,B+4.45,B+5.73,'window',2)
 add(0,.53,1.62,B+.11,B+2.58,'window',2)
 add(2,.22,1.65,B+4.45,B+5.73,'window',2)
 add(2,.70,.78,B+1.48,B+2.12,'window',1)
 add(3,.18,.69,B+4.63,B+5.39,'window',1)
 add(3,.36,.78,B+4.63,B+5.39,'window',1)
 add(3,.84,1.55,B+4.46,B+5.73,'window',2)
elif cp==3630:
 plinth=B+.17;seen={4}
 add(4,.26,1.02,B+.08,B+2.27,'entry',1)
 add(4,.42,.55,B+1.32,B+2.04,'window',1)
 add(4,.54,.99,B+.10,B+2.29,'entry',1)
 add(4,.69,.97,B+1.36,B+2.10,'window',1)
 add(4,.94,.46,B+.17,B+2.10,'window',1)
elif cp==1785:
 plinth=B+.28;seen={1}
 add(1,.20,1.28,B+1.04,B+2.64,'window',1)
 add(1,.49,1.38,B+1.08,B+2.64,'window',1)
 add(1,.78,1.33,B+1.00,B+2.65,'window',1)
'''+s[b:]
s=s.replace(" if cp==3459 and k in seen",''' if cp==3804:
  if k in (0,2) and B+4.45<z<B+5.73:return 'trim'
  if k==3 and B<z<B+2.65:return 'plinthwarm'
 if cp==1785 and k==1 and any(abs(s-L[k]*t)<.88 for t in (.20,.49,.78)) and z>pl:return 'trim'
 if cp==3459 and k in seen''')
s=s.replace(" if cp==3608 and k0==3:pts="," if cp==1785 and k0==1:pts=sorted(set(pts+[L[k0]*t+off for t in (.20,.49,.78) for off in (-.88,.88)]))\n if cp==3608 and k0==3:pts=")
s=s.replace("for x in [plinth]+","for x in [plinth]+([B+4.45,B+5.73,B+2.65] if cp==3804 else [])+")
s=s.replace("   elif cp==3574:\n    rect(k0,l+.13","   elif cp==3630 and l>L[k0]*.45:\n    for zz in np.linspace(c+.39,d-.35,3):rect(k0,l+.32,r-.32,zz-.095,zz+.095,-dep+.028,'glass2')\n   elif cp==3574:\n    rect(k0,l+.13")
# adjust checks on glazed door if ray intersects darkwood or glass; existing tolerance 0.052 covers
a=s.index('if cp==3446:\n pass');b=s.index('for k in ({3446:',a)
s=s[:a]+'''if cp==3536:
 chimney(.7,.6,.36,.40,.65);metalFlue(-2,.55,.09,.43);dish(-.8,1.08);antenna(-.8,.85)
elif cp==3804:
 chimney(-2.2,-.55,.47,.47,.63)
 # Low parapet/edge trim documented, height fitted from native surface.
 for k in range(len(R)):
  a,b=R[k],R[(k+1)%len(R)];z0,z1=hfull(a),hfull(b)
  quad(Q(a,z0),Q(b,z1),Q(b,z1+.08),Q(a,z0+.08),'fascia')
elif cp==3630:
 chimney(.50,-.20,.37,.45,.60);dish(3.2,.3);metalFlue(-2.1,1.4,.08,.45)
 k=4;ss=L[k]*.54;steps(k,ss-.55,ss+.55,B+.1)
elif cp==1785:
 chimney(-2.70,-1.25,.42,.5,.75);chimney(1.7,-1.3,.42,.5,.68);dish(-2.70,-.92);antenna(-2.72,-1.1)
 # Fit a separate timber dormer front, cut four actual glazed openings, preserve the lower eave.
 z=Z[0];yy=z['thresholdY']
 def low(x):return min(value(Vector((x,yy)),p) for p in z['P'][:2])
 def high(x):return max(low(x),min(value(Vector((x,yy)),p) for p in z['P'][4:]))-.14
 xs=[float(x) for x in np.linspace(-9,9,500)];good=[x for x in xs if high(x)>low(x)+.001];x0,x1=min(good),max(good);wins=[]
 for xx in (-1.68,-.58,1.16,2.25):
  l,r=xx-.48,xx+.48;lo=max(low(l),low(r))+.08;hi=min(high(l),high(r))-.07
  assert hi-lo>.45,(lo,hi);wins.append((l,r,lo,hi))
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
   quad(P(aa,low(aa)),P(bb,low(bb)),P(bb,lo),P(aa,lo),'woodface')
   quad(P(aa,hi),P(bb,hi),P(bb,high(bb)),P(aa,high(aa)),'woodface')
  else:quad(P(aa,low(aa)),P(bb,low(bb)),P(bb,high(bb)),P(aa,high(aa)),'woodface')
 for l,r,lo,hi in wins:
  for xx in (l,r):quad(P(xx,lo),P(xx,hi),P(xx,hi,.12),P(xx,lo,.12),'woodface')
  for hh in (lo,hi):quad(P(l,hh),P(r,hh),P(r,hh,.12),P(l,hh,.12),'woodface')
  quad(P(l,lo,.12),P(r,lo,.12),P(r,hi,.12),P(l,hi,.12),'framebrown')
  quad(P(l+.04,lo+.04,.105),P(r-.04,lo+.04,.105),P(r-.04,hi-.04,.105),P(l+.04,hi-.04,.105),'glass2')
  checks.append((P((l+r)/2,(lo+hi)/2,-.34),V,.105,'dormer-window',.34))
 # seal tiny rear ridge step between actual winning planes within legal roof
 yy=z['rearThreshold'];vals=[]
 for aa,bb in zip(M,M[1:]+M[:1]):
  if (aa.y-yy)*(bb.y-yy)<0:vals.append(aa.x+(bb.x-aa.x)*(yy-aa.y)/(bb.y-aa.y))
 for aa,bb in zip(sorted(vals)[::2],sorted(vals)[1::2]):
  ss=[aa,bb]
  for ln in z['lines']:
   if abs(ln[0])>1e-9:
    x=-(ln[1]*yy+ln[2])/ln[0]
    if aa<x<bb:ss.append(x)
  for l,r in zip(sorted(set(ss)),sorted(set(ss))[1:]):
   q,w=Vector((l,yy)),Vector((r,yy));mid=(q+w)/2;shift=Vector((0,.0001));j,k=which(z,mid-shift),which(z,mid+shift)
   a1,b1=value(q,z['P'][j]),value(w,z['P'][j]);a2,b2=value(q,z['P'][k]),value(w,z['P'][k])
   if max(abs(a1-a2),abs(b1-b2))>1e-6:quad(Q(q,a1),Q(w,b1),Q(w,b2),Q(q,a2),'neutral')
'''+s[b:]
s=s.replace('{3446:[2],3915:[3,4],3520:[0],3522:[9,11]}','{3536:[0,1,2,3,4,5,6],3804:[],3630:[4],1785:[1]}')
s=s.replace('{3446:22,3915:23,3520:21,3522:22}','{3536:24,3804:23,3630:28,1785:31}')
s=s.replace('cp in (3446,3915,3520) else','cp in (3536,3804,3630) else')
Path('build-east-next.py').write_text(s)
