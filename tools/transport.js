window.dumpCity=()=>{
 const road=data.roads.filter(r=>data.decks[r[18]]).map(r=>[r[18],r[0],r[1],roadWidth(r[1],r[5],r[6]),!!r[2],data.decks[r[18]]]);
 const path=typeof trnGraphPath==="function"?trnGraphPath():null;
 const rail=path?path.pts:[];
 const lamps=lampSources.map(l=>[l.x,l.y,l.z]);
 return JSON.stringify({road,rail,lamps});
};
