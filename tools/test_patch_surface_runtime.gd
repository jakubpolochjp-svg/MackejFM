extends SceneTree
# Test actual imported RGB images, byte-level classifications and old seam.
# This is not a displayed viewport.
func _init():call_deferred("run")
func runs(values:PackedByteArray):
	var n=0
	var last=false
	for value in values:
		var b=value!=0
		if b and not last:n+=1
		last=b
	return n
func run():
	var dir=""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--surface-dir="):dir=arg.get_slice("=",1)
	if dir.is_empty():
		push_error("Missing surface-dir")
		quit(2)
		return
	var manifest=JSON.parse_string(FileAccess.get_file_as_string(dir+"/manifest.json"))
	var roads=Image.new()
	var fields=Image.new()
	var legacy_r=Image.new()
	var legacy_f=Image.new()
	assert(roads.load(dir+"/roads.png")==OK)
	assert(fields.load(dir+"/fields.png")==OK)
	assert(legacy_r.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/roads.fm"))==OK)
	assert(legacy_f.load_jpg_from_buffer(FileAccess.get_file_as_bytes("res://world/fields.fm"))==OK)
	assert(roads.get_size()==Vector2i(1024,768) and fields.get_size()==Vector2i(512,384))
	var texture=ImageTexture.create_from_image(roads)
	assert(texture.get_width()==1024 and texture.get_height()==768)
	var road_count=0
	var walk_count=0
	var water_count=0
	for z in roads.get_height():
		for x in roads.get_width():
			var p=roads.get_pixel(x,z)
			if p.g8>=128:road_count+=1
			if p.b8>=128:walk_count+=1
			if p.r8>=230:water_count+=1
	assert(road_count==int(manifest.roadPixels))
	assert(walk_count==int(manifest.walkPixels))
	assert(water_count==int(manifest.waterPixels))
	var b=PackedByteArray()
	var a=PackedByteArray()
	var wb=PackedByteArray()
	var wa=PackedByteArray()
	var paired=PackedByteArray()
	var water_paired=PackedByteArray()
	for x in 1024:
		var old=legacy_r.get_pixel(5120+x,3839)
		var fresh=roads.get_pixel(x,0)
		b.append(int(old.g8>=128));a.append(int(fresh.g8>=128))
		wb.append(int(old.r8>=230));wa.append(int(fresh.r8>=230))
		paired.append(b[-1]*a[-1]);water_paired.append(wb[-1]*wa[-1])
	assert(runs(b)==int(manifest.roadNorthSegmentsOld) and runs(a)==int(manifest.roadNorthSegmentsNew))
	assert(runs(paired)==int(manifest.roadNorthSegmentsPaired) and runs(water_paired)==int(manifest.waterNorthSegmentsPaired))
	var max_color=0
	for x in 512:
		var old=legacy_f.get_pixel(2560+x,1919)
		var fresh=fields.get_pixel(x,0)
		max_color=maxi(max_color,maxi(absi(old.r8-fresh.r8),maxi(absi(old.g8-fresh.g8),absi(old.b8-fresh.b8))))
	assert(max_color<=3,"JPEG decoder seam variation")
	print("PASS patch surface textures ",roads.get_size()," ",fields.get_size()," road pixels ",road_count," walk ",walk_count," water ",water_count," road/water seam ",runs(paired),"/",runs(water_paired)," colour delta ",max_color)
	quit()
