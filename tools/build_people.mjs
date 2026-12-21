// Builds fm-data/people.js: Quaternius Universal Base Characters (CC0) + Universal Animation Library (CC0),
// animations retargeted from the library rig (Rigify DEF-*) onto the characters' UE-style rig.
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import * as THREE from 'three';import {MeshoptSimplifier} from 'meshoptimizer';
import fs from 'fs';import {execFileSync} from 'child_process';
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
const Q='/home/claude/q/src/',BC=Q+'Universal Base Characters[Standard]/Base Characters/Godot - UE/',HR=Q+'Universal Base Characters[Standard]/Hairstyles/Rigged to Head Bone/glTF (Godot -Unreal)/';
const ANIM=Q+'Animation Library[Standard]/Godot/AnimationLibrary_Godot_Standard.glb';
await MeshoptSimplifier.ready;

// ---------- node tree helper
function buildTree(doc){const r=doc.getRoot(),map=new Map(),root=new THREE.Object3D();
  const mk=n=>{const o=new THREE.Object3D();o.name=n.getName();o.position.fromArray(n.getTranslation());o.quaternion.fromArray(n.getRotation());o.scale.fromArray(n.getScale());map.set(n,o);for(const c of n.listChildren())o.add(mk(c));return o;};
  for(const n of r.getDefaultScene().listChildren())root.add(mk(n));root.updateMatrixWorld(true);return {root,map};}

// ---------- target skeleton (per body)
async function loadBody(file){const doc=await io.read(file),{root,map}=buildTree(doc),skin=doc.getRoot().listSkins()[0];
  const joints=skin.listJoints(),names=joints.map(j=>j.getName()),objs=joints.map(j=>map.get(j));
  const parent=objs.map(o=>names.indexOf(o.parent.name));
  const ibmA=skin.getInverseBindMatrices().getArray();
  return {doc,root,names,objs,parent,ibm:Array.from(ibmA),rest:objs.map(o=>({t:o.position.toArray(),r:o.quaternion.toArray(),s:o.scale.toArray()}))};}
const BODY={male:await loadBody(BC+'Superhero_Male_FullBody.gltf'),female:await loadBody(BC+'Superhero_Female_FullBody.gltf')};
for(const k in BODY)if(BODY[k].names.join()!==BODY.male.names.join())throw 'joint order differs '+k;
const NAMES=BODY.male.names;

// ---------- mesh extraction
function primArrays(prim,jointNames){const g=a=>prim.getAttribute(a);
  const pos=g('POSITION').getArray(),nor=g('NORMAL').getArray(),uv=g('TEXCOORD_0')?.getArray(),jn=g('JOINTS_0').getArray(),wt=g('WEIGHTS_0').getArray(),idx=prim.getIndices().getArray();
  const remap=jointNames.map(n=>{const i=NAMES.indexOf(n);if(i<0)throw 'joint '+n;return i;});
  const j2=new Uint16Array(jn.length);for(let i=0;i<jn.length;i++)j2[i]=remap[jn[i]];
  const w2=Float32Array.from(wt,v=>wt.BYTES_PER_ELEMENT===1?v/255:wt.BYTES_PER_ELEMENT===2?v/65535:v);
  return {pos:Float32Array.from(pos),nor:Float32Array.from(nor),uv:uv?Float32Array.from(uv):new Float32Array(pos.length/3*2),jn:j2,wt:w2,idx:Uint32Array.from(idx)};}
async function meshOf(file,pick){const doc=await io.read(file),skin=doc.getRoot().listSkins()[0],jn=skin.listJoints().map(j=>j.getName());
  const out=[];for(const m of doc.getRoot().listMeshes())if(pick(m.getName()))for(const p of m.listPrimitives())out.push(primArrays(p,jn));return out;}
function merge(parts){let nv=0,ni=0;for(const p of parts){nv+=p.pos.length/3;ni+=p.idx.length;}
  const o={pos:new Float32Array(nv*3),nor:new Float32Array(nv*3),uv:new Float32Array(nv*2),jn:new Uint16Array(nv*4),wt:new Float32Array(nv*4),idx:new Uint32Array(ni),hair:new Uint8Array(nv)};
  let v=0,i=0;for(const p of parts){const n=p.pos.length/3;o.pos.set(p.pos,v*3);o.nor.set(p.nor,v*3);o.uv.set(p.uv,v*2);o.jn.set(p.jn,v*4);o.wt.set(p.wt,v*4);if(p.isHair)o.hair.fill(1,v,v+n);
    for(let k=0;k<p.idx.length;k++)o.idx[i+k]=p.idx[k]+v;v+=n;i+=p.idx.length;}return o;}
