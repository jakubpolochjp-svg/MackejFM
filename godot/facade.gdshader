shader_type spatial;
render_mode cull_disabled;
varying vec3 world_pos;
varying float pane;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz;
	// Untextured models store cool dark glazing and warm masonry as vertex colours.
	float upright = 1.0 - smoothstep(.08,.32,abs(NORMAL.y));
	pane = upright * smoothstep(.018,.058,COLOR.b-COLOR.r)
		* (1.0-smoothstep(.47,.64,COLOR.b)) * step(COLOR.g-.008,COLOR.b);
}

void fragment() {
	vec3 n = normalize(NORMAL);
	if (!FRONT_FACING) n = -n;
	NORMAL = n;
	vec3 reflection = mat3(INV_VIEW_MATRIX) * reflect(-VIEW,n);
	float facing = clamp(dot(n,VIEW),0.0,1.0);
	float edge = pow(1.0-facing,4.0);
	float near_weight = 1.0-smoothstep(8.,34.,length(VERTEX));
	vec3 grain = floor(world_pos*62.);
	float fleck = fract(52.982 * fract(dot(grain,vec3(.06711,.00583,.03171))));
	float plaster = .95 + (fleck-.5)*.068*near_weight;
	float foot = mix(.76,1.,smoothstep(.0,1.6,world_pos.y-MODEL_MATRIX[3].y));
	ALBEDO = COLOR.rgb * mix(plaster*foot,.61,pane);
	ROUGHNESS = mix(.9,.17,pane);
	SPECULAR = mix(.17,.65,pane);
	vec3 sky = mix(vec3(.045,.037,.03),vec3(.33,.51,.69),smoothstep(.05,.46,reflection.y));
	EMISSION = pane * sky * (.12+.36*edge);
}
