extends RefCounted
# Small, original procedural effects. No recordings, external assets or music.
const RATE=22050
const SPECS={
	"electric":[1.0,true], "wind":[2.0,true], "engine":[1.0,true], "road":[1.0,true], "rail":[2.0,true],
	"step_soft":[.20,false], "step_hard":[.18,false], "run_soft":[.19,false], "run_hard":[.18,false], "horn":[.42,false],
	"brake":[.36,false], "ui":[.09,false], "pulse":[.19,false], "confirm":[.15,false],
	"bump":[.27,false], "rail_cabin":[2.0,true], "rail_door":[.62,false], "rail_brake":[.85,false],
	"bus_engine":[2.0,true], "bus_door":[.72,false], "bus_brake":[.58,false],
	"crossing_wait":[.07,false], "crossing_walk":[.085,false]
}
static func make(name:String) -> AudioStreamWAV:
	assert(SPECS.has(name))
	var spec=SPECS[name]
	var duration:float=spec[0]
	var looping:bool=spec[1]
	var count=roundi(duration*RATE)
	var rng=RandomNumberGenerator.new()
	rng.seed=177101+name.hash()
	var samples=PackedFloat32Array()
	samples.resize(count)
	var smooth_noise=0.
	var slow_noise=0.
	var sole_noise=0.
	var body_noise=0.
	for i in count:
		var t=float(i)/RATE
		var n=rng.randf_range(-1.,1.)
		smooth_noise=lerpf(smooth_noise,n,.15)
		slow_noise=lerpf(slow_noise,n,.025)
		sole_noise=lerpf(sole_noise,n,.23)
		body_noise=lerpf(body_noise,n,.07)
		var env=minf(1.,t/.009)*pow(maxf(0.,1.-t/duration),1.6) if not looping else 1.
		var sample=0.
		match name:
			"wind":sample=.40*slow_noise+.10*smooth_noise
			"electric":
				sample=.16*sin(TAU*166*t)+.06*sin(TAU*332*t)+.04*sin(TAU*498*t)+.055*smooth_noise
			"engine":
				sample=.23*sin(TAU*48*t)+.11*sin(TAU*96*t)+.07*sin(TAU*144*t)+.045*sin(TAU*240*t)+.10*smooth_noise
				sample+=.055*sin(TAU*72*t)+.04*sin(TAU*192*t)+.027*sin(TAU*384*t)
				sample*=.87+.08*cos(TAU*4*t)+.05*sin(TAU*24*t)
			"bus_engine":
				# Lower, slower engine character for the 12m game bus.
				var pulse=.86+.12*cos(TAU*3.*t)
				sample=pulse*(.24*sin(TAU*32*t)+.14*sin(TAU*64*t)+.065*sin(TAU*96*t)+.045*sin(TAU*160*t))+.13*slow_noise+.055*smooth_noise
			"bus_door":
				var hiss=smoothstep(.018,.075,t)*(1.-smoothstep(.46,.61,t))
				var latch=exp(-pow((t-.615)/.03,2.))
				sample=hiss*(.23*n+.18*smooth_noise)+.13*latch*sin(TAU*142*t)
			"bus_brake":
				var release=smoothstep(.012,.065,t)*(1.-smoothstep(.27,.58,t))
				sample=release*(.25*n+.28*smooth_noise+.04*sin(TAU*(390*t-150*t*t)))
			"road":sample=.33*smooth_noise+.10*n+.08*sin(TAU*83*t)
			"rail":
				var clack=exp(-fposmod(t,.25)*32.)
				sample=.12*sin(TAU*42*t)+.18*slow_noise+.16*clack*smooth_noise+.09*clack*sin(TAU*155*t)
			"rail_cabin":
				var bump=exp(-fposmod(t,.5)*14.)
				sample=.16*sin(TAU*38*t)+.06*sin(TAU*76*t)+.23*slow_noise+.10*bump*smooth_noise
			"rail_door":
				var slide=smoothstep(.02,.07,t)*(1.-smoothstep(.42,.52,t))
				var latch=exp(-pow((t-.52)/.035,2.))
				sample=.23*slide*smooth_noise+.10*slide*n+.24*latch*sin(TAU*112*t)
			"rail_brake":
				var release=smoothstep(.015,.05,t)*(1.-smoothstep(.48,.85,t))
				sample=release*(.28*smooth_noise+.12*n+.085*sin(TAU*(780*t-180*t*t)))
			"step_soft","step_hard","run_soft","run_hard":
				# Rounded heel + toe contact; filtered sole scuff, no white-noise
				# slap or sustained bright resonant ringing. Temporary original SFX.
				var hard=name.ends_with("hard");var running=name.begins_with("run")
				var heel=(1.-exp(-t*210.))*exp(-t*(28. if running else 23.))
				var toe_t=maxf(0.,t-(.047 if running else .064))
				var toe=(1.-exp(-toe_t*130.))*exp(-toe_t*37.)
				var scuff=smoothstep(.018,.04,t)*(1.-smoothstep(.09,.17,t))
				var thud=sin(TAU*(60.*t+110.*t*t))*exp(-t*47.)*(1.-exp(-t*180.))
				sample=(.66*body_noise*heel+.30*sole_noise*toe+.08*thud+(.10 if hard else .18)*scuff*sole_noise)*(1.12 if running else .82)
			"horn":
				# Two gently saturated diaphragm tones with soft onset/release.
				var horn_env=smoothstep(0.,.025,t)*(1.-smoothstep(.31,.42,t))
				var f1=405.;var f2=492.
				var tone=.23*sin(TAU*f1*t)+.20*sin(TAU*f2*t)+.075*sin(TAU*f1*2.*t)+.055*sin(TAU*f2*2.*t)+.035*sin(TAU*f1*3.*t)
				sample=horn_env*tanh(tone*1.25)*(.96+.04*sin(TAU*8.*t))
			"brake":sample=env*(.24*n+.22*smooth_noise+.12*sin(TAU*(620*t-180*t*t)))
			"ui":sample=env*(.29*sin(TAU*640*t)+.08*smooth_noise)
			"pulse":sample=env*(.34*sin(TAU*(185*t+1900*t*t))+.13*smooth_noise)
			"confirm":sample=env*(.25*sin(TAU*(330*t+950*t*t))+.06*sin(TAU*660*t))
			"crossing_wait","crossing_walk":
				# Original short nonmusical mechanical signal ticks; game feedback
				# only, not a reconstruction of actual accessible-signal cadence.
				var f=710. if name=="crossing_wait" else 980.
				var edge=smoothstep(0.,.004,t)*(1.-smoothstep(.030,duration,t))
				sample=edge*(.22*sin(TAU*f*t)+.06*sin(TAU*f*1.83*t)+.035*smooth_noise)
			"bump":sample=env*(.34*smooth_noise+.20*sin(TAU*52*t)*exp(-t*13.))
		samples[i]=clampf(sample,-.85,.85)
	if looping:
		# Bridge the wrap discontinuity without a click. Crossfade a short
		# tail toward the opening sample; both endpoints have equal value.
		var fade=mini(512,count/4)
		for j in fade:
			var u=float(j+1)/fade
			var k=count-fade+j
			samples[k]=lerpf(samples[k],samples[0],u*u)
	var pcm=PackedByteArray()
	pcm.resize(count*2)
	for i in count:pcm.encode_s16(i*2,roundi(samples[i]*32767.))
	var wav=AudioStreamWAV.new()
	wav.format=AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate=RATE
	wav.stereo=false
	wav.data=pcm
	if looping:
		wav.loop_mode=AudioStreamWAV.LOOP_FORWARD
		wav.loop_begin=0
		wav.loop_end=count
	return wav
