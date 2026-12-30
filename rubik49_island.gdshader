shader_type spatial;
render_mode cull_disabled;
uniform bool tactile=false;
varying vec3 wp;
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
	vec2 p=wp.xz;
	float grain=hash(floor(p*95.));
	float brushed=hash(vec2(floor(p.x*18.),floor(p.y*160.)));
	float panel=1.-smoothstep(.005,.025,abs(fract(p.x/3.3)-.5));
	vec3 col=vec3(.62,.55,.44)*(0.94+.08*grain+.03*brushed)-panel*.035;
	if(tactile){
		vec2 f=fract(p*20.)-.5;
		float dotb=1.-smoothstep(.18,.27,length(f));
		col=vec3(.83,.80,.69)*(0.91+.06*grain+.05*dotb);
	}
	ALBEDO=col;ROUGHNESS=.93;
}
