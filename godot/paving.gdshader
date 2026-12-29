shader_type spatial;
render_mode cull_disabled;
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic;

void fragment() {
	vec3 base = texture(atlas, UV).rgb;
	vec2 tile = UV * vec2(384.0,306.0) / vec2(0.27,0.18);
	vec2 footprint = fwidth(tile);
	tile.x += 0.5 * mod(floor(tile.y),2.0);
	vec2 joint = 0.5 - abs(fract(tile)-0.5);
	vec2 edge = smoothstep(vec2(0.0),0.045 + footprint, joint);
	float stone = fract(52.982 * fract(dot(floor(tile), vec2(0.06711,0.00583))));
	float fade = 1.0 - smoothstep(0.14,0.65,max(footprint.x,footprint.y));
	float paving = 1.0 - smoothstep(0.012,0.052,base.g-base.b);
	ALBEDO = base * mix(1.0, (0.73 + 0.27*edge.x*edge.y)*(0.91+0.16*stone),fade*paving);
	ROUGHNESS = 0.93;
}