function simplify(m,targetTris,err){
  const res=MeshoptSimplifier.simplify(m.idx,m.pos,3,targetTris*3,err,['LockBorder']);const idx=res[0];
  const used=new Int32Array(m.pos.length/3).fill(-1);let n=0;const order=[];for(const k of idx)if(used[k]<0){used[k]=n++;order.push(k);}
  const pick=(a,c,T)=>{const o=new T(n*c);order.forEach((k,j)=>{for(let q=0;q<c;q++)o[j*c+q]=a[k*c+q];});return o;};
  return {pos:pick(m.pos,3,Float32Array),nor:pick(m.nor,3,Float32Array),uv:pick(m.uv,2,Float32Array),jn:pick(m.jn,4,Uint16Array),wt:pick(m.wt,4,Float32Array),hair:pick(m.hair,1,Uint8Array),idx:Uint32Array.from(idx,k=>used[k])};}

// ---------- clothing zones from skin weights (bind pose)
const ZONE_OF=n=>/^(Head|neck_01)$/.test(n)?0:/^(spine_0[123]|clavicle_[lr])$/.test(n)?1:/^(upperarm|lowerarm)_/.test(n)?2:/^pelvis$/.test(n)?3:/^(thigh|calf)_/.test(n)?4:/^(foot|ball)/.test(n)?5:0;
function zones(m,body){const nv=m.pos.length/3,z=new Uint8Array(nv*2);
  const jp=NAMES.map((_,i)=>new THREE.Vector3().setFromMatrixPosition(new THREE.Matrix4().fromArray(body.ibm,i*16).invert()));
  const J=n=>jp[NAMES.indexOf(n)],v=new THREE.Vector3();
  const seg=(a,b)=>{const ab=b.clone().sub(a);return THREE.MathUtils.clamp(v.clone().sub(a).dot(ab)/ab.lengthSq(),0,1);};
  for(let i=0;i<nv;i++){v.fromArray(m.pos,i*3);
    if(m.hair[i]){z[i*2]=6;continue;}
    let best=0,bw=-1;for(let k=0;k<4;k++)if(m.wt[i*4+k]>bw){bw=m.wt[i*4+k];best=m.jn[i*4+k];}
    const name=NAMES[best],s=name.slice(-1);let zone=ZONE_OF(name),c=0;
    if(/^(upperarm|lowerarm)_/.test(name)){const u=J('upperarm_'+s),l=J('lowerarm_'+s),h=J('hand_'+s);const a=seg(u,l),b=seg(l,h);c=name.startsWith('upper')?a:1+b;}
    if(/^(thigh|calf)_/.test(name)){const t=J('thigh_'+s),k=J('calf_'+s),f=J('foot_'+s);c=name.startsWith('thigh')?seg(t,k):1+seg(k,f);}
    if(zone===1&&v.y<J('spine_01').y-.02)zone=3;               // belt line
    z[i*2]=zone;z[i*2+1]=Math.round(c*100);}
  return z;}

// ---------- packing
const b64=a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength).toString('base64');
function packMesh(m,body){const nv=m.pos.length/3,p=new Int16Array(nv*3),n=new Int8Array(nv*3),uv=new Uint16Array(nv*2),j=new Uint8Array(nv*4),w=new Uint8Array(nv*4);
  for(let i=0;i<nv*3;i++){p[i]=Math.round(m.pos[i]*10000);n[i]=Math.round(THREE.MathUtils.clamp(m.nor[i],-1,1)*127);}
  for(let i=0;i<nv*2;i++)uv[i]=Math.round(THREE.MathUtils.clamp(m.uv[i],0,1)*65535);
  for(let i=0;i<nv;i++){let s=0;const ws=[0,1,2,3].map(k=>m.wt[i*4+k]);for(const x of ws)s+=x;let acc=0;
    const q=ws.map(x=>Math.round(x/s*255));let big=0;for(let k=1;k<4;k++)if(q[k]>q[big])big=k;q[big]+=255-q.reduce((a,b)=>a+b,0);
    for(let k=0;k<4;k++){j[i*4+k]=q[k]?m.jn[i*4+k]:m.jn[i*4+big];w[i*4+k]=q[k];}}
  const idx=nv<65536?Uint16Array.from(m.idx):m.idx;
  return {nv,tris:m.idx.length/3,p:b64(p),n:b64(n),uv:b64(uv),j:b64(j),w:b64(w),z:b64(zones(m,body)),i:b64(idx),i32:nv>=65536};}

