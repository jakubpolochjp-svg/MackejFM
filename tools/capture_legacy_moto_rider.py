"""Capture only the original game rider's seated visual pose, not gameplay."""
import pathlib,json,argparse,hashlib
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--legacy-dir',type=pathlib.Path,required=True);p.add_argument('--chromium',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
root=a.legacy_dir.resolve();html=(root/'Frydek-Mistek.html').read_text();marker='try {boot();} catch(error){fmLoadingFailure(error);}'
hook="""
try{
 const r=avatarNewHero(), m=r.mesh;
 for(const a of Object.values(r.actions))a.setEffectiveWeight(0);
 r.actions.drive.setEffectiveWeight(1);r.actions.drive.time=0;r.mixer.update(0);
 r.group.scale.setScalar(MOTO_RIDER.scale);r.group.position.set(...MOTO_RIDER.pos);r.group.rotation.x=MOTO_RIDER.rotX;
 r.group.updateMatrixWorld(true);m.skeleton.update();
 const g=m.geometry,v=g.attributes.position,mat=m.matrixWorld,pos=[],normals=[];
 const j=g.attributes.skinIndex,w=g.attributes.skinWeight,n=g.attributes.normal;

 const skin=new THREE.Matrix4(),bone=new THREE.Matrix4();

 for(let i=0;i<v.count;i++){let p=new THREE.Vector3().fromBufferAttribute(v,i);m.applyBoneTransform(i,p);p.applyMatrix4(mat);pos.push(...p.toArray());
  const jm=[j.getX(i),j.getY(i),j.getZ(i),j.getW(i)],wm=[w.getX(i),w.getY(i),w.getZ(i),w.getW(i)];skin.elements.fill(0);
  for(let k=0;k<4;k++){bone.fromArray(m.skeleton.boneMatrices,jm[k]*16);for(let z=0;z<16;z++)skin.elements[z]+=bone.elements[z]*wm[k];}
  const sm=m.bindMatrixInverse.clone().multiply(skin).multiply(m.bindMatrix);
  let normal=new THREE.Vector3().fromBufferAttribute(n,i);const e=mat.clone().multiply(sm).elements, x=normal.x,y=normal.y,z=normal.z;normal.set(e[0]*x+e[4]*y+e[8]*z,e[1]*x+e[5]*y+e[9]*z,e[2]*x+e[6]*y+e[10]*z).normalize();normals.push(...normal.toArray());
 }
 const uv=[];for(let i=0;i<g.attributes.uv.count;i++)uv.push(g.attributes.uv.getX(i),g.attributes.uv.getY(i));
 const tex=FM_DATA.batchRig.models.r97_13.tex;
 if(!tex.startsWith('data:image/'))throw Error('Missing local original rider texture');
 window.MOTO_RIDER_CAPTURE={pos,normals,uv,ix:Array.from(g.index.array),tex,variant:'r97_13',pose:'drive frame 0',metadata:MOTO_RIDER};
}catch(e){window.MOTO_RIDER_ERROR=e.stack;}
window.MOTO_RIDER_DONE=true;
"""
assert html.count(marker)==1
patched=root/'capture-moto-rider.html';patched.write_text(html.replace(marker,hook))
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=str(a.chromium.resolve()),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader','--allow-file-access-from-files','--disable-gpu-sandbox'])
 page=b.new_page(viewport={'width':960,'height':540})
 page.goto(patched.as_uri(),wait_until='load',timeout=150000)
 page.wait_for_function('window.MOTO_RIDER_DONE===true',timeout=120000)
 err=page.evaluate('window.MOTO_RIDER_ERROR||null')
 assert not err,err
 data=page.evaluate('window.MOTO_RIDER_CAPTURE')
 data['sources']={x:hashlib.sha256((root/x).read_bytes()).hexdigest() for x in ('Frydek-Mistek.html','fm-data/people.js','fm-data/batch-rig-civilians.js')}
 a.output.write_text(json.dumps(data,separators=(',',':')))
 print('Original seated rider',len(data['pos'])//3,'vertices',len(data['ix'])//3,'triangles',len(data['tex']),'texture characters')
 b.close()
