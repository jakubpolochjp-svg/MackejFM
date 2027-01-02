uniform sampler2D center_relief : filter_linear_mipmap,repeat_disable;
uniform vec2 center_origin=vec2(99999.);

vec2 square_surface(vec2 position_m){
	vec2 delta=abs(position_m-center_origin);
	float radius=max(delta.x,delta.y);
	if(radius>=128.)return vec2(1.,0.);
	vec2 texcoord=(position_m-center_origin)/256.+vec2(.5+.5/1024.);
	vec2 mask=texture(center_relief,texcoord).ra;
	return mix(mask,vec2(1.,0.),smoothstep(106.,127.,radius));
}

// Inlaid granite bands around the water and the monument. The footprint
// filters thin stone courses at a distance, without a second layer of geometry.
float granite_ring(vec2 p,float radius,float pixel_size){
	float d=abs(length(p)-radius);
	float aa=clamp(pixel_size,.012,.22);
	float border=1.-smoothstep(.24-aa,.24+aa,d);
	float core=1.-smoothstep(.135-aa,.135+aa,d);
	return 1.+(.2*border-.53*core)*(1.-smoothstep(.17,.61,pixel_size));
}
