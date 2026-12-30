extends SceneTree
func _init():call_deferred("run")
func run():
	var lib=preload("res://assets.gd").new()
	var retained=[];var ids={};var original_ids={};var count=0;var original_us=0;var shared_us=0
	for id in lib.surface_pbr:
		var parts=lib.decode(id)
		for p in parts:
			if p[4].is_empty():continue
			var base=lib.upload_material(p[2])
			var start=Time.get_ticks_usec()
			var old=lib.apply_pbr(lib.apply_alpha(base,p[3]),p[4])
			original_us+=Time.get_ticks_usec()-start
			start=Time.get_ticks_usec()
			var shared=lib.material_variant(base,p[3],p[4])
			shared_us+=Time.get_ticks_usec()-start
			assert(old.albedo_color==shared.albedo_color and old.transparency==shared.transparency and old.alpha_scissor_threshold==shared.alpha_scissor_threshold and old.albedo_texture==shared.albedo_texture and old.roughness==shared.roughness and old.metallic==shared.metallic and old.vertex_color_use_as_albedo==shared.vertex_color_use_as_albedo)
			retained.append(old);retained.append(shared)
			original_ids[old.get_instance_id()]=true;ids[shared.get_instance_id()]=true;count+=1
	assert(count==145 and original_ids.size()==145 and ids.size()==3)
	assert(lib.variant_creates==3 and lib.variant_hits==142)
	print("PASS source PBR surfaces ",count," exact material properties; unique specialized resources ",original_ids.size()," -> ",ids.size(),"; isolated CPU us ",original_us," -> ",shared_us," (not FPS)")
	quit()
