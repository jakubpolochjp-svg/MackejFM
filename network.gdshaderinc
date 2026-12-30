uniform vec2 extent = vec2(2048.,2016.);
uniform sampler2D streets : filter_linear, repeat_disable;

// R is the bank mask. G and B store distances from mapped road and path edges.
void surface(in vec2 metres, in vec3 view_dir, in vec3 normal, inout vec3 color, inout float rough){
	vec3 layer=texture(streets,metres/extent).rgb;
	vec2 footprint=fwidth(metres);
	float px=max(footprint.x,footprint.y);
	float blur=clamp(.24*px*float(textureSize(streets,0).x)/extent.x,.012,.27);
	if(layer.r>.5){
		float ripple=sin(dot(metres,vec2(.31,2.1))+TIME*1.3)+sin(dot(metres,vec2(2.4,.75))-TIME*.85);
		float side=pow(1.-clamp(abs(dot(view_dir,normal)),0.,1.),3.);
		color=mix(vec3(.061,.219,.248),vec3(.39,.57,.68),side)*(.91+.085*ripple);
		rough=.18+.035*ripple;
	}else if(max(layer.g,layer.b)>.16){
		float asphalt=smoothstep(.5-blur,.5+blur,layer.g);
		float path=smoothstep(.5-blur,.5+blur,layer.b);
		float close=1.-smoothstep(.035,.22,px);
		vec2 grain=floor(metres*30.);
		float fleck=fract(52.982*fract(dot(grain,vec2(.06711,.00583))));
		vec2 seam=abs(fract(metres*vec2(1.4,1.7))-.5);
		float shade=smoothstep(.445,.5,max(seam.x,seam.y))*close;
		vec3 stone=vec3(.54,.526,.49)*(1.-shade*.20);
		float gutter=1.-smoothstep(.045,.09,abs(layer.g-.55));
		float verge=1.-smoothstep(.04,.087,abs(layer.g-.47));
		vec3 road=vec3(.278,.288,.30)*(.94+.31*(fleck-.5)*close-.19*gutter);
		color=mix(color,stone,path*.91);
		color=mix(color,stone*.87,verge);
		color=mix(color,road,asphalt);
		rough=mix(rough,.81,asphalt);
	}
}
