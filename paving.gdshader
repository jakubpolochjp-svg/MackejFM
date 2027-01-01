shader_type spatial;
render_mode cull_disabled;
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
	surface(world_meters+vec2(896.,672.),detail,location_xz,VIEW,NORMAL,ALBEDO,ROUGHNESS);
}
