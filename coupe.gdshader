shader_type spatial;
render_mode cull_disabled;
varying vec3 local;
void vertex(){local=VERTEX;}
void fragment(){
	if(!FRONT_FACING) NORMAL=-NORMAL;
	vec3 reflection=mat3(INV_VIEW_MATRIX)*reflect(-VIEW,normalize(NORMAL));
	float rim=pow(1.-clamp(dot(normalize(NORMAL),VIEW),0.,1.),3.);
	float painted=step(.5,UV.x);
	float dx=abs(abs(local.x)-.185);
	float stripe=(1.-smoothstep(.104,.111,dx))*smoothstep(.65,.8,local.y);
	vec3 coat=mix(vec3(.018,.39,.52),vec3(.86,.95,.89),stripe);
	ALBEDO=mix(COLOR.rgb,coat,painted);
	METALLIC=mix(.3,.55,painted);
	ROUGHNESS=mix(.28,.2,painted);
	EMISSION=painted*coat*(.045+rim*.16+.055*smoothstep(0.,.75,reflection.y));
}
