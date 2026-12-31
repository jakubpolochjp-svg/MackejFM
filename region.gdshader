shader_type spatial;
render_mode cull_disabled;
#include "res://network.gdshaderinc"
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D relief : filter_linear, repeat_disable;
uniform float north = 1040.;
uniform float spacing = 1.;
uniform bool rubik_shoulder_enabled=false;
uniform sampler2D rubik_shoulder_mask : filter_linear, repeat_disable;
uniform vec2 rubik_shoulder_origin;
uniform vec2 rubik_shoulder_size;
varying vec2 world_uv;
varying float world_height;
float shoulder_hash(vec3 p){
	p=fract(p*0.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);
}
float shoulder_noise(vec3 p){
	vec3 i=floor(p);vec3 f=fract(p);f=f*f*(3.-2.*f);
	return mix(mix(mix(shoulder_hash(i),shoulder_hash(i+vec3(1,0,0)),f.x),mix(shoulder_hash(i+vec3(0,1,0)),shoulder_hash(i+vec3(1,1,0)),f.x),f.y),
	mix(mix(shoulder_hash(i+vec3(0,0,1)),shoulder_hash(i+vec3(1,0,1)),f.x),mix(shoulder_hash(i+vec3(0,1,1)),shoulder_hash(i+vec3(1,1,1)),f.x),f.y),f.z);
}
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
	world_height=VERTEX.y;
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
	// Green terrain only inside the exact already-visible paved strip plan,
	// and only at lower-road elevations. No geometry/collision change.
	if (rubik_shoulder_enabled && grass>.03 && world_height>-24.6 && world_height<-22.0){
		vec2 world_xz=world_uv*extent-vec2(1070.,north);
		vec2 muv=(world_xz-rubik_shoulder_origin)/rubik_shoulder_size;
		if (all(greaterThanEqual(muv,vec2(0.))) && all(lessThanEqual(muv,vec2(1.)))){
			float coverage=texture(rubik_shoulder_mask,muv).r*smoothstep(.03,.16,grass);
			vec3 wp=vec3(world_xz.x,world_height,world_xz.y);
			float grey=.34+(shoulder_noise(wp*.8)-.5)*.045+(shoulder_noise(wp*16.)-.5)*.055+(shoulder_noise(wp*63.)-.5)*.035;
			ALBEDO=mix(ALBEDO,vec3(grey*.98,grey,grey*.97),coverage);
			ROUGHNESS=mix(ROUGHNESS,.94,coverage);
		}
	}
}
