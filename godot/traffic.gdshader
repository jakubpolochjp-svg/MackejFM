shader_type spatial;
render_mode cull_disabled;
uniform vec3 paint : source_color;
uniform float lamps;
uniform float brakes;
void fragment(){
	vec3 n=normalize(NORMAL);
	// cull_disabled already applies engine two-sided normal correction.
	vec3 reflected=mat3(INV_VIEW_MATRIX)*reflect(-VIEW,n);
	float sky=smoothstep(-.12,.36,reflected.y);
	float glass=step(.08,COLOR.b-COLOR.r)*(1.-step(.5,UV.y));
	float shine=max(glass,UV.x);
	vec3 base=mix(COLOR.rgb,paint,UV.x);
	ALBEDO=mix(base,vec3(.39,.54,.67),sky*shine*(.16+.2*glass)*(1.-lamps*.75));
	METALLIC=UV.x*.34;
	ROUGHNESS=mix(.69,.22,shine);
	if(UV.y>1.5)EMISSION=vec3(1.,.026,.009)*(.36*lamps+1.55*brakes);
	else if(UV.y>.5)EMISSION=vec3(1.,.94,.76)*lamps*2.35;
}
