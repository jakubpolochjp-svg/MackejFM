const assert = require('node:assert/strict');
const fs = require('node:fs');
const {createCanvas, DOMMatrix} = require('@napi-rs/canvas');
const html = fs.readFileSync(require.resolve('../Frydek-Mistek.html'), 'utf8');
function section(start, end) {
  const a = html.indexOf(start), b = html.indexOf(end, a);
  assert(a >= 0 && b > a);
  return html.slice(a, b);
}
// Run the actual atlas generator up to the terrain mesh construction.
const render = new Function('document', 'DOMMatrix', 'location', 'renderer', 'green', 'FM_SQUARE_RINGS', 'squareDetails', 'FM_SQUARE_BLOCK',
  section('function rng(seed)', 'const rand=rng(479001)') +
  section('const ZAM_SURF=', '\n};') + '\n};\n' +
  section('function zamSurfaceDetail(', '// The atlas must follow') +
  'return gx.getImageData(0,0,c.width,c.height).data;} return zamSurfaceDetail();');
function atlas(hash, squareTrees=[], rings=[], contact=null, castle=false) {
  return render({createElement:()=>createCanvas(1,1)}, DOMMatrix, {hash},
    {capabilities:{maxTextureSize:1004}}, {squareTrees}, rings, {contact}, new Set(castle ? ['BU.29274925'] : []));
}
const base = atlas('#squaregfx2=1');
const updated = atlas('#squaregfx2=1&squaregfx5=1');
assert.deepEqual(base, atlas('#squaregfx2=1&squaregfx5=10'));
assert.deepEqual(updated, atlas('#squaregfx2=1&squaregfx5=1'));
let changed = 0;
for (let i=0; i<base.length; i+=4) {
  assert.equal(updated[i+3], base[i+3]);
  if (base[i] !== updated[i]) changed++;
}
assert(changed > 10000);

// No discontinuity at the edge, no daytime or legacy lighting change.
const {lightProfile} = require('../fm-data/square-block-runtime.js');
const look = (distance, night, enabled=true) => lightProfile(1153+distance,1100,night,enabled);
assert.deepEqual(look(0,0), look(0,0,false));
assert.deepEqual(look(130,1), look(0,1,false));
assert.equal(look(0,1).hemi, 1.32);
assert.equal(look(0,1).fill, 1.18);
assert.equal(look(0,1).sun, 1);
assert(look(100,1).hemi > 1 && look(100,1).hemi < look(75,1).hemi);
assert.deepEqual(look(0,2), look(0,1));

// Sample a retained tree and a synthetic wall on opaque paving at 4 px/m.
const trees = [[1121.32,1076.22,6.3]];
const rings = [[[1150,1070],[1150,1080],[1155,1080],[1155,1070]]];
const contact = atlas('#squaregfx2=1&squaregfx5=1', trees, rings);
assert.deepEqual(atlas('#squaregfx2=1',trees,rings),base);
const red = (x,z) => (Math.floor((z-984)*4)*1004+Math.floor((x-1034)*4))*4;
for (const i of [red(1121.32,1076.22),red(1150,1075)]) assert(contact[i]<updated[i]);
assert.equal(contact[red(1160,1075)],updated[red(1160,1075)]);
for(let i=3;i<contact.length;i+=4) assert.equal(contact[i],updated[i]);

// A rotated bench on a slope must retain its seat height and reach both feet.
const support = new Function('fit','contact','groundMesh',
  section('  function support(g,offset,', '  const stoneMaterial=')+'return support;');
const detail={pads:[],rim:[[1130,1068],[1134,1068],[1134,1072],[1130,1072]]};
const slope=(x,z)=>42+(z-1063)*.08;
const group={position:{x:1124,y:42.12,z:1063},rotation:{y:Math.PI/2}};
for(const offset of [-.73,.73]){
  const [mid,h]=support(true,detail,slope)(group,offset,.01,.47,.29,.45);
  assert(Math.abs(mid+h/2-.47)<1e-8);
  assert(group.position.y+mid-h/2 < slope(1124,1063-offset));
  assert.deepEqual(detail.pads.at(-1).slice(0,2),[1124,1063-offset]);
}
assert.deepEqual(support(false,detail,slope)(group,.73,.01,.47,.29,.45),[.24,.47-.01]);
assert.equal(detail.pads.length,2);
const shaded=atlas('#squaregfx2=1&squaregfx5=1',[],[],detail);
for(const i of [red(1124,1063.73),red(1130,1070)])assert(shaded[i]<updated[i]);
for(let i=3;i<shaded.length;i+=4)assert.equal(shaded[i],updated[i]);
assert.deepEqual(atlas('#squaregfx2=1',[],[],detail),base);

// The imported gate trades the old slab approach for grass and paves the actual threshold.
const gate = atlas('#squaregfx2=1', [], [], null, true);
const threshold = red(1052,1053), oldPath = red(1052,1057.9);
assert(gate[threshold] > base[threshold]);
assert(gate[oldPath] < base[oldPath]);
