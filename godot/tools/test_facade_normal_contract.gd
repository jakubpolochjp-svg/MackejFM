extends SceneTree
# Godot 4.7.2 Compatibility sets DO_SIDE_CHECK for cull_disabled and
# flips back-facing normals before running user fragment shader code.
func _init():
	for shader_path in ["res://facade.gdshader","res://blocks.gdshader"]:
		var shader=load(shader_path)
		assert(shader is Shader and shader.code.contains("cull_disabled"))
		for line in shader.code.split("\n"):
			var line_code=line.strip_edges()
			if line_code.begins_with("//"):continue
			assert(not line_code.contains("FRONT_FACING"),shader_path+" extra backface normal reversal")
			assert(not line_code.begins_with("NORMAL=") and not line_code.begins_with("NORMAL ="),shader_path+" overrides Godot normal")
	var facade=load("res://facade.gdshader").code
	assert(facade.contains("pane_seed=UV2.x") and facade.contains("pane_height=UV2.y") and facade.contains("EMISSION = pane"))
	var blocks=load("res://blocks.gdshader").code
	assert(blocks.contains("replacement_slot") and blocks.contains("roof_tiles") and blocks.contains("plaster_grain") and blocks.contains("discard"))
	print("PASS facade and fallback shaders use engine-correct two-sided normals; exact glass, replacement masks and finishes preserved")
	quit()
