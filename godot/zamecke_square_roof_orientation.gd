extends RefCounted
# Exact verified high, single-sheet exterior roof surfaces on fourteen existing
# original square models. Only exact source downward normals and clockwise
# index order corrected, preserving all position/UV/color/material/physics.
# Vertex and triangle gates are pinned to source file hashes and exact listed
# triangle runs, avoiding runtime-dependent floating-point threshold effects.
static var REGISTRY:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://world/zamecke_roof_orientation.fm"))
static func oriented(id:String,parts:Array)->Array:
	if not REGISTRY.has(id):return parts
	var row=REGISTRY[id];var part:int=int(row.part);var limit=float(row.get("minAbsNormalY",.8))
	assert(FileAccess.get_sha256("res://world/"+id+".fm")==row.sha,id)
	var out=parts.duplicate(false);var entry=out[part].duplicate(false);var arrays=entry[0].duplicate(false)
	var p:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX];var src_n:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
	var n=src_n.duplicate();var src_i:PackedInt32Array=arrays[Mesh.ARRAY_INDEX];var ix=src_i.duplicate()
	assert(p.size()==int(row.vertices) and ix.size()==int(row.triangles)*3,id)
	var count=0;var changed={};var selected={}
	for r in row.runs:
		for t in range(int(r[0]),int(r[0])+int(r[1])):
			assert(not selected.has(t),id);selected[t]=true
			var k=t*3;var a=ix[k];var b=ix[k+1];var c=ix[k+2]
			assert(src_n[a].y<-limit and src_n[b].y<-limit and src_n[c].y<-limit and minf(p[a].y,minf(p[b].y,p[c].y))>7.,id)
			ix[k+1]=c;ix[k+2]=b;count+=1
			for i in [a,b,c]:changed[i]=true
	assert(count==int(row.flip) and changed.size()==int(row.normalVertices),id)
	for k in range(0,ix.size(),3):
		if not selected.has(int(k/3)):
			for j in 3:assert(not changed.has(ix[k+j]),id)
	for j in changed:n[j]=-n[j]
	var lod=entry[1].duplicate(false)
	for key in lod:
		var old:PackedInt32Array=lod[key];var new=old.duplicate()
		for k in range(0,new.size(),3):
			var a=new[k];var b=new[k+1];var c=new[k+2]
			var ct=int(changed.has(a))+int(changed.has(b))+int(changed.has(c))
			assert(ct==0 or ct==3,id)
			if ct==3:new[k+1]=c;new[k+2]=b
		lod[key]=new
	arrays[Mesh.ARRAY_NORMAL]=n;arrays[Mesh.ARRAY_INDEX]=ix;entry[0]=arrays;entry[1]=lod;out[part]=entry
	return out
