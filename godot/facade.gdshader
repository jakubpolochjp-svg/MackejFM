shader_type spatial;
render_mode cull_disabled;
#include "res://city_glass.gdshaderinc"
uniform sampler2D plaster_grain : repeat_enable, filter_linear_mipmap;
uniform bool finishes=false;
varying vec2 wall_uv;
varying float local_height;
varying float pane;
varying float pane_seed;
varying float pane_height;
uniform float night = 0.0;

void vertex() {
	local_height = VERTEX.y;
	wall_uv=vec2(abs(NORMAL.x)>abs(NORMAL.z)?VERTEX.z:VERTEX.x,VERTEX.y)/vec2(4.5,9.);
	// Exact original GLB glass-tagged vertices from HTML squareGfxGlass.
	// No guessing from masonry color; indices mapped to identical packed topology.
	pane_seed=UV2.x;
	pane_height=UV2.y;
	// Site meshes use world-space vertices. Negative UV2.y distinguishes
	// them from the original HTML tags (0..1), including unglazed masonry.
	if(UV2.y < -1.5){
		float datum=floor((UV2.y+.25)*.5);
		pane_height=UV2.y-2.*datum;
		local_height=VERTEX.y-datum*.01;
	}
	pane=step(.001,pane_seed);
}

void fragment() {
	vec3 n = normalize(NORMAL);
	// With cull_disabled, Godot already flips back-facing normals before
	// fragment(). A second inversion darkens entire wall polygons.
	float close_up=1.-smoothstep(20.,74.,length(VERTEX));
	float foot=mix(.78,1.,smoothstep(.0,1.35,local_height));
	vec3 paint=COLOR.rgb*mix(.98*foot,1.,pane);
	if(finishes && close_up>0. && pane<.001 && abs((mat3(INV_VIEW_MATRIX)*n).y)<.18){
		float grain=texture(plaster_grain,wall_uv).r;
		paint*=mix(1.,clamp(2.*grain,.87,1.095),close_up);
	}
	ALBEDO=paint;
	ROUGHNESS=mix(.9,.22,pane);
	SPECULAR=mix(.17,.48,pane);
	if(pane>.001){
		vec3 ray=mat3(INV_VIEW_MATRIX)*reflect(-VIEW,n);
		float shop=1.-smoothstep(3.6,4.4,local_height);
		EMISSION = pane*(city_reflection(ray,dot(n,VIEW),night)+room_light(pane_seed,pane_height,shop,close_up));
	}else{
		EMISSION=vec3(0.);
	}
}
