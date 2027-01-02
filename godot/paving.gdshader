shader_type spatial;
render_mode cull_disabled;
#include "res://center_ground.gdshaderinc"
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic;

varying vec2 world_meters;
void vertex() {
	world_meters = VERTEX.xz + vec2(174.,368.);
}

#include "res://network.gdshaderinc"
void fragment() {
	vec3 base = texture(atlas, UV).rgb;
	vec2 tile = world_meters / vec2(0.27,0.18);
	vec2 footprint = fwidth(tile);
	tile.x += 0.5 * mod(floor(tile.y),2.0);
	vec2 joint = 0.5 - abs(fract(tile)-0.5);
	vec2 edge = smoothstep(vec2(0.0),0.045 + footprint, joint);
	float stone = fract(52.982 * fract(dot(floor(tile), vec2(0.06711,0.00583))));
	float fade = 1.0 - smoothstep(0.14,0.65,max(footprint.x,footprint.y));
	float paving = 1.0 - smoothstep(0.012,0.052,base.g-base.b);
	float grass = smoothstep(0.018,0.07,base.g-base.b)*smoothstep(-0.02,0.015,base.g-base.r);
	vec2 location_xz=world_meters-vec2(174.,368.);
	vec3 detail=ground_sample(location_xz);
	vec3 lawn=lawn_color(base,detail);
	vec3 paving_color = base * mix(1.0, (0.73 + 0.27*edge.x*edge.y)*(0.91+0.16*stone),fade*paving);
	ALBEDO = mix(paving_color*(1.+detail.r*.43+detail.b*.22),lawn,grass);
	ROUGHNESS = 0.93;
	vec3 original = ALBEDO;
	surface(world_meters+vec2(896.,672.),detail,location_xz,VIEW,NORMAL,ALBEDO,ROUGHNESS);
	// Řeznická approach. The road centreline continues over the stone square.
	// Keep the traffic geometry intact. Use the surveyed facade lines as
	// sidewalk offsets and round the return at the corner of Wolfův dům.
	vec2 p = location_xz;
	float aa = clamp(max(footprint.x*.27,footprint.y*.18),.012,.22);
	if(p.x>39. && p.x<79. && p.y> -22. && p.y<12.){
		float blend = smoothstep(39.,42.,p.x)*(1.-smoothstep(76.,79.,p.x));
		blend *= smoothstep(-22.,-19.,p.y)*(1.-smoothstep(9.,12.,p.y));
		vec2 q = p-vec2(72.3,-12.5);
		vec2 corner = vec2(-q.x-.08*q.y,.08*q.x-q.y);
		float wolf = length(max(corner,vec2(0.)))+min(max(corner.x,corner.y),0.)-1.42;
		float north = p.y+19.9-.115*(p.x-61.6)-1.96;
		float d = min(north,wolf);
		float walk = 1.-smoothstep(-aa,aa,d);
		float curb = 1.-smoothstep(.072-aa,.072+aa,abs(d));
		float drain = 1.-smoothstep(.095-aa,.095+aa,abs(d-.19));
		vec2 block = vec2(p.x+.1*p.y,p.y-.1*p.x)/vec2(.65,.39);
		vec2 joint_dist = (.5-abs(fract(block)-.5))*vec2(.65,.39);
		float line = 1.-smoothstep(.0,.018+aa,min(joint_dist.x,joint_dist.y));
		vec3 flags = vec3(.54,.51,.46)*(.98+detail.r*.47+detail.b*.24-line*.26*fade);
		vec3 setts = mix(vec3(.425,.404,.37)*(1.+detail.r*.53+detail.b*.27),original,paving);
		vec3 apron = mix(setts*(1.-drain*.25),flags,walk);
		apron = mix(apron,flags*1.16,curb);
		float stone_end = 1.-smoothstep(-aa,aa,p.x-75.5+.075*(p.y+15.));
		float coverage = blend*max(stone_end,walk);
		ALBEDO = mix(ALBEDO,apron,coverage);
		ROUGHNESS = mix(ROUGHNESS,.93,coverage);
	}
	vec2 center_delta=location_xz-vec2(21.93625,.1775);
	float ring=granite_ring(center_delta,3.54,aa)*granite_ring(center_delta,4.35,aa);
	float shade=square_surface(location_xz).x;
	float apron_mask=1.-smoothstep(4.65-aa,4.65+aa,length(center_delta));
	vec3 granite=vec3(.425,.411,.385)*(1.+detail.r*.52+detail.b*.19);
	granite*=mix(1.,(.72+.28*edge.x*edge.y)*(.9+.17*stone),fade);
	ALBEDO=mix(ALBEDO,granite,apron_mask)*shade*ring;
}
