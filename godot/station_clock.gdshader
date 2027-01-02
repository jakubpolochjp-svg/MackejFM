shader_type spatial;
render_mode unshaded, cull_disabled;
uniform float hour = 12.;
uniform float night = 0.;

float hand(vec2 pos,float phase,float reach,float width,float aa){
	vec2 axis=vec2(sin(phase),cos(phase));
	float t=clamp(dot(axis,pos),-.105,reach);
	return 1.-smoothstep(width-aa,width+aa,length(pos-axis*t));
}
void fragment(){
	vec2 p=(UV-.5)*vec2(2.,-2.);
	float r=length(p);
	float aa=max(.002,fwidth(r));
	if(r>1.)discard;
	vec3 ink=vec3(.014,.023,.027);
	vec3 face=mix(vec3(.91,.91,.84),vec3(.98,.86,.61),night);
	float phase=atan(p.x,p.y+.00001)/TAU;
	float tick=abs(fract(phase*12.+.5)-.5);
	float marks=(1.-smoothstep(.043-aa,.043+aa,tick))*smoothstep(.65-aa,.65+aa,r);
	float minute=hand(p,hour*TAU,.68,.025,aa);
	float short_hand=hand(p,hour*TAU/12.,.46,.045,aa);
	vec3 color=mix(face,ink,max(marks,max(minute,short_hand)));
	color=mix(color,vec3(.78,.08,.04),1.-smoothstep(.045,.065,r));
	ALBEDO=mix(color,ink,smoothstep(.84-aa,.84+aa,r));
}
