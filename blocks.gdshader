shader_type spatial;
render_mode cull_disabled;
uniform float night=0.;
varying vec3 pos;
void vertex(){pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
	vec3 n=normalize(NORMAL);
	if(!FRONT_FACING)n=-n;
	NORMAL=n;
	vec3 base=COLOR.rgb;
	float pane=0.;
	float glow=0.;
	if(UV.x>=0.){
		vec2 repeat_uv=fract(UV);
		vec2 aa=clamp(fwidth(UV),vec2(.007),vec2(.16));
		vec2 d=abs(repeat_uv-vec2(.5,.53));
		vec2 edge=smoothstep(vec2(.26,.29)-aa,vec2(.26,.29)+aa,d);
		float frame=(1.-edge.x)*(1.-edge.y)*step(.15,UV.y);
		vec2 inner=smoothstep(vec2(.23,.26)-aa,vec2(.23,.26)+aa,d);
		pane=(1.-inner.x)*(1.-inner.y)*step(.15,UV.y)*smoothstep(.0,.025+aa.x,d.x);
		float lit=fract(dot(floor(pos/vec3(6.,3.2,6.)),vec3(.39,.73,.47)));
		glow=pane*night*step(.67,lit);
		base=mix(base,vec3(.74,.72,.67),frame);
		base=mix(base,mix(vec3(.12,.17,.22),vec3(.31,.38,.43),repeat_uv.y),pane);
		base*=mix(.58,1.,smoothstep(.05,.13,UV.y));
	}else{
		base*=.95+.045*sin(pos.z*5.+pos.x*3.);
	}
	ALBEDO=base;
	ROUGHNESS=mix(.91,.28,pane);
	EMISSION=vec3(.46,.29,.135)*glow;
}
