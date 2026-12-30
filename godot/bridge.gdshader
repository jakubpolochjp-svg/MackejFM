shader_type spatial;
render_mode cull_disabled;
void fragment(){
	float edge=abs(UV.x-.5);
	float margin=1.-smoothstep(.006,.011,abs(edge-.433));
	float dash=(1.-smoothstep(.005,.012,edge))*step(fract(UV.y/8.),.44);
	float grain=fract(52.982*fract(dot(floor(UV*vec2(180.,25.)),vec2(.06711,.00583))));
	vec3 asphalt=vec3(.29,.30,.31)*(.92+.16*grain);
	ALBEDO=mix(asphalt,vec3(.89,.86,.75),max(margin,dash));
	ROUGHNESS=.78;
}
