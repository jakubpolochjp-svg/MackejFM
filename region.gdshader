shader_type spatial;
render_mode cull_disabled;
#include "res://center_ground.gdshaderinc"
#include "res://network.gdshaderinc"
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D relief : filter_linear, repeat_disable;
uniform float north = 1040.;
uniform float spacing = 1.;
uniform bool rubik_shoulder_enabled=false;
uniform sampler2D rubik_shoulder_mask : filter_linear, repeat_disable;
uniform vec2 rubik_shoulder_origin;
uniform vec2 rubik_shoulder_size;
uniform bool rubik_upper_paving_enabled=false;
uniform sampler2D rubik_upper_paving_mask : filter_nearest, repeat_disable;
uniform vec2 rubik_upper_paving_origin;
uniform vec2 rubik_upper_paving_size;
uniform float rubik_upper_height_base=-20.;
uniform float rubik_upper_height_range=6.;
uniform bool rubik_north_road_enabled=false;
uniform sampler2D rubik_north_road_mask : filter_linear, repeat_disable;
uniform sampler2D rubik_north_asphalt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 rubik_north_road_origin;
uniform vec2 rubik_north_road_size;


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
	vec2 location_xz=world_uv*extent-vec2(1070.,north);
	vec3 detail=ground_sample(location_xz);
	float grass=smoothstep(.02,.07,base.g-base.b)*smoothstep(-.02,.015,base.g-base.r);
	ALBEDO=mix(base*(1.+detail.r*.37+detail.b*.24),lawn_color(base,detail),grass);
	ROUGHNESS=.94;
	surface(world_uv*extent,detail,location_xz,VIEW,NORMAL,ALBEDO,ROUGHNESS);
	// Public C401.02 exact outer marking edges define the north approach
	// surface. The generic terrain road raster omitted the outer lanes.
	// Retexture only the documented common edge range and existing floor.
	if (rubik_north_road_enabled && world_height>-17.5 && world_height<-13.0){
		vec2 world_xz=world_uv*extent-vec2(1070.,north);
		vec2 road_uv=(world_xz-rubik_north_road_origin)/rubik_north_road_size;
		if (all(greaterThanEqual(road_uv,vec2(0.))) && all(lessThanEqual(road_uv,vec2(1.)))){
			float coverage=texture(rubik_north_road_mask,road_uv).r;
			if (coverage>.001){
				ALBEDO=mix(ALBEDO,texture(rubik_north_asphalt,(world_xz+vec2(1110.,1070.))/3.).rgb,coverage);
				ROUGHNESS=mix(ROUGHNESS,.78,coverage);
			}
		}
	}
	// Original upper red tiles are already present, but a small piece of
	// green terrain protruded 5–8 mm above them in the actual render.
	// Reveal the exact original geometry only inside fully covered texels
	// (all four corners + center) and near the measured source height.
	if (rubik_upper_paving_enabled && grass>.03 && world_height>-19.0 && world_height<-15.0){
		vec2 world_xz=world_uv*extent-vec2(1070.,north);
		vec2 muv=(world_xz-rubik_upper_paving_origin)/rubik_upper_paving_size;
		if (all(greaterThanEqual(muv,vec2(0.))) && all(lessThan(muv,vec2(1.)))){
			vec3 mask_value=texture(rubik_upper_paving_mask,muv).rgb;
			float encoded=floor(mask_value.g*255.+.5)*256.+floor(mask_value.b*255.+.5);
			float py=rubik_upper_height_base+encoded/65535.*rubik_upper_height_range;
			if (mask_value.r>.99 && world_height>=py-.004 && world_height<=py+.040){discard;}
		}
	}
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
	ALBEDO*=square_surface(location_xz).x;
}
