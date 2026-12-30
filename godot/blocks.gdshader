shader_type spatial;
render_mode cull_disabled;
uniform float night=0.;
varying float replacement_slot;
// UV2.x identifies the detailed replacement. Slot zero is always a plain block.
uniform sampler2D replacements : filter_nearest, repeat_disable;
void vertex(){
	replacement_slot=UV2.x;
	if(UV2.x>.5 && textureLod(replacements,vec2((UV2.x+.5)/1024.,.5),0.).r>.5){
		VERTEX=vec3(0.);
	}
}
void fragment(){
	// Fragment guard also prevents a detailed model/fallback depth conflict
	// if a Compatibility driver does not collapse a vertex as expected.
	if(replacement_slot>.5 && texture(replacements,vec2((replacement_slot+.5)/1024.,.5)).r>.5)discard;
	vec3 n=normalize(NORMAL);
	if(!FRONT_FACING)n=-n;
	NORMAL=n;
	vec3 base=COLOR.rgb;
	float detail=1.-smoothstep(24.,92.,length(VERTEX));
	float pane=0.;
	float glow=0.;
	if(UV.x>=0.){
		vec2 repeat_uv=fract(UV);
		vec2 aa=clamp(fwidth(UV),vec2(.007),vec2(.16));
		vec2 d=abs(repeat_uv-vec2(.5,.53));
		vec2 edge=smoothstep(vec2(.26,.29)-aa,vec2(.26,.29)+aa,d);
		float frame=(1.-edge.x)*(1.-edge.y)*step(.15,UV.y);
		vec2 inner=smoothstep(vec2(.23,.26)-aa,vec2(.23,.26)+aa,d);
		pane=(1.-inner.x)*(1.-inner.y)*step(.15,UV.y)*smoothstep(.0,.025+aa.x,d.x);
		// A complete window has one seed; no world-grid divisions inside it.
		float lit=fract(dot(floor(UV),vec2(.39,.73)));
		glow=pane*night*step(.67,lit);
		float sill=(1.-smoothstep(.26,.31,d.x))*(1.-smoothstep(.009,.028,abs(repeat_uv.y-.226)))*step(.15,UV.y);
		float lintel=(1.-smoothstep(.25,.28,d.x))*(1.-smoothstep(.012,.065,abs(repeat_uv.y-.803)));
		base*=1.-.24*lintel*detail;
		base=mix(base,vec3(.74,.72,.67),max(frame,sill*detail));
		pane*=1.-.84*detail*(1.-smoothstep(.007,.018+aa.y,abs(repeat_uv.y-.645)));
		base=mix(base,mix(vec3(.12,.17,.22),vec3(.31,.38,.43),repeat_uv.y),pane);
		base*=mix(.58,1.,smoothstep(.05,.13,UV.y));
	}else{
		// No fake stripes across solid gables, roof planes or blank facades.
		base*=.97;
	}
	ALBEDO=base;
	ROUGHNESS=mix(.91,.28,pane);
	EMISSION=vec3(.46,.29,.135)*glow;
}
