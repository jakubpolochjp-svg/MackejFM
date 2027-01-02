extends RefCounted

# Main thread only. Keep complete detached buildings, including their wall
# occluders and collision shapes. Never park bodies in the live physics space.
const MAX_COUNT=48
const MAX_COST=48*1024*1024
var entries={}
var cost=0
var hits=0

func remember(id,body,focus):
	var mesh=body.get_child(0).mesh
	var weight=4096
	var textures={}
	for i in mesh.get_surface_count():
		# Estimate vertex and index buffers, CPU copies and collision BVH.
		weight+=mesh.surface_get_array_len(i)*80+mesh.surface_get_array_index_len(i)*48
		var mat=mesh.surface_get_material(i)
		if mat is StandardMaterial3D and mat.albedo_texture:
			var tex=mat.albedo_texture
			if not textures.has(tex):
				weight+=tex.get_width()*tex.get_height()*6
				textures[tex]=true
	if weight>MAX_COST/3:
		body.queue_free()
		return
	body.get_parent().remove_child(body)
	entries[id]=[body,weight]
	cost+=weight
	while cost>MAX_COST or entries.size()>MAX_COUNT:
		# Retain the nearest facades, especially those about to return.
		var farthest=id
		var distance=-1.
		for key in entries:
			var p=entries[key][0].position
			var d=Vector3(p.x,0,p.z).distance_squared_to(focus)
			if d>distance:
				distance=d
				farthest=key
		pop(farthest).free()

func pop(id):
	var entry=entries[id]
	entries.erase(id)
	cost-=entry[1]
	return entry[0]

func take(id):
	if not entries.has(id):return null
	hits+=1
	return pop(id)

func clear():
	for entry in entries.values():entry[0].free()
	entries.clear()
	cost=0
