shader_type spatial;
render_mode cull_disabled;
#include "res://center_ground.gdshaderinc"
#include "res://street_detail.gdshaderinc"
uniform float night=0.;
uniform bool arcade=false;
varying vec2 world_meters;
void vertex(){world_meters=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;}
void fragment(){
	vec3 detail=ground_sample(world_meters);
	vec2 axis=vec2(.515,.857);
	vec2 local=vec2(dot(world_meters,axis),dot(world_meters,vec2(axis.y,-axis.x)));
	vec2 tile=local/vec2(.165,.135);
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
	vec2 mask=square_surface(world_meters);
	float px=length(fwidth(world_meters));
	float aa=clamp(px,.015,.25);
	if(!arcade){
		float perimeter=mask.y*6.;
		float edge_band=1.-smoothstep(.12,.22+aa,abs(perimeter-1.42));
		float verge=1.-smoothstep(1.13-aa,1.13+aa,perimeter);
		ALBEDO=mix(ALBEDO,ALBEDO*vec3(1.12,1.11,1.07),verge);
		ALBEDO*=1.-edge_band*.31;
		ALBEDO*=granite_ring(world_meters-vec2(-448.6,1123.55),3.88,px);
		ALBEDO*=granite_ring(world_meters-vec2(-453.25,1162.35),2.38,px);
	}else{
		ALBEDO*=vec3(1.13,1.085,1.01);
	}
	ALBEDO*=mask.x;
	// Warm spill from the shopfronts along the covered walkway.
	if(arcade){
		float row=dot(world_meters,axis);
		float light=.5+.5*cos(row*1.12);
		EMISSION=vec3(.112,.066,.029)*night*(.23+.77*light*light)*mask.x;
	}
}
