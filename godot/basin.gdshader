shader_type spatial;
render_mode cull_disabled;
#include "res://city_glass.gdshaderinc"
uniform float night=0.;
uniform vec2 origin=vec2(0.);
uniform vec2 impacts=vec2(1.43,.44);
varying vec2 basin;

void vertex(){
	basin=VERTEX.xz-origin;
}

void fragment(){
	vec2 p=basin;
	vec2 orthogonal=vec2(-impacts.y,impacts.x);
	float r=min(min(length(p-impacts),length(p+impacts)),min(length(p-orthogonal),length(p+orthogonal)));
	if(impacts.y>1.)r=length(abs(p)-impacts);
	float wave=sin(26.*r-TIME*6.2)*exp(-2.8*r);
	float secondary=sin(dot(p,vec2(8.,4.))+TIME*1.35)+sin(dot(p,vec2(-4.,11.))-TIME*1.8);
	vec2 ripple=vec2(wave+.24*secondary,cos(18.*r-TIME*4.3)*exp(-2.*r)-.18*secondary);
	vec3 normal=normalize(vec3(.18*ripple.x,1.,.18*ripple.y));
	vec3 view=mat3(INV_VIEW_MATRIX)*VIEW;
	vec3 ray=reflect(-view,normal);
	float foam=(1.-smoothstep(.0,.17,r))*(.55+.24*wave);
	ALBEDO=mix(vec3(.06,.205,.215)+.02*secondary,vec3(.78,.89,.86),foam);
	EMISSION=city_reflection(ray,dot(normal,view),night)*.87+vec3(.008,.025,.032)*night;
	NORMAL=mat3(VIEW_MATRIX)*normal;
	ROUGHNESS=.16+.18*foam;
	SPECULAR=.64;
}