// ---------- retarget
const MAP={'DEF-hips':'pelvis','DEF-spine.001':'spine_01','DEF-spine.002':'spine_02','DEF-spine.003':'spine_03','DEF-neck':'neck_01','DEF-head':'Head',
 'DEF-thigh.L':'thigh_l','DEF-shin.L':'calf_l','DEF-foot.L':'foot_l','DEF-toe.L':'ball_l','DEF-thigh.R':'thigh_r','DEF-shin.R':'calf_r','DEF-foot.R':'foot_r','DEF-toe.R':'ball_r'};
for(const [S,T] of [['L','l'],['R','r']]){Object.assign(MAP,{[`DEF-shoulder.${S}`]:`clavicle_${T}`,[`DEF-upper_arm.${S}`]:`upperarm_${T}`,[`DEF-forearm.${S}`]:`lowerarm_${T}`,[`DEF-hand.${S}`]:`hand_${T}`});
  for(const f of ['index','middle','pinky','ring'])for(const k of [1,2,3])MAP[`DEF-f_${f}.0${k}.${S}`]=`${f}_0${k}_${T}`;
  for(const k of [1,2,3])MAP[`DEF-thumb.0${k}.${S}`]=`thumb_0${k}_${T}`;}
const INV=Object.fromEntries(Object.entries(MAP).map(([a,b])=>[b,a]));
// primary child used to align bone directions between the two reference poses
const AIM={pelvis:'spine_01',spine_01:'spine_02',spine_02:'spine_03',spine_03:'neck_01',neck_01:'Head',thigh_l:'calf_l',calf_l:'foot_l',foot_l:'ball_l',thigh_r:'calf_r',calf_r:'foot_r',foot_r:'ball_r',
 clavicle_l:'upperarm_l',upperarm_l:'lowerarm_l',lowerarm_l:'hand_l',hand_l:'middle_01_l',clavicle_r:'upperarm_r',upperarm_r:'lowerarm_r',lowerarm_r:'hand_r',hand_r:'middle_01_r'};
for(const s of ['l','r'])for(const f of ['index','middle','pinky','ring','thumb']){AIM[`${f}_01_${s}`]=`${f}_02_${s}`;AIM[`${f}_02_${s}`]=`${f}_03_${s}`;}

const adoc=await io.read(ANIM),A=buildTree(adoc),SRC=A.root;
const srcObj=n=>SRC.getObjectByName(n);
const srcRest=new Map();SRC.traverse(o=>srcRest.set(o,{p:o.position.clone(),q:o.quaternion.clone(),s:o.scale.clone()}));
const resetSrc=()=>{for(const [o,r] of srcRest){o.position.copy(r.p);o.quaternion.copy(r.q);o.scale.copy(r.s);}SRC.updateMatrixWorld(true);};
const wq=o=>o.getWorldQuaternion(new THREE.Quaternion()),wp=o=>o.getWorldPosition(new THREE.Vector3());
resetSrc();
const SREF=new Map();for(const s of Object.keys(MAP)){const o=srcObj(s);SREF.set(s,{q:wq(o),p:wp(o)});}

