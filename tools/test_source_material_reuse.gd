extends SceneTree
func _init():call_deferred("run")
func run():
	var lib=preload("res://assets.gd").new()
	var retained=[];var ids={};var original_ids={};var count=0;var original_us=0;var shared_us=0
	var archive=JSON.parse_string(FileAccess.get_file_as_string("res://world/zamecke_archived_texture_pbr.fm")).models
	var original_count=0;var original_variants={};var archive_count=0;var exact_variants={}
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
			var key=str(base.get_instance_id())+"|"+JSON.stringify(p[3], "", true,true)+"|"+str(p[4].roughness)+"|"+str(p[4].metallic)
			if exact_variants.has(key):assert(exact_variants[key]==shared.get_instance_id())
			else:exact_variants[key]=shared.get_instance_id()
			if archive.has(id):archive_count+=1
			else:
				original_count+=1
				original_variants[shared.get_instance_id()]=true
	assert(original_count==145 and original_variants.size()==3 and archive_count==61)
	assert(count==206 and original_ids.size()==206 and ids.size()==exact_variants.size())
	assert(lib.variant_creates==ids.size() and lib.variant_hits==count-ids.size())
	print("PASS source PBR surfaces ",count," exact material properties; unique specialized resources ",original_ids.size()," -> ",ids.size(),"; isolated CPU us ",original_us," -> ",shared_us," (not FPS)")
	quit()
