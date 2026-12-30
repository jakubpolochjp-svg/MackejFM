shader_type spatial;
render_mode cull_disabled;
uniform sampler2D rubik_asphalt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec2 world_xz;
void vertex(){world_xz=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;}
void fragment(){
	float edge=abs(UV.x-.5);
	float margin=1.-smoothstep(.006,.011,abs(edge-.433));
	float dash=(1.-smoothstep(.005,.012,edge))*step(fract(UV.y/8.),.44);
	float grain=fract(52.982*fract(dot(floor(UV*vec2(180.,25.)),vec2(.06711,.00583))));
	vec3 asphalt=vec3(.29,.30,.31)*(.92+.16*grain);
	float local_weight=1.-smoothstep(68.,115.,distance(world_xz,vec2(538.,295.)));
	asphalt=mix(asphalt,texture(rubik_asphalt,(world_xz+vec2(1110.,1070.))/3.).rgb,local_weight);
	ALBEDO=mix(asphalt,mix(vec3(.89,.86,.75),vec3(.88,.86,.78),local_weight),max(margin,dash));
	ROUGHNESS=.78;
}
