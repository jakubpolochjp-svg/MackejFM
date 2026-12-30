shader_type spatial;
render_mode cull_disabled;
void fragment(){
	vec2 sample_cell=floor(UV*16.);
	float gravel=fract(52.982*fract(dot(sample_cell,vec2(.06711,.00583))));
	float near_factor=1.-smoothstep(24.,66.,length(VERTEX));
	float rail=1.-smoothstep(.033,.07,abs(abs(UV.x)-.7175));
	float wood=step(abs(fract(UV.y/.64)-.5),.18)*step(abs(UV.x),1.26);
	vec3 bed=vec3(.33,.31,.29)*(.94+.35*(gravel-.5)*near_factor);
	ALBEDO=mix(mix(bed,vec3(.21,.156,.121),wood*near_factor),vec3(.6,.59,.56),rail);
	METALLIC=.63*rail;
	ROUGHNESS=.88-rail*.58;
}
