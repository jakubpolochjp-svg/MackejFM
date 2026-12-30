shader_type spatial;
render_mode cull_disabled;
uniform bool soffit=false;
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
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);}
void fragment(){
	float broad=noise3(wp*.8);
	float fine=noise3(wp*16.);
	float aggregate=noise3(wp*63.);
	float grey=.34+(broad-.5)*.045+(fine-.5)*.055+(aggregate-.5)*.035;
	// Narrow, subtle expansion joints along the actual Hlavni trida direction.
	float axis=dot(wp.xz,vec2(.931,-.364));
	float seam=1.-smoothstep(.007,.023,abs(fract(axis/4.2)-.5));
	grey-=seam*.045*(1.-abs(wn.y));
	if(soffit){grey*=mix(1.,.58,smoothstep(.15,.80,abs(wn.y)));}
	ALBEDO=vec3(grey*.98,grey,grey*.97);ROUGHNESS=.94;
}
