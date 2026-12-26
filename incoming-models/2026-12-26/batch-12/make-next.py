from pathlib import Path
import json
cps=[3446,3915,3520,3522]
for cp in cps:
 p=Path(str(cp));d=json.loads((p/'roof-preliminary-next.json').read_text());d['candidateOnly']=False;d['limitations']='Native roof fit, visible facade source, occluded sides neutral; not a measured complete building.';(p/'roof-fit-east.json').write_text(json.dumps(d,indent=2))
s=Path('merge-roof-dale.py').read_text().replace('[3608,3574,3459,3876,3830]','[3446,3915,3520,3522]').replace('{3608:.27,3574:.24,3459:.34,3876:.22,3830:.20}','{3446:.36,3915:.29,3520:.31,3522:.34}')
Path('merge-roof-next.py').write_text(s)
s=Path('tex-dale.py').read_text()
a=s.index('spec=');b=s.index('\nfor cp,',a)
s=s[:a]+"spec={3446:([235,219,159],[168,145,112],[126,61,40],[236,229,205]),3915:([237,236,230],[168,167,160],[76,79,80],[220,219,212]),3520:([235,207,129],[167,137,103],[56,56,58],[225,216,185]),3522:([224,211,182],[160,140,111],[127,74,55],[222,210,187])}"+s[b:]
s=s.replace('if cp in (3830,):\n  im=Image.new','if cp in (3915,):\n  im=Image.new');Path('tex-next.py').write_text(s)
s=Path('build-zatisi-dale.py').read_text()
a=s.index('if cp==3608:\n plinth=');b=s.index('else:raise ValueError(cp)',a)
s=s[:a]+'''if cp==3446:
 plinth=B+.32;seen={2}
 add(2,.22,1.48,B+1.07,B+2.55,'window',2)
 add(2,.50,.70,B+1.42,B+2.57,'window',1)
 add(2,.78,1.47,B+1.07,B+2.55,'window',2)
 add(2,.30,1.16,B+4.07,B+5.52,'gridwhite',2)
 add(2,.70,1.16,B+4.07,B+5.52,'gridwhite',2)
elif cp==3915:
 plinth=B+.24;seen={3,4}
 add(3,.25,1.45,B+1.03,B+2.56,'shutter',1)
 add(3,.72,1.45,B+1.03,B+2.56,'shutter',1)
 add(4,.25,1.03,B+1.83,B+2.47,'shutter',1)
elif cp==3520:
 plinth=B+.23;seen={0}
 add(0,.47,.86,B+1.33,B+2.53,'window',1)
 add(0,.19,1.67,B+1.13,B+2.57,'window',2)
elif cp==3522:
 plinth=B+.23;seen={9,10,11}
 add(9,.5,2.77,B+.10,B+2.35,'garage',1)
 add(11,.72,1.30,B+.96,B+2.40,'window',2)
 add(11,.36,.91,B+3.46,B+5.12,'french',1)
 add(11,.68,.91,B+3.46,B+5.12,'french',1)
'''+s[b:]
s=s.replace("frame='framebrown'","frame='framewhite' if cp in (3446,3520) else 'framebrown'")
s=s.replace("  else:\n   rect(k0,l,r,c,d,-dep,frame)\n   for i in range(n):","""  elif kind=='shutter':
   rect(k0,l,r,c,d,-dep,'black')
   rect(k0,l+.05,r-.05,c+.055,d-.05,-dep+.014,'darkwood')
   for zz in np.linspace(c+.10,d-.10,max(3,round((d-c)/.075))):
    rect(k0,l+.065,r-.065,zz-.007,zz+.007,-dep+.019,'fascia')
   checks.append((p(k0,l+(r-l)*.31,c+(d-c)*.37,.34),-(U*N[k0].x+V*N[k0].y),dep-.014,'shutter',.34))
  else:
   rect(k0,l,r,c,d,-dep,frame)
   for i in range(n):""")
s=s.replace("    if kind=='wide' and",'''    if kind=='gridwhite':
     for zz in (c+(d-c)/3,c+2*(d-c)/3):rect(k0,a+.045,b-.045,zz-.013,zz+.013,-dep+.024,frame)
    if kind=='wide' and''')
s=s.replace("   else:box(k0,l-.035,r+.035,c-.045,c-.012,-.02,.04,'trim')","""   elif kind=='french':
    for zz in np.linspace(c+.12,c+.96,5):box(k0,l-.07,r+.07,zz-.025,zz+.025,.095,.15,'woodwarm')
    for ss in (l-.065,r+.065):box(k0,ss-.025,ss+.025,c+.06,c+1.0,.085,.16,'woodwarm')
   else:box(k0,l-.035,r+.035,c-.045,c-.012,-.02,.04,'trim')""")
# assure ray hits glass rather than rail
s=s.replace("(.73 if kind=='balcony' else .36)", "(.73 if kind in ('balcony','french') else .36)")
a=s.index('if cp==3608:\n # Two actual');b=s.index('for k in ({3608:',a)
s=s[:a]+'''if cp==3446:
 pass
elif cp==3915:
 metalFlue(-1.6,.6,.095,.72)
 # Wooden rafter ends, visible beneath front eaves.
 for k in (3,4):
  for ss in np.linspace(.20,L[k]-.20,round(L[k]/.62)):
   top=wallH(k,ss)
   box(k,ss-.045,ss+.045,top-.16,top-.06,-.035,.25,'woodwarm')
elif cp==3520:
 for xx in (-2.8,-.4,2.12):rooflight(xx,2.55,.76,1.27)
 chimney(-1.8,-.2,.39,.45,.72);chimney(1.6,.13,.42,.49,.64)
 # Only the positively observed canopy; entry below remains neutral.
 k=0;ss=L[k]*.79
 a,b=p(k,ss-.72,B+2.67,.01),p(k,ss+.72,B+2.67,.01)
 c,d=p(k,ss-.72,B+2.55,.72),p(k,ss+.72,B+2.55,.72)
 e,f=p(k,ss,B+3.12,.01),p(k,ss,B+3.04,.72)
 quad(a,c,f,e,'roofmetal');quad(e,f,d,b,'roofmetal')
 mesh([c,d,f],[(0,1,2)],'darkwood')
elif cp==3522:
 chimney(1.6,1.15,.42,.47,.65)
 k=9;ss=L[k]*.5
 # Brown double garage door leaf seam.
 rect(k,ss-.012,ss+.012,B+.15,B+2.30,-.195,'groove')
 for k in (9,10,11):
  for ss in np.linspace(.18,L[k]-.18,max(2,round(L[k]/.65))):
   top=wallH(k,ss)
   box(k,ss-.047,ss+.047,top-.15,top-.065,-.025,.28,'woodwarm')
'''+s[b:]
s=s.replace('{3608:[1,3,15],3574:[0,2,10],3459:[0,1],3876:[2,3,5],3830:[2]}','{3446:[2],3915:[3,4],3520:[0],3522:[9,11]}')
s=s.replace("{3608:28,3574:20,3459:24,3876:23,3830:26}","{3446:22,3915:23,3520:21,3522:22}")
s=s.replace("cp in (3608,3830) else","cp in (3446,3915,3520) else")
s=s.replace("if cp==3303:colors.update", "if cp==3915:colors.update({'darkwood':(.05,.055,.06),'fascia':(.11,.12,.13)})\nif cp==3303:colors.update")
Path('build-next.py').write_text(s)