function retargetSetup(body){
  // target tree (joints only) in bind pose
  const bones=NAMES.map((n,i)=>{const o=new THREE.Object3D();o.name=n;const r=body.rest[i];o.position.fromArray(r.t);o.quaternion.fromArray(r.r);o.scale.fromArray(r.s);return o;});
  const troot=new THREE.Object3D();bones.forEach((b,i)=>(body.parent[i]>=0?bones[body.parent[i]]:troot).add(b));troot.updateMatrixWorld(true);
  const bindLocal=bones.map(b=>b.quaternion.clone());
  // matched reference: swing each mapped bone so it points like the source reference
  const tmatch=new Map();
  for(let i=0;i<NAMES.length;i++){const n=NAMES[i],b=bones[i];b.updateMatrixWorld(true);
    if(INV[n]&&AIM[n]&&INV[AIM[n]]){const c=bones[NAMES.indexOf(AIM[n])];troot.updateMatrixWorld(true);
      const dT=wp(c).sub(wp(b)).normalize(),dS=SREF.get(INV[AIM[n]]).p.clone().sub(SREF.get(INV[n]).p).normalize();
      const sw=new THREE.Quaternion().setFromUnitVectors(dT,dS),W=sw.multiply(wq(b));
      const pw=b.parent.getWorldQuaternion(new THREE.Quaternion());b.quaternion.copy(pw.invert().multiply(W));troot.updateMatrixWorld(true);}
    if(INV[n])tmatch.set(n,wq(b));}
  bones.forEach((b,i)=>b.quaternion.copy(bindLocal[i]));troot.updateMatrixWorld(true);
  const legT=wp(bones[NAMES.indexOf('pelvis')]).y,legS=SREF.get('DEF-hips').p.y;
  return {bones,troot,bindLocal,tmatch,ratio:legT/legS,pelvisRest:bones[NAMES.indexOf('pelvis')].position.clone()};}
const RT={male:retargetSetup(BODY.male),female:retargetSetup(BODY.female)};

function sampleChannel(ch,t){const s=ch.getSampler(),inp=s.getInput().getArray(),out=s.getOutput().getArray(),path=ch.getTargetPath(),c=path==='rotation'?4:3;
  let k=0;while(k<inp.length-2&&inp[k+1]<=t)k++;const t0=inp[k],t1=inp[Math.min(k+1,inp.length-1)],u=t1>t0?THREE.MathUtils.clamp((t-t0)/(t1-t0),0,1):0;
  const a=out.slice(k*c,k*c+c),b=out.slice(Math.min(k+1,inp.length-1)*c,Math.min(k+1,inp.length-1)*c+c);
  if(s.getInterpolation()==='STEP')return a;
  if(c===4)return new THREE.Quaternion().fromArray(a).slerp(new THREE.Quaternion().fromArray(b),u).toArray();return a.map((v,i)=>v+(b[i]-v)*u);}

const CLIPS={idle:'Idle_Loop',talk:'Idle_Talking_Loop',walk:'Walk_Loop',walkF:'Walk_Formal_Loop',jog:'Jog_Fwd_Loop',sprint:'Sprint_Loop',
 pistolIdle:'Pistol_Idle_Loop',aim:'Pistol_Aim_Neutral',aimUp:'Pistol_Aim_Up',aimDown:'Pistol_Aim_Down',shoot:'Pistol_Shoot',reload:'Pistol_Reload',
 punch:'Punch_Jab',swing:'Sword_Attack',death:'Death01',hit:'Hit_Chest',sit:'Sitting_Idle_Loop',drive:'Driving_Loop'};
const ANIMS=new Map(adoc.getRoot().listAnimations().map(a=>[a.getName(),a]));
const FPS=30,TB=Object.keys(INV).sort((a,b)=>NAMES.indexOf(a)-NAMES.indexOf(b)).map(n=>NAMES.indexOf(n));
function retargetClip(rt,anim){
  const chans=anim.listChannels().filter(c=>c.getTargetNode()),dur=Math.max(...chans.map(c=>c.getSampler().getInput().getMax([])[0]));
  const nf=Math.max(2,Math.round(dur*FPS)+1),rot=new Int16Array(nf*TB.length*4),pos=new Int16Array(nf*3);
  const nodeObj=n=>A.map.get(n);
  for(let f=0;f<nf;f++){const t=Math.min(dur,f/FPS);resetSrc();
    for(const ch of chans){const o=nodeObj(ch.getTargetNode()),v=sampleChannel(ch,t),p=ch.getTargetPath();if(p==='rotation')o.quaternion.fromArray(v);else if(p==='translation')o.position.fromArray(v);else if(p==='scale')o.scale.fromArray(v);}
    SRC.updateMatrixWorld(true);
    rt.bones.forEach((b,i)=>b.quaternion.copy(rt.bindLocal[i]));rt.bones[NAMES.indexOf('pelvis')].position.copy(rt.pelvisRest);rt.troot.updateMatrixWorld(true);
    for(let i=0;i<NAMES.length;i++){const n=NAMES[i],s=INV[n];if(!s)continue;const b=rt.bones[i],so=srcObj(s);
      const W=wq(so).multiply(SREF.get(s).q.clone().invert()).multiply(rt.tmatch.get(n));
      const pw=b.parent.getWorldQuaternion(new THREE.Quaternion());b.quaternion.copy(pw.invert().multiply(W));b.updateMatrixWorld(true);
      for(const c of b.children)c.updateMatrixWorld(true);}
    TB.forEach((bi,k)=>{const q=rt.bones[bi].quaternion;for(let e=0;e<4;e++)rot[(f*TB.length+k)*4+e]=Math.round(q.toArray()[e]*32767);});
    const hp=wp(srcObj('DEF-hips')).sub(SREF.get('DEF-hips').p).multiplyScalar(rt.ratio),pr=rt.pelvisRest;
    // pelvis parent is root (identity in bind): local delta == world delta
    pos.set([Math.round((pr.x+hp.x)*10000),Math.round((pr.y+hp.y)*10000),Math.round((pr.z+hp.z)*10000)],f*3);}
  return {d:+dur.toFixed(4),nf,r:b64(rot),p:b64(pos)};}

