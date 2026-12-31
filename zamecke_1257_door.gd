extends RefCounted
# Exact-source visual completion of the second, previously black doorway of
# 1257. The public 2024-06-10 photograph confirms the same two recessed
# brown wooden doors. Reuse only the original adjacent door leaf/frame,
# not any surrounding wall or furniture. The original black face and its
# collision stay untouched. No public reference photo or private interior.
const SOURCE_SHA="33e4e694fec9544376afc98b975842394a65c5fa5ea30ec25447c10634ea0e59"
const TAG_SHA="d9f496a01b1c47f787a07618d5a168821844155916e09d8adeff33bcb5a0fbf0"
const RUNS=[[1874,2],[1886,2],[1898,2],[1910,2],[1922,6],[2420,144],[2812,2],[2824,12]]
# Existing left jamb -> existing center jamb, plus 15 mm into the existing
# exterior recess, avoiding coincident surfaces with the original black leaf.
const SHIFT=Vector3(-2.191356,0.,-.35584345)
static func create(source:Array,material:Material)->MeshInstance3D:
	assert(FileAccess.get_sha256("res://world/BU.29274919.fm")==SOURCE_SHA)
	assert(FileAccess.get_sha256("res://world/legacy_facade_BU.29274919.fm")==TAG_SHA)
	var p:PackedVector3Array=source[Mesh.ARRAY_VERTEX]
	var n:PackedVector3Array=source[Mesh.ARRAY_NORMAL]
	var c:PackedColorArray=source[Mesh.ARRAY_COLOR]
	var uv:PackedVector2Array=source[Mesh.ARRAY_TEX_UV]
	var uv2:PackedVector2Array=source[Mesh.ARRAY_TEX_UV2]
	var indices:PackedInt32Array=source[Mesh.ARRAY_INDEX]
	assert(p.size()==14093 and indices.size()==9306*3 and uv2.size()==p.size())
	var vp=PackedVector3Array();var vn=PackedVector3Array()
	var vc=PackedColorArray();var vu=PackedVector2Array();var vg=PackedVector2Array()
	var vi=PackedInt32Array();var remap={}
	for r in RUNS:
		for k in range(r[0]*3,(r[0]+r[1])*3):
			var old=indices[k]
			if not remap.has(old):
				remap[old]=vp.size()
				vp.append(p[old]+SHIFT);vn.append(n[old]);vc.append(c[old])
				if not uv.is_empty():vu.append(uv[old])
				vg.append(uv2[old])
			vi.append(remap[old])
	assert(vp.size()==308 and vi.size()==172*3)
	var arr=[];arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX]=vp;arr[Mesh.ARRAY_NORMAL]=vn;arr[Mesh.ARRAY_COLOR]=vc
	arr[Mesh.ARRAY_TEX_UV]=vu;arr[Mesh.ARRAY_TEX_UV2]=vg;arr[Mesh.ARRAY_INDEX]=vi
	var mesh=ArrayMesh.new();mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
	mesh.surface_set_material(0,material)
	var out=MeshInstance3D.new();out.name="Documented1257CenterDoor";out.mesh=mesh
	out.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return out

# Restrict the color cleanup to exact audited, non-shared coplanar plaster
# vertices: no windows, grooves, trim, tile roof, adjacent owner or source
# tags. The representative color is the original facade median, not a
# sampled pixel from a photograph or a global recoloring rule.
const PLASTER_RUNS=[[3786,9],[3969,1],[3971,11],[3983,1],[4101,1],[4103,8],[4162,1],[4164,9],[4435,13],[4449,1],[4534,15],[4725,14],[4944,19],[4990,2],[4993,17],[5166,1],[5168,14],[5396,4],[5401,1],[5404,1],[5412,1],[5415,1],[5417,1],[5420,1],[5428,1],[5431,3],[5702,1],[5704,13],[5771,1],[5773,11],[5789,10],[5906,1],[5908,11],[6260,14],[6639,1],[6641,11],[6943,1],[6945,9],[7211,12],[7378,8],[7453,1],[7571,13],[7738,12],[7948,13],[7981,13],[8422,1],[8424,11],[8543,15],[8788,14],[8838,12],[8852,1],[8860,1],[8863,1],[8865,1],[8868,1],[8876,1],[8879,1],[8881,2],[8886,1],[8888,25],[9206,1],[9208,17],[9345,1],[9347,15],[9368,15],[9408,1],[9410,16],[9600,1],[9602,15],[9789,1],[9791,17],[9871,1],[9873,13],[9939,1],[9941,15],[10152,2],[10155,1],[10157,2],[10161,2],[10165,1],[10167,1],[10169,10],[10192,1],[10195,1],[10220,1],[10222,15],[10244,1],[10246,10],[10322,1],[10324,11],[10385,9],[10425,1],[10427,12],[10711,1],[10713,17],[10733,1],[10735,17],[10888,5],[10894,1],[10904,1],[10907,1],[10909,1],[10912,1],[10920,1],[10923,3],[10965,1],[10968,1],[10971,1],[10974,1],[11043,1],[11045,11],[11210,1],[11213,1],[11218,12],[11242,3],[11246,2],[11250,1],[11252,2],[11255,1],[11257,1],[11259,2],[11262,6],[11526,1],[11528,15],[11583,13],[11648,13],[11705,17],[11886,14],[11916,14],[11988,14],[12124,16],[12182,15],[12375,14],[12543,10],[12609,12],[12694,1],[12696,11],[13049,12],[13073,6],[13088,1],[13091,1],[13095,1],[13103,1],[13106,1],[13108,1],[13230,1],[13232,11],[13409,15],[13438,14],[13610,13],[13739,16],[13768,1],[13770,15],[13789,14],[13847,18],[13949,12]]
static func visual_parts(source:Array)->Array:
	var result=source.duplicate(false)
	var entry=result[0].duplicate(false)
	var arrays=entry[0].duplicate(false)
	var col:PackedColorArray=arrays[Mesh.ARRAY_COLOR].duplicate()
	var tags:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV2]
	var count=0
	assert(col.size()==14093 and tags.size()==col.size())
	for r in PLASTER_RUNS:
		for i in range(r[0],r[0]+r[1]):
			assert(tags[i].x==0. and minf(col[i].r,minf(col[i].g,col[i].b))>160./255.)
			col[i]=Color8(233,232,226)
			count+=1
	assert(count==1039)
	arrays[Mesh.ARRAY_COLOR]=col;entry[0]=arrays;result[0]=entry
	return result
