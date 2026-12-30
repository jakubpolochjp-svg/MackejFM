extends SceneTree
# General patch loader, actual isolated West terrain collision, old east
# neighbour and surface pixel QA. Not yet live city integration.
func _init():call_deferred("run")
func runs(values:PackedByteArray):
	var n=0
	var last=false
	for value in values:
		var b=value!=0
		if b and not last:n+=1
		last=b
	return n
func ray(p:Vector2,h:float):
	var q=PhysicsRayQueryParameters3D.create(Vector3(p.x,h+8.,p.y),Vector3(p.x,h-8.,p.y),1)
	var hit=root.world_3d.direct_space_state.intersect_ray(q)
	assert(not hit.is_empty(),"no collision "+str(p))
	assert(absf(hit.position.y-h)<.025,"height mismatch "+str(p))
	return absf(hit.position.y-h)
func run():
	var base="res://world/patches/west14"
	var patch=preload("res://height_patch.gd").new()
	root.add_child(patch)
	assert(patch.initialize(base+"/height") and patch.attach_surface(base+"/surface") and patch.build_distant())
	assert(patch.rect==Rect2(-984,2334,1024,768) and patch.distant.size()==64)
	var old=preload("res://ground_tiles.gd").new()
	root.add_child(old)
	old.outer=FileAccess.get_file_as_bytes("res://world/outer.fm").decompress(3201*1921*4,FileAccess.COMPRESSION_DEFLATE).to_float32_array()
	old.core=FileAccess.get_file_as_bytes("res://world/region.fm").decompress(2049*2017*4,FileAccess.COMPRESSION_DEFLATE).to_float32_array()
	for j in 385:
		var z=2334+2*j
		var p=Vector2(-1070,z-1070)
		var expect=old.outer[((z+738)/2)*3201]
		assert(patch.sample_height(p)==expect,"old seam "+str(j))
	var far_tris=0
	for m in patch.distant.values():far_tris+=m.mesh.surface_get_arrays(0)[Mesh.ARRAY_INDEX].size()/3
	assert(far_tris==41984)
	var count=0
	var max_err=0.
	var max_resident=0
	for z in 8:
		for col in 8:
			var x=col if z%2==0 else 7-col
			var key=Vector2i(x,z)
			var p=patch.rect.position+Vector2(key)*patch.SIZE+patch.SIZE*.5-patch.SOURCE_ORIGIN
			assert(patch.follow(p))
			await physics_frame
			max_resident=maxi(max_resident,patch.resident.size())
			max_err=maxf(max_err,ray(p,patch.sample_height(p)))
			count+=1
	for z in 8:
		var p=Vector2(-1070,2334+z*96+48-1070)
		assert(patch.follow(p-Vector2(2,0)))
		old.follow(Vector3(p.x+2,0,p.y))
		await physics_frame
		var idx=int((p.y+1070+738)/2)*3201
		max_err=maxf(max_err,ray(p-Vector2(2,0),patch.sample_height(p-Vector2(2,0))))
		max_err=maxf(max_err,ray(p,old.outer[idx]))
		max_err=maxf(max_err,ray(p+Vector2(2,0),old.outer[idx+1]))
		count+=3
	assert(max_resident<=9 and count==88)
	var old_roads=Image.new()
	var old_fields=Image.new()
	assert(old_roads.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/roads.fm"))==OK)
	assert(old_fields.load_jpg_from_buffer(FileAccess.get_file_as_bytes("res://world/fields.fm"))==OK)
	var fields=Image.new()
	assert(fields.load_png_from_buffer(FileAccess.get_file_as_bytes(base+"/surface/fields.png"))==OK)
	var road=PackedByteArray();var walk=PackedByteArray();var water=PackedByteArray()
	for z in 768:
		var a=old_roads.get_pixel(0,2334+738+z)
		var b=patch.road_image.get_pixel(1023,z)
		road.append(int(a.g8>=128 and b.g8>=128))
		walk.append(int(a.b8>=128 and b.b8>=128))
		water.append(int(a.r8>=230 and b.r8>=230))
	assert(runs(road)==14 and runs(walk)==8 and runs(water)==0)
	var max_color=0
	for z in 384:
		var a=old_fields.get_pixel(0,(2334+738)/2+z)
		var b=fields.get_pixel(511,z)
		max_color=maxi(max_color,maxi(absi(a.r8-b.r8),maxi(absi(a.g8-b.g8),absi(a.b8-b.b8))))
	assert(max_color<=3)
	assert(patch.follow(Vector2(9000,9000)) and patch.resident.is_empty())
	print("PASS west patch 385 exact base seam heights, ",count," collision rays max error ",max_err,"m, peak resident ",max_resident,"; 14 road/8 path seam pairs, colour delta ",max_color)
	quit()
