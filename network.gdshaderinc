uniform vec2 extent = vec2(2048.,2016.);
uniform sampler2D streets : filter_nearest, repeat_disable;

// R8 cartographic mask: paths 90, road 165, water 255.
void surface(in vec2 metres, in vec3 view_dir, in vec3 normal, inout vec3 color, inout float rough){
	float id=texture(streets,metres/extent).r;
	if(id>.9){
		float ripple=sin(dot(metres,vec2(.31,2.1))+TIME*1.3)+sin(dot(metres,vec2(2.4,.75))-TIME*.85);
		float side=pow(1.-clamp(abs(dot(view_dir,normal)),0.,1.),3.);
		color=mix(vec3(.061,.219,.248),vec3(.39,.57,.68),side)*(.91+.085*ripple);
		rough=.18+.035*ripple;
	}else if(id>.51){
		vec2 grain=floor(metres*30.);
		float fleck=fract(52.982*fract(dot(grain,vec2(.06711,.00583))));
		float near_factor=1.-smoothstep(.2,1.2,length(fwidth(metres)));
		color=vec3(.278,.288,.30)*(.94+.31*(fleck-.5)*near_factor);
		rough=.8;
	}else if(id>.26){
		vec2 seam=abs(fract(metres*vec2(1.4,1.7))-.5);
		float shade=smoothstep(.452,.5,max(seam.x,seam.y))*(1.-smoothstep(.03,.16,length(fwidth(metres))));
		color=mix(color,vec3(.54,.526,.49),.78)*(1.-shade*.20);
	}
}
