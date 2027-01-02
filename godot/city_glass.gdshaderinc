// Analytic reflection of the current sky. No scene capture or extra lights.
uniform vec3 glass_horizon : source_color = vec3(.68,.79,.88);
uniform vec3 glass_zenith : source_color = vec3(.1,.33,.54);
uniform vec3 glass_sun = vec3(0.,1.,0.);
uniform vec3 glass_sun_color : source_color = vec3(1.,.88,.75);
uniform float evening = 0.;

vec3 city_reflection(vec3 ray, float facing, float night_factor) {
	float grazing = 1.-clamp(facing,0.,1.);
	grazing *= grazing;
	float fresnel = .14+.38*grazing*grazing;
	vec3 sky_color = mix(glass_horizon,glass_zenith,smoothstep(.02,.84,ray.y));
	vec3 street = vec3(.13,.105,.087)*(1.-.84*night_factor);
	vec3 backdrop = mix(street,sky_color,smoothstep(-.16,.19,ray.y));
	float sun_dot = max(dot(ray,glass_sun),0.);
	float shine = smoothstep(.96,1.,sun_dot);
	return fresnel*(backdrop+glass_sun_color*shine*shine*(1.-night_factor));
}

vec3 room_light(float seed,float height,float shop,float near_factor) {
	// A smooth switch time per room avoids a whole street switching at once.
	float delay=fract(seed*7.31);
	float active_room=smoothstep(.04+.52*delay,.39+.52*delay,evening);
	float lit=step(.61-.37*shop,seed)*active_room;
	vec3 warm=mix(vec3(1.,.47,.16),vec3(.98,.78,.49),fract(17.*seed));
	vec3 tint=mix(warm,vec3(.62,.81,1.),step(.88,fract(seed*29.)));
	// Variation across the vertical span stays attached to the original pane.
	float shade=step(.54,fract(seed*13.))*smoothstep(.54,.65,height)*near_factor;
	float ceiling=.62+.38*smoothstep(.12,.79,height);
	return tint*(.27+.11*shop)*lit*ceiling*(1.-.47*shade);
}
