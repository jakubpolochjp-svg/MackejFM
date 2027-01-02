shader_type spatial;
render_mode cull_disabled;
#include "res://city_glass.gdshaderinc"
uniform float night=0.;
varying float replacement_slot;
varying vec2 finish_uv;
uniform sampler2D roof_tiles : repeat_enable, filter_linear_mipmap;
uniform sampler2D plaster_grain : repeat_enable, filter_linear_mipmap;
uniform bool finishes=true;
// UV2.x identifies the detailed replacement. Slot zero is always a plain block.
uniform sampler2D replacements : filter_nearest, repeat_disable;
void vertex(){
	replacement_slot=UV2.x;
	// Planar UVs from each face's tangent preserve the ridge direction.
	vec2 slope=NORMAL.xz * inversesqrt(max(.00001,dot(NORMAL.xz,NORMAL.xz)));
	vec2 tangent=vec2(slope.y,-slope.x);
	finish_uv=UV.x< -1.5 ? vec2(dot(VERTEX.xz,tangent)/3.6,dot(VERTEX.xz,slope)/2.8)
		: vec2(dot(VERTEX.xz,tangent)/4.5,VERTEX.y/9.);
	if(UV2.x>.5 && textureLod(replacements,vec2((UV2.x+.5)/float(textureSize(replacements,0).x),.5),0.).r>.5){
		VERTEX=vec3(0.);
	}
}
void fragment(){
	// Fragment guard also prevents a detailed model/fallback depth conflict
	// if a Compatibility driver does not collapse a vertex as expected.
	if(replacement_slot>.5 && texture(replacements,vec2((replacement_slot+.5)/float(textureSize(replacements,0).x),.5)).r>.5)discard;
	vec3 n=normalize(NORMAL);
	// Godot handles two-sided normals with cull_disabled. Do not flip
	// them twice: that makes fallback facades look patchy.
	vec3 base=COLOR.rgb;
	float detail=1.-smoothstep(24.,92.,length(VERTEX));
	// Single-channel masks from the original HTML. Leave flat roof caps
	// and all authored detailed buildings alone. Mipmaps filter grazing views.
	if(finishes && detail>0.){
		if(UV.x< -1.5){
			float tile=texture(roof_tiles,finish_uv).r;
			base*=mix(1.,clamp(tile*2.15,.58,1.42),detail);
		}else if(UV.x>=0. || abs((INV_VIEW_MATRIX*vec4(n,0.)).y)<.2){
			float plaster=texture(plaster_grain,finish_uv).r;
			base*=mix(1.,clamp(plaster*2.0,.82,1.12),detail);
		}
	}
	float pane=0.;
	vec3 glass_light=vec3(0.);
	if(UV.x>=0.){
		vec2 repeat_uv=fract(UV);
		vec2 aa=clamp(fwidth(UV),vec2(.007),vec2(.16));
		vec2 d=abs(repeat_uv-vec2(.5,.53));
		vec2 edge=smoothstep(vec2(.26,.29)-aa,vec2(.26,.29)+aa,d);
		float frame=(1.-edge.x)*(1.-edge.y)*step(.15,UV.y);
		vec2 inner=smoothstep(vec2(.23,.26)-aa,vec2(.23,.26)+aa,d);
		pane=(1.-inner.x)*(1.-inner.y)*step(.15,UV.y)*smoothstep(.0,.025+aa.x,d.x);
		// A complete window has one seed; no world-grid divisions inside it.
		float seed=fract(dot(floor(UV),vec2(.391,.733))+replacement_slot*.217+dot(COLOR.rgb,vec3(.61,.79,.27)));
		float sill=(1.-smoothstep(.26,.31,d.x))*(1.-smoothstep(.009,.028,abs(repeat_uv.y-.226)))*step(.15,UV.y);
		float lintel=(1.-smoothstep(.25,.28,d.x))*(1.-smoothstep(.012,.065,abs(repeat_uv.y-.803)));
		base*=1.-.24*lintel*detail;
		base=mix(base,vec3(.74,.72,.67),max(frame,sill*detail));
		pane*=1.-.84*detail*(1.-smoothstep(.007,.018+aa.y,abs(repeat_uv.y-.645)));
		base=mix(base,mix(vec3(.12,.17,.22),vec3(.31,.38,.43),repeat_uv.y),pane);
		// Inset glazing and a narrow contact shadow under each sill.
		float shade=(1.-smoothstep(.0,.08,repeat_uv.x-.27))*pane;
		shade=max(shade,pane*smoothstep(.68,.80,repeat_uv.y));
		float below=(1.-smoothstep(.23,.30,d.x))*smoothstep(.14,.22,repeat_uv.y)*(1.-step(.223,repeat_uv.y));
		base*=1.-detail*(.28*shade+.22*below);
		base*=mix(.58,1.,smoothstep(.05,.13,UV.y));
		if(pane>.001){
			vec3 ray=mat3(INV_VIEW_MATRIX)*reflect(-VIEW,n);
			glass_light=pane*(city_reflection(ray,dot(n,VIEW),night)*detail+room_light(seed,repeat_uv.y,0.,detail));
		}
	}else{
		// No fake stripes across solid gables, roof planes or blank facades.
		base*=.97;
	}
	ALBEDO=base;
	ROUGHNESS=mix(.91,.28,pane);
	EMISSION=glass_light;
}
