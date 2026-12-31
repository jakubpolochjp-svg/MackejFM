shader_type spatial;
render_mode cull_disabled;
uniform bool soffit=false;
uniform bool wall_joint_design=false;
varying vec3 wp;
varying vec3 wn;
// Procedural neutral mineral aggregate, no source photograph pixels.
float hash(vec3 p){
	p=fract(p*0.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);
}
float noise3(vec3 p){
	vec3 i=floor(p);vec3 f=fract(p);f=f*f*(3.-2.*f);
	return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
	mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z);
}
// BEGIN PDPS WORKING JOINTS
float pdps_joint_distance(vec2 pos){
	vec2 axis=normalize(vec2(.932,-.363));
	vec2 local=pos-vec2(538.,295.);
	float station=dot(local,axis);
	float side=dot(local,vec2(-axis.y,axis.x));
	float nearest=999.;
	if (station>19.58761 && station<127.29165 && side>-10.79870 && side<-1.46706){ // R1
		nearest=min(nearest,abs(station-(27.885793)));
		nearest=min(nearest,abs(station-(36.085567)));
		nearest=min(nearest,abs(station-(44.086374)));
		nearest=min(nearest,abs(station-(52.087199)));
		nearest=min(nearest,abs(station-(60.185371)));
		nearest=min(nearest,abs(station-(68.287781)));
		nearest=min(nearest,abs(station-(76.288597)));
		nearest=min(nearest,abs(station-(84.687330)));
		nearest=min(nearest,abs(station-(92.785511)));
		nearest=min(nearest,abs(station-(100.985285)));
		nearest=min(nearest,abs(station-(109.087703)));
		nearest=min(nearest,abs(station-(117.088511)));
		nearest=min(nearest,abs(station-(125.089327)));
	}
	if (station>-128.72099 && station<-22.60106 && side>-10.25491 && side<1.03787){ // R2
		nearest=min(nearest,abs(station-(-119.493737)));
		nearest=min(nearest,abs(station-(-111.296000)));
		nearest=min(nearest,abs(station-(-103.297172)));
		nearest=min(nearest,abs(station-(-95.099436)));
		nearest=min(nearest,abs(station-(-87.299525)));
		nearest=min(nearest,abs(station-(-79.101789)));
		nearest=min(nearest,abs(station-(-71.204529)));
		nearest=min(nearest,abs(station-(-63.006793)));
		nearest=min(nearest,abs(station-(-55.007965)));
		nearest=min(nearest,abs(station-(-47.009146)));
		nearest=min(nearest,abs(station-(-38.912977)));
		nearest=min(nearest,abs(station-(-30.914141)));
	}
	if (station>-127.54288 && station<-22.50865 && side>7.40032 && side<19.05092){ // R3
		nearest=min(nearest,abs(station-(-30.789924)));
		nearest=min(nearest,abs(station-(-38.765640)));
		nearest=min(nearest,abs(station-(-46.745565)));
		nearest=min(nearest,abs(station-(-54.826836)));
		nearest=min(nearest,abs(station-(-62.903872)));
		nearest=min(nearest,abs(station-(-70.980916)));
		nearest=min(nearest,abs(station-(-79.062178)));
		nearest=min(nearest,abs(station-(-87.139223)));
		nearest=min(nearest,abs(station-(-95.317596)));
		nearest=min(nearest,abs(station-(-103.297529)));
		nearest=min(nearest,abs(station-(-111.277455)));
		nearest=min(nearest,abs(station-(-119.257388)));
	}
	if (station>19.45571 && station<124.98702 && side>7.07252 && side<16.90904){ // R4
		nearest=min(nearest,abs(station-(116.841979)));
		nearest=min(nearest,abs(station-(108.656190)));
		nearest=min(nearest,abs(station-(100.677355)));
		nearest=min(nearest,abs(station-(92.592934)));
		nearest=min(nearest,abs(station-(84.411364)));
		nearest=min(nearest,abs(station-(76.331161)));
		nearest=min(nearest,abs(station-(68.246740)));
		nearest=min(nearest,abs(station-(60.267914)));
		nearest=min(nearest,abs(station-(52.183484)));
		nearest=min(nearest,abs(station-(44.200439)));
		nearest=min(nearest,abs(station-(35.921712)));
		nearest=min(nearest,abs(station-(27.837299)));
	}
	return nearest;
}
// END PDPS WORKING JOINTS
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);}
void fragment(){
	float broad=noise3(wp*.8);
	float fine=noise3(wp*16.);
	float aggregate=noise3(wp*63.);
	float grey=.34+(broad-.5)*.045+(fine-.5)*.055+(aggregate-.5)*.035;
	if(wall_joint_design){
		// Smooth floated shotcrete, no arbitrary periodic panel grid.
		// September 2025 street-level reference shows mottled neutral
		// gray concrete with vertically correlated runoff. The source
		// photo is not sampled as a texture; only procedural color variation.
		float streak=noise3(vec3(wp.x*1.35,wp.y*.16,wp.z*1.35));
		grey=.34+(broad-.5)*.085+(fine-.5)*.072+(aggregate-.5)*.028+(streak-.5)*.095;
		float dist=pdps_joint_distance(wp.xz);
		// 20mm actual design width with approximate pixel coverage anti-aliasing.
		// No geometric trench is added and the physical wall remains unchanged.
		float px=max(fwidth(dot(wp.xz,normalize(vec2(.932,-.363)))),.001);
		float seam=clamp((.02+px)*.5-dist,0.,min(.02,px))/px;
		seam*=1.-smoothstep(.08,.30,abs(wn.y));
		grey=mix(grey,.13,seam);
	}
	if(soffit){grey*=mix(1.,.58,smoothstep(.15,.80,abs(wn.y)));}
	ALBEDO=vec3(grey*.98,grey,grey*.97);ROUGHNESS=wall_joint_design?.89:.94;
}
