extends RefCounted

# Match the shared topology in tools/trees.py. Keep all existing shading
# and vertex data. Only the distant index buffer changes.
static func reduced_indices()->PackedInt32Array:
	var out:=PackedInt32Array()
	var base:=0
	for segment in 31:
		# Three trunk sections and two twigs per lateral crown.
		var sides=[0,2,4,6] if segment<3 else [0,2,5]
		for i in sides.size():
			var a=base+2*sides[i]
			var b=base+2*sides[(i+1)%sides.size()]
			out.append_array(PackedInt32Array([a,b,a+1,a+1,b,b+1]))
		base+=14
		if segment>=4 and segment%2==0:
			crown(out,base)
			base+=54
	crown(out,base)
	return out

static func crown(out:PackedInt32Array,base:int):
	# Retain a lower and upper ring near the poles to avoid pointed crowns.
	var ring=[0,1,3,4,6,7]
	for i in ring.size():
		var a=base+9+ring[i]
		var b=base+9+ring[(i+1)%ring.size()]
		out.append_array(PackedInt32Array([base,a,b]))
		for step in [9,18]:
			out.append_array(PackedInt32Array([a,a+step,b+step,b+step,b,a]))
			a+=step
			b+=step
		out.append_array(PackedInt32Array([a,base+45,b]))

static func create(loader)->ArrayMesh:
	var parts=loader.decode("tree")
	var arrays=parts[0][0]
	if FileAccess.get_sha256("res://world/tree.fm")=="3cf0f1c583c62331f3aed4b2368ec7be67772401feba6b64b99c404730c1df80" and arrays[Mesh.ARRAY_VERTEX].size()==1244 and arrays[Mesh.ARRAY_INDEX].size()==5352:
		parts[0][1][.22]=reduced_indices()
	return loader.upload(parts)
