extends SceneTree
func _init():call_deferred("run")
func run():
	var c=preload("res://screenshot_capture.gd").new();assert(not c.available())
	var img=Image.create_empty(8,6,false,Image.FORMAT_RGBA8);img.fill(Color("79f2e7"))
	var base=c.make_base(int(Time.get_unix_time_from_system()),Time.get_ticks_usec())
	assert(c.save_image(img,base,{"gameBuild":"fixture"}))
	var out=Image.new();assert(out.load(base+".png")==OK and out.get_size()==Vector2i(8,6))
	assert(out.get_pixel(0,0).is_equal_approx(Color("79f2e7")))
	var meta=JSON.parse_string(FileAccess.get_file_as_string(base+".json"));assert(meta.gameBuild=="fixture" and meta.viewportPixels==[8.,6.])
	assert(not c.save_image(img,base,{}) and not c.save_image(img,"user://outside",{}))
	for ext in [".png",".json"]:DirAccess.remove_absolute(ProjectSettings.globalize_path(base+ext))
	print("PASS screenshot file/metadata fixture; no rendered headless image and no overwrite")
	quit()
