"""Generate narrow design-derived vertical joint shader stations. Preserve
geometry, collisions and all existing road/marking materials."""
from pathlib import Path
import json,re
P=Path(__file__).resolve().parents[1]
d=json.loads((P/'tools/rubik61_working_joints.json').read_text())
p=P/'rubik49_concrete.gdshader';s=p.read_text()
# Replace only the earlier arbitrary repeating seam. The generated marker can
# be regenerated independently from the public vector analysis.
f='''// BEGIN PDPS WORKING JOINTS
float pdps_joint_distance(vec2 pos){
	vec2 axis=normalize(vec2(.932,-.363));
	vec2 local=pos-vec2(538.,295.);
	float station=dot(local,axis);
	float side=dot(local,vec2(-axis.y,axis.x));
	float nearest=999.;
'''
for row in d['walls']:
 lo,hi=row['stationBoundsM'];a,b=row['normalBoundsM']
 # Narrow spatial classification from documented envelope; one metre margin
 # allows the known small visual/plan shift, not an unrestricted shader stripe.
 f+=f'\tif (station>{lo-0.2:.5f} && station<{hi+0.2:.5f} && side>{a-1:.5f} && side<{b+1:.5f}){{ // {row["wall"]}\n'
 for r in row['joints']:f+=f'\t\tnearest=min(nearest,abs(station-({r["projectedStationM"]:.6f})));\n'
 f+='\t}\n'
f+='''	return nearest;
}
// END PDPS WORKING JOINTS
'''
if '// BEGIN PDPS WORKING JOINTS' in s:
 s=re.sub(r'// BEGIN PDPS WORKING JOINTS.*?// END PDPS WORKING JOINTS\n',lambda _:f,s,flags=re.S)
else:
 s=s.replace('uniform bool soffit=false;','uniform bool soffit=false;\nuniform bool wall_joint_design=false;')
 s=s.replace('void vertex()',f+'void vertex()')
 s=s.replace('''	float grey=.34+(broad-.5)*.045+(fine-.5)*.055+(aggregate-.5)*.035;
	// Narrow, subtle expansion joints along the actual Hlavni trida direction.
	float axis=dot(wp.xz,vec2(.931,-.364));
	float seam=1.-smoothstep(.007,.023,abs(fract(axis/4.2)-.5));
	grey-=seam*.045*(1.-abs(wn.y));''','''	float grey=.34+(broad-.5)*.045+(fine-.5)*.055+(aggregate-.5)*.035;
	if(wall_joint_design){
		// Smooth floated shotcrete, no arbitrary periodic panel grid.
		// Procedural vertical streak variation, no original photo pixels.
		float streak=noise3(vec3(wp.x*1.35,wp.y*.16,wp.z*1.35));
		grey=.34+(broad-.5)*.085+(fine-.5)*.072+(aggregate-.5)*.028+(streak-.5)*.095;
		float dist=pdps_joint_distance(wp.xz);
		// 20mm actual design width with approximate pixel coverage anti-aliasing.
		// No geometric trench is added and the physical wall remains unchanged.
		float px=max(fwidth(dot(wp.xz,normalize(vec2(.932,-.363)))),.001);
		float seam=clamp((.02+px)*.5-dist,0.,min(.02,px))/px;
		seam*=1.-smoothstep(.08,.30,abs(wn.y));
		grey=mix(grey,.13,seam);
	}''')
 s=s.replace('ROUGHNESS=.94;','ROUGHNESS=wall_joint_design?.89:.94;')
 assert 'fract(axis/4.2)' not in s and 'wall_joint_design' in s
p.write_text(s)
