extends RefCounted

# Persistent site meshes replace only the original proxy vertices.
# All original physics bodies remain available on both sides of the street.
const SLOT=1800
const RANGES={
	"block_12_16":[0,SLOT,78,0],
	"block_16_18":[199,SLOT,242,0],
	"block_16_19":[0,SLOT,127,0],
	"block_16_20":[0,SLOT],
	"suburb_23_20":[43,535,100,SLOT,192,0,361,SLOT,425,0,447,0]
}
var windows=preload("res://landmark_windows.gd").new()
var strip:MeshInstance3D
var led=StandardMaterial3D.new()
var clock=0.
func install(g):
	for key in RANGES:
		if key=="suburb_23_20":
			assert(PackedInt32Array(g.assets.owners[key])==PackedInt32Array([43,535,100,0,192,0,361,0,425,0,447,0]))
		else:assert(not g.assets.owners.has(key))
		g.assets.owners[key]=RANGES[key]
	g.replacement_mask.set_pixel(SLOT,0,Color.WHITE)
	g.mask_dirty=true
	g.flush_mask()
	strip=g.display_mesh("site_polarka_led",g,Vector3.ZERO)
	strip.visibility_range_end=350.
	strip.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	led.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	led.cull_mode=BaseMaterial3D.CULL_DISABLED
	led.emission_enabled=true
	strip.material_override=led
	tick(0.,g.cycle.night)
func tick(dt,night):
	strip.visible=night>.05
	if not strip.visible:return
	clock=fmod(clock+dt,120.)
	var tint=Color.from_hsv(fmod(.115+clock/40.,1.),.66,1.)
	var pulse=.84+.1*sin(clock*1.1)+.06*sin(clock*2.6)
	led.albedo_color=tint*night*pulse
	led.emission=tint
	led.emission_energy_multiplier=night*pulse*.72
