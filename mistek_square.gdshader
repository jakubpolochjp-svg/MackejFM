shader_type spatial;
render_mode cull_disabled;
#include "res://street_detail.gdshaderinc"
uniform bool arcade=false;
varying vec2 world_meters;
void vertex(){world_meters=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;}
void fragment(){
	vec3 detail=ground_sample(world_meters);
	vec2 tile=world_meters/vec2(.145,.125);
	if(arcade){
		vec2 along=vec2(.515,.857);
		tile=vec2(dot(world_meters,along),dot(world_meters,vec2(along.y,-along.x)))/vec2(.54,.36);
	}
	vec2 footprint=fwidth(tile);
	tile.x+=.5*mod(floor(tile.y),2.);
	vec2 cell=floor(tile);
	vec2 edge=min(fract(tile),1.-fract(tile));
	vec2 joint=smoothstep(vec2(.018),vec2(.055)+footprint,edge);
	float stone=fract(52.982*fract(dot(cell,vec2(.06711,.00583))));
	float fade=1.-smoothstep(.15,.7,max(footprint.x,footprint.y));
	float pattern=mix(1.,(.69+.31*joint.x*joint.y)*(.9+.16*stone),fade);
	ALBEDO=(arcade?vec3(.403,.394,.364):vec3(.485,.466,.437))*pattern*(1.+detail.r*.56+detail.b*.29);
	ROUGHNESS=.87+.12*detail.r;
}
