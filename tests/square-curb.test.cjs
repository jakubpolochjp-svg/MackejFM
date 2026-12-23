const assert = require('node:assert/strict');
const fs = require('node:fs');
const html = fs.readFileSync(require.resolve('../Frydek-Mistek.html'), 'utf8');
function section(start, end) {
  const a = html.indexOf(start), b = html.indexOf(end, a);
  assert(a >= 0 && b > a);
  return html.slice(a, b);
}
const [isOpen,flush] = new Function('clamp',
  section('function contains(x,z,ring)', 'function solid(') +
  section('function pointSegment(x,z,a,b)', 'function rng(') +
  section('const ZAM_SURF=', '// Courtyard-to-street') +
  section('function zamOpenPaving(', 'function buildStreetDetails(') +
  'return [zamOpenPaving,zamFlushSeam];')((x,a,b)=>Math.max(a,Math.min(x,b)));

// Three camera rays that used to hit the vertical face above the square atlas.
for(const p of [[1155.51,1063.15],[1153.07,1061.96],[1151.41,1061.14]]) {
  assert.equal(isOpen(...p),true,p.join(','));
}
// Island, island margin, north/south/east walkways, castle entry and other streets.
for(const p of [[1121,1076],[1121,1062],[1134,1051],[1144,1106],[1179,1076],
                [1074,1059],[1080,1046.7],[900,1080],[1150,1150]]) {
  assert.equal(isOpen(...p),false,p.join(','));
}

for(const p of [[1140,1053.5],[1144,1105],[1176,1085]])assert.equal(flush(...p),true);
for(const p of [[1121,1076],[1180,1056],[1074,1059],[900,1080]])assert.equal(flush(...p),false);
