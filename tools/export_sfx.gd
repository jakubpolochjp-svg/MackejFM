extends SceneTree
# Export actual procedural banks for independent listening/QA.
func _init():
	var destination=""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--output="):destination=arg.get_slice("=",1)
	if destination.is_empty():
		push_error("Missing --output path")
		quit(2)
		return
	var synth=preload("res://sound_synth.gd")
	for name in synth.SPECS:
		var wav=synth.make(name)
		var status=wav.save_to_wav(destination+"/"+name+".wav")
		if status!=OK:
			push_error("Audio write failed: "+name)
			quit(1)
			return
	print("Exported original PCM clips ",synth.SPECS.size())
	quit()
