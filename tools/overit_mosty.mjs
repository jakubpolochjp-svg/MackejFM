// Staticka kontrola mostnich useku a regrese vystupu hry MAČKEJ F-M.
// Spusteni v rozbalene slozce: node tools/overit_mosty.mjs
// Nejde o vizualni ani fyzikalni test v prohlizeci.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import {fileURLToPath} from 'node:url';

const dir=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const html=fs.readFileSync(path.join(dir,'Frydek-Mistek.html'),'utf8');
const src={FM_DATA:{}};
for(const f of ['world','outer'])vm.runInNewContext(fs.readFileSync(path.join(dir,'fm-data',f+'.js'),'utf8'),{window:src},{timeout:20000});
const d=src.FM_DATA;
const motorClass=new Set(['motorway','motorway_link','trunk','trunk_link','primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','residential','living_street','unclassified','service','track']);
const errors=[];
const check=(condition,message)=>{if(!condition)errors.push(message);};
let count={world:0,outer:0,track:0,bridgeSegments:0},bridgeRows=[];
const ids=new Set();
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
for(const [dataset,rows] of [['world',d.world.roads],['outer',d.outer.r]]){
  for(const r of rows){
    if(!r[2]||!motorClass.has(r[1]))continue;
    count[dataset]++;if(r[1]==='track')count.track++;
    const id=String(r[18]);
    check(/^\d+$/.test(id),`${dataset}: neplatne ID ${id}`);
    check(!ids.has(id),`Duplicitni ID ${id}`);
    ids.add(id);
    const pts=r[4];check(Array.isArray(pts)&&pts.length>=2,`Chybi body ${id}`);
    if(!Array.isArray(pts)||pts.length<2)continue;
    for(let i=1;i<pts.length;i++){
      check(pts[i].every(Number.isFinite),`Nenumericte souradnice: ${id}`);
      check(dist(pts[i-1],pts[i])>.0001,`Nulova delka: ${id}`);
      count.bridgeSegments++;
    }
    bridgeRows.push({source:dataset,id,highway:r[1],name:r[0]??'',points:pts.length,length:pts.slice(1).reduce((s,p,i)=>s+dist(pts[i],p),0),measured:dataset==='world'&&!!d.world.decks?.[id]});
  }
}
const must=[
 'const gradeDeck=(rx||bridge||graded)?[Y(a,i-1),Y(b,i)]:null;',
 'const line=bridge||graded||roadPilot||roadD48||roadDS||road89||roadD56?pts:path;',
 'roadBridgeApproach:true',
 'const genericBridgeY=(p,k=0)=>',
 'creek.raise*Math.sin(Math.PI*(k??0)/(pts.length-1))**2',
];
for(const marker of must)check(html.includes(marker),`Chybi oprava: ${marker}`);
check(!html.includes('registerDeck(path[0],path.at(-1),width,endsY[0]+.6,endsY[1]+.6,true,r[18]);'),'Zustala falesna prima kolizni mostovka');

