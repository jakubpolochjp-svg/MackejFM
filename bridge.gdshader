shader_type spatial;
render_mode cull_disabled;
uniform sampler2D rubik_mark_mask : filter_linear, repeat_disable;
uniform sampler2D rubik_asphalt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec2 world_xz;
varying float world_y;
void vertex(){vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;world_xz=p.xz;world_y=p.y;}
float line_coverage(float d,float halfwidth,float footprint){
	float px=max(footprint,.0001);
	return clamp(halfwidth+px*.5-d,0.,min(2.*halfwidth,px))/px;
}
void fragment(){
	float edge=abs(UV.x-.5);
	float margin=1.-smoothstep(.006,.011,abs(edge-.433));
	float dash=(1.-smoothstep(.005,.012,edge))*step(fract(UV.y/8.),.44);
	// Analytic pixel coverage for the existing generic lower/approach
	// markings only. Original lane axes, dimensions and CAD masks unchanged.
	float local_aa=1.-smoothstep(180.,230.,distance(world_xz,vec2(538.,295.)));
	float aa_margin=line_coverage(abs(edge-.433),.0085,fwidth(UV.x));
	float aa_dash=line_coverage(edge,.0085,fwidth(UV.x))*line_coverage(abs(fract(UV.y/8.+.28)-.5),.22,fwidth(UV.y/8.));
	margin=mix(margin,aa_margin,local_aa);
	dash=mix(dash,aa_dash,local_aa);
	float grain=fract(52.982*fract(dot(floor(UV*vec2(180.,25.)),vec2(.06711,.00583))));
	vec3 asphalt=vec3(.29,.30,.31)*(.92+.16*grain);
	// Use the original ROADKIT243 asphalt map throughout all four
	// ramps, not the checker-cell generic fallback halfway along a ramp.
	// The rest of the city retains the old fallback.
	float local_weight=1.-smoothstep(180.,230.,distance(world_xz,vec2(538.,295.)));
	asphalt=mix(asphalt,texture(rubik_asphalt,(world_xz+vec2(1110.,1070.))/3.).rgb,local_weight);
	// Exact traced upper-road markings replace the generic per-ribbon line
	// only inside the calibrated aerial reference, never on the lower tunnel.
	vec2 pp=world_xz.x*vec2(6.93969621,1.57657483)+world_xz.y*vec2(-1.72340298,6.71544986)+vec2(-2695.07389,-2548.40954);
	float edge_distance=min(min(pp.x,1114.-pp.x),min(pp.y+110.,750.-pp.y));
	float ext_corridor=1.-smoothstep(68.,88.,abs(pp.x-mix(472.,585.,step(634.,pp.y))));
	float in_original=step(0.,pp.y)*step(pp.y,634.);
	vec2 maskuv=(world_xz-vec2(470.,220.))/160.;
	float mask_inside=step(0.,maskuv.x)*step(maskuv.x,1.)*step(0.,maskuv.y)*step(maskuv.y,1.);
	float cad_mask=texture(rubik_mark_mask,clamp(maskuv,vec2(0.),vec2(1.))).r*mask_inside;
	float traced=max(smoothstep(-6.,15.,edge_distance)*max(in_original,ext_corridor),cad_mask)*step(-22.0,world_y);
	ALBEDO=mix(asphalt,mix(vec3(.89,.86,.75),vec3(.9,.9,.88),local_weight),max(margin,dash)*(1.-traced));
	ROUGHNESS=.78;
}
