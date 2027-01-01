shader_type spatial;
render_mode cull_disabled;
#include "res://network.gdshaderinc"
// Mesh UVs are patch-wide and identical on neighbouring tile edges.
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 detail_origin;
void fragment() {
	vec3 base=texture(atlas,UV).rgb;
	vec2 metres=UV*extent;
	vec2 location_xz=metres+detail_origin;
	vec3 detail=ground_sample(location_xz);
	float grass=smoothstep(.02,.07,base.g-base.b)*smoothstep(-.02,.015,base.g-base.r);
	ALBEDO=mix(base*(1.+detail.r*.37+detail.b*.24),lawn_color(base,detail),grass);
	ROUGHNESS=.94;
	surface(metres,detail,location_xz,VIEW,NORMAL,ALBEDO,ROUGHNESS);
}
