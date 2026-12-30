extends RefCounted
# User-initiated capture of the game viewport only. No desktop capture,
# no uploads, no automatic screenshots or synthetic headless images.
var pending=false
var last_path=""
func available()->bool:return DisplayServer.get_name()!="headless"
func make_base(unix:int,ticks:int)->String:return "user://fm-screenshots/fm-%d-%d"%[unix,ticks]
func save_image(image:Image,base:String,meta:Dictionary)->bool:
	if image==null or image.is_empty() or not base.begins_with("user://fm-screenshots/") or base.get_file().contains("..") or base.get_base_dir()!="user://fm-screenshots":return false
	var folder=ProjectSettings.globalize_path(base.get_base_dir())
	if DirAccess.make_dir_recursive_absolute(folder)!=OK and not DirAccess.dir_exists_absolute(folder):return false
	var png=base+".png"
	# A capture must never overwrite a prior screenshot.
	if FileAccess.file_exists(png) or FileAccess.file_exists(base+".json"):return false
	if image.save_png(png)!=OK:return false
	last_path=png
	var f=FileAccess.open(base+".json",FileAccess.WRITE)
	if f!=null:
		var details=meta.duplicate();details["viewportPixels"]=[image.get_width(),image.get_height()]
		f.store_string(JSON.stringify(details,"\t"));f.close()
	return true
