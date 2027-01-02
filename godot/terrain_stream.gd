extends Node3D

# Always keep the lightweight horizon. Only one detail tile is built at a
# time, with its own loader so it never races the building texture cache.
const GRID=Vector2i(7,6)
const TILE=Vector2(128,96)
const ORIGIN=Vector2(-174,-368)
const MARGIN=24.
var loader=preload("res://assets.gd").new()
var distant=[]
var instances=[]
var active={}
const CACHE_LIMIT=6
const INDEX_FILE="res://world/terrain_indices.fm"
var recent={}
var offsets=[]
var requests=[]
var pending=-1
var job=-1
var result
var center=Vector2.INF
var radius=96.
var streets:Texture2D
var overview:Texture2D
var far_material=ShaderMaterial.new()

func distance_to_tile(i):
	var corner=ORIGIN+Vector2(i%GRID.x,floori(i/float(GRID.x)))*TILE
	return center.distance_to(center.clamp(corner,corner+TILE))

func index_directory():
	if not FileAccess.file_exists(INDEX_FILE):return []
	var file=FileAccess.open(INDEX_FILE,FileAccess.READ)
	if not file or file.get_buffer(32).hex_encode()!=FileAccess.get_sha256("res://world/height.fm"):return []
	var entries=[]
	for i in GRID.x*GRID.y:
		var size=file.get_32()
		var packed=file.get_32()
		if size<=0 or size%12 or size>128*96*24 or packed<=0 or file.get_position()+packed>file.get_length():return []
		entries.append([file.get_position(),packed,size])
		file.seek(file.get_position()+packed)
	return entries

func initialize(point):
	offsets=index_directory()
	far_material.shader=preload("res://paving.gdshader")
	preload("res://street_detail.gd").bind_ground(far_material)
	preload("res://street_detail.gd").bind_center(far_material,"frydek")
	far_material.set_shader_parameter("streets",streets)
	for i in GRID.x*GRID.y:
		var mesh=loader.mesh("far"+str(i))
		if i==0:
			overview=mesh.surface_get_material(0).albedo_texture
			far_material.set_shader_parameter("atlas",overview)
		var tile=MeshInstance3D.new()
		tile.mesh=mesh
		tile.material_override=far_material
		add_child(tile)
		instances.append(tile)
		distant.append(mesh)
	prioritize(point,false)
	while not requests.is_empty() and distance_to_tile(requests[0])<35.:
		var i=requests.pop_front()
		install(i,read_tile(i))

func read_tile(i):
	var parts=loader.decode("land"+(str(i) if i else ""))
	if offsets.is_empty():return parts
	var file=FileAccess.open(INDEX_FILE,FileAccess.READ)
	if file:
		var entry=offsets[i]
		file.seek(entry[0])
		var data=file.get_buffer(entry[1]).decompress(entry[2],FileAccess.COMPRESSION_DEFLATE)
		if data.size()==entry[2]:parts[0][0][Mesh.ARRAY_INDEX]=data.to_int32_array()
	return parts

func install(i,parts):
	var mesh=loader.upload(parts)
	var mat=ShaderMaterial.new()
	mat.shader=far_material.shader
	preload("res://street_detail.gd").bind_ground(mat)
	preload("res://street_detail.gd").bind_center(mat,"frydek")
	mat.set_shader_parameter("streets",streets)
	mat.set_shader_parameter("atlas",mesh.surface_get_material(0).albedo_texture)
	instances[i].mesh=mesh
	instances[i].material_override=mat
	active[i]=true

func prioritize(point,low):
	center=Vector2(point.x,point.z)
	radius=62. if low else 96.
	requests.clear()
	for i in instances.size():
		var d=distance_to_tile(i)
		if active.has(i):
			if d>radius+MARGIN:
				recent[i]=[instances[i].mesh,instances[i].material_override]
				instances[i].mesh=distant[i]
				instances[i].material_override=far_material
				active.erase(i)
		elif d<=radius and i!=pending:
			if recent.has(i):
				instances[i].mesh=recent[i][0]
				instances[i].material_override=recent[i][1]
				active[i]=true
				recent.erase(i)
			else:
				requests.append(i)
	# Evict only after restoring all needed tiles, independent of grid order.
	while recent.size()>CACHE_LIMIT:recent.erase(recent.keys()[0])
	requests.sort_custom(func(a,b):return distance_to_tile(a)<distance_to_tile(b))

func prepare(i):
	result=read_tile(i)

func poll():
	if job!=-1:
		if not WorkerThreadPool.is_task_completed(job):return
		WorkerThreadPool.wait_for_task_completion(job)
		if distance_to_tile(pending)<=radius+MARGIN:install(pending,result)
		job=-1
		pending=-1
		result=null
	if not requests.is_empty():
		pending=requests.pop_front()
		job=WorkerThreadPool.add_task(prepare.bind(pending))

func flush_still():
	assert(job==-1)
	for i in requests:install(i,read_tile(i))
	requests.clear()

func ready_for_view():
	return job==-1 and requests.is_empty()

func _exit_tree():
	if job!=-1:WorkerThreadPool.wait_for_task_completion(job)
