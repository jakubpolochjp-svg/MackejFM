shader_type spatial;
render_mode cull_disabled;
varying float local_height;
varying float pane;
varying float pane_seed;
varying float pane_height;
uniform float night = 0.0;

void vertex() {
	local_height = VERTEX.y;
	// Exact original GLB glass-tagged vertices from HTML squareGfxGlass.
	// No guessing from masonry color; indices mapped to identical packed topology.
	pane_seed=UV2.x;
	pane_height=UV2.y;
	pane=step(.001,pane_seed);
}

void fragment() {
	vec3 n = normalize(NORMAL);
	// With cull_disabled, Godot already flips back-facing normals before
	// fragment(). A second inversion darkens entire wall polygons.
	vec3 reflection = mat3(INV_VIEW_MATRIX) * reflect(-VIEW,n);
	float facing = clamp(dot(n,VIEW),0.0,1.0);
	float edge = pow(1.0-facing,4.0);
	// Legacy colour-only geometry has no explicit per-window material ID.
	// Never apply world-cell lighting or periodic noise to inferred glazing:
	// a cool wall can otherwise acquire metre-wide rectangular emission bands.
	float foot = mix(.87,1.,smoothstep(.0,1.6,local_height));
	ALBEDO = COLOR.rgb * mix(.98*foot,1.,pane);
	ROUGHNESS = mix(.9,.26,pane);
	SPECULAR = mix(.17,.48,pane);
	vec3 sky = mix(vec3(.045,.037,.03),vec3(.33,.51,.69),smoothstep(.05,.46,reflection.y));
	// The same source room key across a pane, never spatial grids on walls.
	float shop=1.-smoothstep(3.6,4.4,local_height);
	float occupied=step(.63-.44*shop,pane_seed);
	vec3 tint=mix(vec3(.82,.43,.16),vec3(.85,.70,.50),fract(17.*pane_seed));
	EMISSION = pane * (sky * (.08+.16*edge)*(1.-night*.8)+night*occupied*tint*(.09+.13*pane_height));
}
