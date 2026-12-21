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
const render = new Function('document', 'DOMMatrix', 'location', 'renderer', 'green', 'FM_SQUARE_RINGS',
  section('function rng(seed)', 'const rand=rng(479001)') +
  section('const ZAM_SURF=', '\n};') + '\n};\n' +
  section('function zamSurfaceDetail(', '// The atlas must follow') +
  'return gx.getImageData(0,0,c.width,c.height).data;} return zamSurfaceDetail();');
function atlas(hash, squareTrees=[], rings=[]) {
  return render({createElement:()=>createCanvas(1,1)}, DOMMatrix, {hash},
    {capabilities:{maxTextureSize:1004}}, {squareTrees}, rings);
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
