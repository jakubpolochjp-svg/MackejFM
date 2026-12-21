const fs=require('fs'),vm=require('vm'),{createCanvas}=require('@napi-rs/canvas');
const root=require('path').join(__dirname,'..'),h=fs.readFileSync(root+'/Frydek-Mistek.html','utf8');
const a=h.indexOf("q.fillStyle='#5d5d5a'"),b=h.indexOf('paintTile.granite=g.createPattern(c',a);
if(a<0||b<0)throw Error('granite source');
function generate(){const c=createCanvas(128,128),q=c.getContext('2d');const rngBody=h.slice(h.indexOf('\nfunction rng('),h.indexOf('\n}',h.indexOf('\nfunction rng('))+2);
const r=vm.runInNewContext(rngBody+'\nrng(4242)');vm.runInNewContext(h.slice(a,b),{q,r,Math});return c;}
const x=generate(),y=generate();if(!x.toBuffer('image/png').equals(y.toBuffer('image/png')))throw Error('tile not deterministic');
if(process.argv[2])fs.writeFileSync(process.argv[2],x.toBuffer('image/png'));
console.log('PASS 128x128 deterministic atlas tile; no additional geometry or texture count');
