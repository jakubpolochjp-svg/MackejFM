#include "res://street_detail.gdshaderinc"
uniform vec2 extent = vec2(2048.,2016.);
uniform sampler2D streets : filter_linear, repeat_disable;

// R is the bank mask. G and B store distances from mapped road and path edges.
void surface(in vec2 metres, in vec3 detail, in vec2 world_pos, in vec3 view_dir, in vec3 normal, inout vec3 color, inout float rough){
	vec4 fields=texture(streets,metres/extent);
	vec3 layer=fields.rgb;
	float stripe_distance=(fields.a*255.-120.)/82.;
	float stripe_px=fwidth(stripe_distance);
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
		vec2 slab=world_pos*vec2(1.4,1.7);
		slab.x+=.5*mod(floor(slab.y),2.);
		vec2 seam=abs(fract(slab)-.5);
		float shade=smoothstep(.479-min(.15,px),.5,max(seam.x,seam.y))*close;
		vec3 stone=vec3(.47,.456,.416)*(1.-shade*.29+.49*detail.r+.29*detail.b);
		float gutter=1.-smoothstep(.045,.09,abs(layer.g-.55));
		float verge=1.-smoothstep(.04,.087,abs(layer.g-.47));
		vec3 road=vec3(.237,.246,.258)*(.96+.60*detail.r+.28*detail.b-.22*gutter);
		// Urban RGBA fields carry signed lane distance in A and the dash
		// pattern in the opaque road interior. RGB maps sample A=1.
		if(fields.a<.998 && layer.g>.61){
			float fade=1.-smoothstep(.19,.62,px);
			float edge_line=1.-smoothstep(.025,.062+.19*px,abs(layer.g-.79));
			float center=1.-smoothstep(.038,.085+.35*px,abs(stripe_distance));
			center*=smoothstep(.92,.995,layer.g)*smoothstep(.33,.66,layer.b);
			center*=1.-smoothstep(1.7*px+.035,2.4*px+.075,stripe_px);
			float paint=max(edge_line,center)*fade*(1.-smoothstep(.90,1.,fields.a));
			road=mix(road,vec3(.85,.842,.785)*(1.+detail.r*.26),paint);
		}
		color=mix(color,stone,path*.91);
		color=mix(color,stone*.87,verge);
		color=mix(color,road,asphalt);
		rough=mix(rough,.81+.13*detail.r+.09*detail.b,asphalt);
	}
}
