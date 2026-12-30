shader_type sky;
uniform sampler2D weather : repeat_enable,filter_linear_mipmap;
uniform vec3 zenith : source_color;
uniform vec3 horizon : source_color;
uniform vec3 ground : source_color;
uniform float daylight;
uniform float sunset;
uniform float drift;
uniform vec3 solar;

void sky() {
	vec3 d=EYEDIR;
	float h=max(d.y,0.);
	vec3 base=mix(horizon,zenith,pow(h,.47));
	if (d.y<0.) {
		COLOR=mix(horizon,ground,smoothstep(0.,.36,-d.y));
	} else {
		vec2 plane=d.xz/(h+.075);
		vec2 uv=plane*vec2(.085,.124)+vec2(drift,.11);
		vec3 noise=texture(weather,uv).rgb;
		float detail=texture(weather,uv*3.1).r;
		float cover=smoothstep(.525,.77,noise.r*.79+detail*.21)*smoothstep(.01,.17,h);
		float facing=max(dot(solar,d),0.);
		vec3 amber=mix(vec3(1.,.92,.74),vec3(1.,.45,.19),sunset);
		base+=amber*(pow(facing,14.)*.24+pow(facing,360.)*.6+smoothstep(.99977,.99995,facing)*2.)*daylight;
		float stars=texture(weather,plane*.14).g;
		base+=stars*(1.-daylight)*smoothstep(.15,.55,h);
		vec3 cumulus=mix(vec3(.085,.123,.22),vec3(.96,.97,.99),daylight);
		cumulus*=clamp(.84+1.6*(noise.b-noise.r)+.14*detail,.6,1.);
		cumulus=mix(cumulus,amber,sunset*(.28+facing*.4));
		COLOR=mix(base,cumulus,cover*.88);
	}
}