// Exercising the *actual* polygon-height routine from the HTML against a
// representative roadway quad for each outer mapped bridge segment.
const begin=html.indexOf('function taperedQuadY('),end=html.indexOf('function registerDeck(',begin);
check(begin>=0&&end>begin,'Nenalezen polygonovy vypocet');
if(begin>=0&&end>begin){
 const ctx={};vm.runInNewContext(html.slice(begin,end)+'\nthis.testQuad=taperedQuadY;',ctx,{timeout:1000});
 const quad=ctx.testQuad;
 let tested=0;
 for(const row of d.outer.r){
  if(!row[2]||!motorClass.has(row[1]))continue;
  const pts=row[4],w=row[5]||5.5;
  for(let i=1;i<pts.length;i++){
   const a=pts[i-1],b=pts[i],L=dist(a,b);
   if(L<.0001)continue;
   const n=[-(b[1]-a[1])/L,(b[0]-a[0])/L],hw=Math.min(18,Math.max(1.5,w/2));
   const P=[[a[0]+n[0]*hw,3,a[1]+n[1]*hw],
            [a[0]-n[0]*hw,3,a[1]-n[1]*hw],
            [b[0]-n[0]*hw,5,b[1]-n[1]*hw],
            [b[0]+n[0]*hw,5,b[1]+n[1]*hw]];
   const mx=(a[0]+b[0])/2,mz=(a[1]+b[1])/2;
   const h=quad(mx,mz,P);
   check(h!==null&&Number.isFinite(h)&&Math.abs(h-4)<.001,`Mostovka nemá kolizi ve středu: ${row[18]}, segment ${i}`);
   const outside=quad(mx+n[0]*(hw+4),mz+n[1]*(hw+4),P);
   check(outside===null,`Mimo vozovku zbyla kolize: ${row[18]}, segment ${i}`);
   tested++;
  }
 }
 count.polygonTests=tested;
 // Approximate the game's 4 m road tessellation and smooth corner normals.
 // For every resulting quad, the center of the driven lane must have support.
 let detailed=0;
 for(const row of d.outer.r){
  if(!row[2]||!motorClass.has(row[1]))continue;
  const pts=[],path=row[4];
  for(let i=1;i<path.length;i++){
   const a=path[i-1],b=path[i],n=Math.max(1,Math.ceil(dist(a,b)/4));
   for(let j=i===1?0:1;j<=n;j++){
    const t=j/n;pts.push([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]);
   }
  }
  const normals=pts.map((p,i)=>{
   const a=pts[Math.max(0,i-1)],b=pts[Math.min(pts.length-1,i+1)],L=dist(a,b)||1;
   return [-(b[1]-a[1])/L,(b[0]-a[0])/L];
  });
  for(let i=1;i<pts.length;i++){
   const a=pts[i-1],b=pts[i],na=normals[i-1],nb=normals[i],h=2.3;
   const poly=[[a[0]+na[0]*h,5,a[1]+na[1]*h],
               [a[0]-na[0]*h,5,a[1]-na[1]*h],
               [b[0]-nb[0]*h,6,b[1]-nb[1]*h],
               [b[0]+nb[0]*h,6,b[1]+nb[1]*h]];
   const y=quad((a[0]+b[0])/2,(a[1]+b[1])/2,poly);
   check(y!==null&&Math.abs(y-5.5)<.15,`Kolize neni na prujezdove ose zakriveni: ${row[18]}, dil ${i}`);
   detailed++;
  }
 }
 count.tessellatedPolygonTests=detailed;
}
check(bridgeRows.length===count.world+count.outer,'Nesedi pocet useku');
if(errors.length){
 console.error(`CHYBY (${errors.length}):\n`+errors.slice(0,35).join('\n'));
 process.exitCode=1;
}else{
 console.log('OK: kontrola dat + polygonovych kolizi');
 console.log(JSON.stringify({bridgeWayRecords:bridgeRows.length, ...count, strictRoadWayRecords:bridgeRows.length-count.track,measuredWorldBridges:bridgeRows.filter(r=>r.measured).length},null,2));
}
if(process.argv.includes('--csv')){
 const escape=s=>'"'+String(s??'').replaceAll('"','""')+'"';
 const head=['soubor','OSM_way_ID','jmeno','kategorie','pocet_bodu','delka_modelove_jednotky','zamerena_mostovka'];
 const lines=[head.join(',')].concat(bridgeRows.sort((a,b)=>a.source.localeCompare(b.source)||a.id.localeCompare(b.id)).map(r=>[r.source,r.id,r.name,r.highway,r.points,r.length.toFixed(2),r.measured?'ano':'ne'].map(escape).join(',')));
 fs.writeFileSync(path.join(dir,'SOUPIS_OSM_USEKU_MOSTU.csv'),'\uFEFF'+lines.join('\r\n')+'\r\n');
}
