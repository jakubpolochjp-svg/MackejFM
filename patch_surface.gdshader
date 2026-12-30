shader_type spatial;
render_mode cull_disabled;
#include "res://network.gdshaderinc"
// Mesh UVs are patch-wide and identical on neighbouring tile edges.
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
void fragment() {
	vec3 base=texture(atlas,UV).rgb;
	vec2 metres=UV*extent;
	vec2 grain=floor(metres*22.);
	float fleck=fract(52.982*fract(dot(grain,vec2(.06711,.00583))));
	float close=1.-smoothstep(3.,16.,length(VERTEX));
	float grass=smoothstep(.02,.07,base.g-base.b)*smoothstep(-.02,.015,base.g-base.r);
	ALBEDO=base*mix(vec3(1.),vec3(.69,.91,.56),grass)*(1.+(fleck-.5)*.32*close);
	ROUGHNESS=.94;
	surface(metres,VIEW,NORMAL,ALBEDO,ROUGHNESS);
}