// ---------- bodies, hair variants, LODs
const hairPart=async(f)=>(await meshOf(HR+f+'.gltf',()=>true)).map(p=>({...p,isHair:true}));
const bodyPart=async(file,name)=>(await meshOf(BC+file,n=>n===name));
const VAR={
  m_parted:{body:'male',parts:[await bodyPart('Superhero_Male_FullBody.gltf','Sphere.005_Retopology.004'),await hairPart('Hair_SimpleParted')]},
  m_buzz:{body:'male',parts:[await bodyPart('Superhero_Male_FullBody.gltf','Sphere.005_Retopology.004'),await hairPart('Hair_Buzzed'),await hairPart('Hair_Beard')]},
  f_long:{body:'female',parts:[await bodyPart('Superhero_Female_FullBody.gltf','Superhero_Female'),await hairPart('Hair_Long')]},
  f_buns:{body:'female',parts:[await bodyPart('Superhero_Female_FullBody.gltf','Superhero_Female'),await hairPart('Hair_Buns')]}};
const LOD={hi:[9000,.004],mid:[2600,.02],lo:[900,.05]};
const meshes={};
for(const [k,v] of Object.entries(VAR)){const m=merge(v.parts.flat());meshes[k]={body:v.body};
  for(const [l,[t,e]] of Object.entries(LOD)){if(l==='hi'&&!k.startsWith('m_parted'))continue;const s=simplify(m,t,e);meshes[k][l]=packMesh(s,BODY[v.body]);
    console.log(k,l,'tris',meshes[k][l].tris,'verts',meshes[k][l].nv);}}

// ---------- textures (base colour, 1024 JPEG)
function jpg(file){const out='/tmp/'+file.replace(/\W/g,'_')+'.jpg';execFileSync('python3',['-I','-c',`from PIL import Image;Image.open(${JSON.stringify(BC+file)}).convert('RGB').resize((1024,1024),Image.LANCZOS).save(${JSON.stringify(out)},quality=82)`]);return 'data:image/jpeg;base64,'+fs.readFileSync(out).toString('base64');}
const tex={male:jpg('T_Superhero_Male_Dark.png'),female:jpg('T_Superhero_Female_Dark_BaseColor.png')};

const skel={};for(const k of ['male','female']){const b=BODY[k];skel[k]={rest:b.rest.map(r=>[...r.t,...r.r].map(v=>+v.toFixed(5))),ibm:b64(new Float32Array(b.ibm))};}
const clips={};for(const k of ['male','female']){clips[k]={};for(const [id,name] of Object.entries(CLIPS)){clips[k][id]=retargetClip(RT[k],ANIMS.get(name));}}
const data={note:'Quaternius Universal Base Characters + Universal Animation Library (CC0), retargeted Rigify->UE rig by tools/build_people.mjs',
  names:NAMES,parent:BODY.male.parent,tracks:TB,fps:FPS,skel,meshes,clips,tex};
const js='(window.FM_DATA||(window.FM_DATA={}))["people"]=JSON.parse('+JSON.stringify(JSON.stringify(data))+');\n';
fs.writeFileSync('/home/claude/q/people.js',js);console.log('people.js',(js.length/1024/1024).toFixed(2),'MB');
