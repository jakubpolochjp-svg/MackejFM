extends SceneTree
func _init():call_deferred("run")
func run():
	var lib=preload("res://assets.gd").new()
	var opaque={"mode":"OPAQUE","opacity":1.,"textured":false}
	var translucent={"mode":"BLEND","opacity":.55,"textured":false}
	var pbr={"roughness":.32,"metallic":0.}
	var first=lib.material_variant(lib.solid,opaque,pbr)
	var second=lib.material_variant(lib.solid,opaque,pbr)
	assert(first==second and lib.variant_creates==1 and lib.variant_hits==1)
	var glass=lib.material_variant(lib.solid,translucent,pbr)
	assert(glass!=first and glass.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and absf(glass.albedo_color.a-.55)<.001)
	assert(first.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED and absf(first.roughness-.32)<.001 and first.albedo_color.a==1.)
	assert(absf(lib.solid.roughness-.84)<.001 and lib.solid.albedo_color.a==1.)
	assert(lib.material_variant(lib.solid,{}, {})==lib.solid)
	var different=lib.material_variant(lib.solid,opaque,{"roughness":.23,"metallic":0.})
	assert(different!=first and absf(different.roughness-.23)<.001)
	var other:StandardMaterial3D=lib.solid.duplicate();other.albedo_color=Color.RED
	var variant=lib.material_variant(other,opaque,pbr);assert(variant!=first and variant.albedo_color.r==1. and variant.albedo_color.g==0.)
	# Check weak lifetimes, not retained rendering resources.
	var weak=weakref(glass);glass=null;assert(weak.get_ref()==null)
	var restored=lib.material_variant(lib.solid,translucent,pbr);assert(absf(restored.albedo_color.a-.55)<.001)
	print("PASS material variant identity, isolated alpha/PBR, no base mutation, weak cache lifetime; created ",lib.variant_creates," hits ",lib.variant_hits)
	quit()
