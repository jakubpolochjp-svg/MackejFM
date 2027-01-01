uniform sampler2D street_detail : filter_linear_mipmap, repeat_enable;
// One periodic sample per ground fragment. Derivatives choose a prefiltered
// scale even at grazing angles. World coordinates keep streamed edges aligned.
vec3 ground_sample(vec2 world_pos){
	return texture(street_detail,world_pos/6.4).rgb-vec3(.5);
}
vec3 lawn_color(vec3 base,vec3 detail){
	float cover=detail.g*.68+detail.b*.46;
	return base*vec3(.72,.855,.61)*(1.+cover)+vec3(.028,.009,-.008)*detail.b;
}
