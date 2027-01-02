shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled;

varying float strength;
void vertex(){
	vec3 center=MODELVIEW_MATRIX[3].xyz;
	float distance_m=length(center);
	// Camera-facing glow with depth testing, pulled just clear of the lens.
	VERTEX=center+vec3(VERTEX.xy,.24);
	MODELVIEW_MATRIX=mat4(1.);
	strength=smoothstep(.8,2.4,distance_m)*(1.-smoothstep(27.,64.,distance_m));
}
void fragment(){
	vec2 p=UV*2.-1.;
	float r2=dot(p,p);
	float fade=max(0.,1.-r2);
	float glow=fade*fade*(.085/(.23+4.*r2)+.32*exp(-38.*r2));
	ALBEDO=COLOR.rgb;
	ALPHA=glow*strength*COLOR.a;
}
