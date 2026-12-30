shader_type spatial;
render_mode cull_disabled;
#include "res://network.gdshaderinc"
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D relief : filter_linear, repeat_disable;
uniform float north = 1040.;
uniform float spacing = 1.;
varying vec2 world_uv;
void vertex() {
	vec2 metres=(MODEL_MATRIX*vec4(VERTEX,1.)).xz+vec2(1070.,north);
	vec2 texel=vec2(1.)/vec2(textureSize(relief,0));
	vec2 uv=(metres/spacing+.5)*texel;
	VERTEX.y=textureLod(relief,uv,0.).r;
	vec2 dx=vec2(texel.x,0.);
	vec2 dz=vec2(0.,texel.y);
	float sx=textureLod(relief,uv+dx,0.).r-textureLod(relief,uv-dx,0.).r;
	float sz=textureLod(relief,uv+dz,0.).r-textureLod(relief,uv-dz,0.).r;
	NORMAL=normalize(vec3(-sx,2.*spacing,-sz));
	world_uv=metres/extent;
}
void fragment(){
	vec3 base=texture(atlas,world_uv).rgb;
	vec2 grain=floor(world_uv*extent*22.);
	float fleck=fract(52.982*fract(dot(grain,vec2(.06711,.00583))));
	float close=1.-smoothstep(3.,16.,length(VERTEX));
	float grass=smoothstep(.02,.07,base.g-base.b)*smoothstep(-.02,.015,base.g-base.r);
	ALBEDO=base*mix(vec3(1.),vec3(.69,.91,.56),grass)*(1.+(fleck-.5)*.32*close);
	ROUGHNESS=.94;
	surface(world_uv*extent,VIEW,NORMAL,ALBEDO,ROUGHNESS);
}
