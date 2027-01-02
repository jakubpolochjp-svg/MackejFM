extends Node3D
const ORIGIN = Vector3(1110,41,1070)
var BUILD_LABEL=String(ProjectSettings.get_setting("application/config/version")).get_slice("-",1)+" • 02.01.2027"
var city_sites=preload("res://district_sites107.gd").new()
var station_entrance=preload("res://station_entrance.gd").new()
var garage=preload("res://square_cars.gd").new()
const START = Vector3(2,0,13)
const PARK = Vector3(5,0,12)
var assets = preload("res://assets.gd").new()
var heights: PackedFloat32Array
var player := CharacterBody3D.new()
var car := CharacterBody3D.new()
var avatar := MeshInstance3D.new()
var camera := Camera3D.new()
var sun := DirectionalLight3D.new()
var walk_weight=0.
var driving = false
var wheels=[]
var motorcycle=preload("res://motorcycle.gd").new()
var pustky=preload("res://pustky_park.gd").new()
var moto_active=false
var moto_swap_requested=false
var car_shapes:Array[CollisionShape3D]=[]
var chassis:MeshInstance3D
var rotation_wheel=0.
var steering=0.
var speed = 0.0
var road_slip=0.
const HANDBRAKE_SLIP_MAX=.2024
var traffic_wait=preload("res://traffic_wait.gd").new()
var heading = 0.0
var pitch = 0.15
var stride = 0.0
var jump_requested=false
const WALK_GRAVITY=18.0
const JUMP_SPEED=5.4
var hud := Label.new()
var drive_dashboard=preload("res://drive_dashboard.gd").new()
var hint := Label.new()
var task_hud := Label.new()
var tasks=preload("res://transport_tasks.gd").new()
var road_task=preload("res://road_trip_task.gd").new()
var walk_task=preload("res://walk_task.gd").new()
var walk_marker=Label3D.new()
var walk_marker_index=-1
var show_tasks=true
var task_refresh=0.
var task_train_target=-1
var preferences=preload("res://game_preferences.gd").new()
var settings=preload("res://settings_menu.gd").new()
var frame_monitor=preload("res://frame_monitor.gd").new()
var screenshot=preload("res://screenshot_capture.gd").new()
var frame_hud=Label.new()
var frame_hud_refresh=0.
var travel_phase=0
var travel_resume_pending=false
var travel_label=Label.new()
var travel_warmup_us=0
var test = "--check" in OS.get_cmdline_user_args()
var shots = "--shots" in OS.get_cmdline_user_args()
var district=preload("res://district_map.gd").new()
var drift=preload("res://drift.gd").new()
var streetlights=preload("res://street_lights.gd").new()
var cycle=preload("res://daylight.gd").new()
var busy = true
var stats=false
var economy=false
var foliage=[]

var south=preload("res://height_patch.gd").new()
var south_ready=false
var west=preload("res://height_patch.gd").new()
var west_ready=false
var westnorth=preload("res://height_patch.gd").new()
var westnorth_ready=false
var westnorth_buildings=preload("res://south_buildings.gd").new()
var westnorth_buildings_ready=false
var riviera=preload("res://height_patch.gd").new()
var riviera_ready=false
var riviera_buildings=preload("res://south_buildings.gd").new()
var riviera_buildings_ready=false
var riviera_rail=preload("res://riviera_rail.gd").new()
var reast=preload("res://height_patch.gd").new()
var reast_ready=false
var reast_buildings=preload("res://south_buildings.gd").new()
var reast_buildings_ready=false
var scentral=preload("res://height_patch.gd").new()
var scentral_ready=false
var scentral_buildings=preload("res://south_buildings.gd").new()
var scentral_buildings_ready=false
var southgap=preload("res://height_patch.gd").new()
var southgap_ready=false
var southgap_buildings=preload("res://south_buildings.gd").new()
var southgap_buildings_ready=false
var wupper=preload("res://height_patch.gd").new()
var wupper_ready=false
var wupper_buildings=preload("res://south_buildings.gd").new()
var wupper_buildings_ready=false
var whigh=preload("res://height_patch.gd").new()
var whigh_ready=false
var whigh_buildings=preload("res://south_buildings.gd").new()
var whigh_buildings_ready=false
var wtop=preload("res://height_patch.gd").new()
var wtop_ready=false
var wtop_buildings=preload("res://south_buildings.gd").new()
var wtop_buildings_ready=false
var dobraeast=preload("res://height_patch.gd").new()
var dobraeast_ready=false
var dobraeast_buildings=preload("res://south_buildings.gd").new()
var dobraeast_buildings_ready=false
var dobranorth=preload("res://height_patch.gd").new()
var dobranorth_ready=false
var dobranorth_buildings=preload("res://south_buildings.gd").new()
var dobranorth_buildings_ready=false
var west_buildings=preload("res://south_buildings.gd").new()
var west_buildings_ready=false
const BASE_WORLD=Rect2(-1070,-1808,6400,3840)
var terrain_patches={}
var south_buildings=preload("res://south_buildings.gd").new()
var south_buildings_ready=false
var south_population=preload("res://south_population.gd").new()
var west_population=preload("res://south_population.gd").new()
var westnorth_population=preload("res://south_population.gd").new()
var riviera_population=preload("res://south_population.gd").new()
var reast_population=preload("res://south_population.gd").new()
var scentral_population=preload("res://south_population.gd").new()
var southgap_population=preload("res://south_population.gd").new()
var wupper_population=preload("res://south_population.gd").new()
var whigh_population=preload("res://south_population.gd").new()
var wtop_population=preload("res://south_population.gd").new()
var dobraeast_population=preload("res://south_population.gd").new()
var dobranorth_population=preload("res://south_population.gd").new()
var ground_tiles=preload("res://ground_tiles.gd").new()
var life=preload("res://street_life.gd").new()
var train=preload("res://rail_service.gd").new()
var bus_pilot=preload("res://bus_pilot.gd").new()
var mistek_square=preload("res://mistek_square.gd").new()
var east=preload("res://outskirts.gd").new()
var city_sound=preload("res://city_audio.gd").new()

# register_patch rejects overlaps with BASE_WORLD. Keep the inclusive
# seam and a centimetre of rounding tolerance on the full lookup path.
var core_interior=BASE_WORLD.grow(-.01)
var core_prefetch=BASE_WORLD.grow(-129.)
var patch_entries:Array=[]

func patch_at(point:Vector2):
	if core_interior.has_point(point):return null
	for entry in patch_entries:
		var p=entry.node
		if p.contains(point):return p
	return null

func patch_height(x,z):
	var patch=patch_at(Vector2(x,z))
	return null if patch==null else patch.sample_height(Vector2(x,z))

# Return the exact directed seam from a new rectangle to an old one.
# This stage permits a whole new edge contained in the older rectangle.
func seam_line(rect:Rect2,other:Rect2,seam:String):
	match seam:
		"north":
			if rect.position.y==other.end.y and rect.position.x>=other.position.x and rect.end.x<=other.end.x:return [rect.position,Vector2(2,0),int(rect.size.x/2)+1,Vector2(0,-2)]
		"south":
			if rect.end.y==other.position.y and rect.position.x>=other.position.x and rect.end.x<=other.end.x:return [Vector2(rect.position.x,rect.end.y),Vector2(2,0),int(rect.size.x/2)+1,Vector2(0,2)]
		"east":
			if rect.end.x==other.position.x and rect.position.y>=other.position.y and rect.end.y<=other.end.y:return [Vector2(rect.end.x,rect.position.y),Vector2(0,2),int(rect.size.y/2)+1,Vector2(2,0)]
		"west":
			if rect.position.x==other.end.x and rect.position.y>=other.position.y and rect.end.y<=other.end.y:return [rect.position,Vector2(0,2),int(rect.size.y/2)+1,Vector2(-2,0)]
	return []

func opposite_edge(seam:String):
	return {"north":"south","south":"north","east":"west","west":"east"}[seam]

func actual_seam(rect:Rect2,other:Rect2):
	for seam in ["north","south","east","west"]:
		if not seam_line(rect,other,seam).is_empty():return seam
	return ""

# Validate the old baked seam and each declared adjacent patch's manifest
# and actual heights. No implicit overlap, no phantom join.
func register_patch(key:String,patch,path:String,seam:String):
	add_child(patch)
	if not patch.initialize(path+"/height") or not patch.attach_surface(path+"/surface"):return false
	var rect=Rect2(patch.rect.position-patch.SOURCE_ORIGIN,patch.rect.size)
	if terrain_patches.has(key) or BASE_WORLD.intersects(rect):return false
	var base_line=seam_line(rect,BASE_WORLD,seam)
	if base_line.is_empty():return false
	var hbytes=FileAccess.get_file_as_bytes(path+"/height/manifest.json")
	var sbytes=FileAccess.get_file_as_bytes(path+"/surface/manifest.json")
	var hm=JSON.parse_string(hbytes.get_string_from_utf8())
	var sm=JSON.parse_string(sbytes.get_string_from_utf8())
	var neighbor_rows=hm.get("neighbors",[])
	var surfaces=sm.get("neighbors",[])
	if neighbor_rows.size()!=surfaces.size():return false
	var connections={seam:"base"}
	var joins=[]
	for neighbor_key in terrain_patches:
		var entry=terrain_patches[neighbor_key]
		if entry.rect.intersects(rect) or entry.node.source_sha!=patch.source_sha:return false
		var shared=actual_seam(rect,entry.rect)
		# Refuse unsupported partial joins as well; do not silently open
		# an apron unless both full edge spans have validated samples.
		if shared.is_empty():
			if not actual_seam(entry.rect,rect).is_empty():return false
			continue
		var line=seam_line(rect,entry.rect,shared)
		var inverse=seam_line(entry.rect,rect,opposite_edge(shared))
		if inverse.is_empty() or inverse[2]!=line[2]:return false
		var declaration={}
		var surf={}
		for row in neighbor_rows:
			if row.patch==entry.asset_id:declaration=row
		for row in surfaces:
			if row.patch==entry.asset_id:surf=row
		if declaration.is_empty() or surf.is_empty() or declaration.seamSide!=shared or surf.seamSide!=shared:return false
		if declaration.heightManifestSHA256!=entry.height_sha or surf.surfaceManifestSHA256!=entry.surface_sha:return false
		if declaration.exactOldSeamSamples!=line[2] or connections.has(shared):return false
		connections[shared]=neighbor_key
		joins.append({"key":neighbor_key,"line":line,"edge":shared})
	if joins.size()!=neighbor_rows.size():return false
	for tile in patch.records:
		var data=patch.raw_tile(tile)
		if data.is_empty():
			patch.data_cache.clear()
			return false
		patch.data_cache[tile]=data
	for i in base_line[2]:
		var p=base_line[0]+base_line[1]*i
		var grid=Vector2i(((p-BASE_WORLD.position)*.5).round())
		var expect=east.samples[grid.y*3201+grid.x]
		if patch.sample_height(p)!=expect:
			patch.data_cache.clear()
			return false
	# Compute exact central-difference exterior samples on both sides
	# before building or refreshing either visual mesh.
	for join in joins:
		var other=terrain_patches[join.key].node
		var prior=other.data_cache.duplicate()
		var valid=true
		for tile in other.records:
			var data=other.raw_tile(tile)
			if data.is_empty():valid=false;break
			other.data_cache[tile]=data
		var outer=PackedFloat32Array()
		var inner=PackedFloat32Array()
		var line=join.line
		if valid:
			for i in line[2]:
				var p=line[0]+line[1]*i
				if patch.sample_height(p)!=other.sample_height(p):
					valid=false;break
				outer.append(other.sample_height(p+line[3]))
				inner.append(patch.sample_height(p-line[3]))
		other.data_cache=prior
		if not valid:
			patch.data_cache.clear()
			return false
		join["outer"]=outer
		join["inner"]=inner
	patch.data_cache.clear()
	for join in joins:
		if not patch.set_external_edge(join.edge,join.outer):return false
	if not patch.build_distant():return false
	for join in joins:
		var other=terrain_patches[join.key]
		if not other.node.set_external_edge(opposite_edge(join.edge),join.inner):
			for previous in joins:
				terrain_patches[previous.key].node.clear_external_edge(opposite_edge(previous.edge))
			patch.hide()
			return false
		other.connections[opposite_edge(join.edge)]=key
	terrain_patches[key]={"node":patch,"rect":rect,"seam":seam,"asset_id":path.get_file(),"height_sha":patch.digest(hbytes),"surface_sha":patch.digest(sbytes),"connections":connections}
	patch_entries=terrain_patches.values()
	district.set_extension(key,rect,patch.overview)
	return true

func disable_patch(key:String):
	if not terrain_patches.has(key):return
	var p=terrain_patches[key].node
	p.follow(Vector2(9000,9000))
	p.clear_detail_cache()
	p.hide()
	terrain_patches.erase(key)
	patch_entries=terrain_patches.values()
	for entry in terrain_patches.values():
		for edge in entry.connections.keys():
			if entry.connections[edge]==key:
				entry.connections.erase(edge)
				entry.node.clear_external_edge(edge)
	district.remove_extension(key)
	if key=="south":
		south_ready=false
		district.south_available=false
		if south_buildings_ready:south_buildings.follow(Vector2(9000,9000))
		south_buildings.hide()
		life.disable_south_population()
	if key=="west":
		west_ready=false
		district.west_available=false
		if west_buildings_ready:west_buildings.follow(Vector2(9000,9000))
		west_buildings.hide()
		life.disable_population("west")
		# Cross-patch loop depends on the west bundles. Remove its
		# routes before any traffic could enter unsupported terrain.
		life.disable_population("westnorth")
	if key=="westnorth":
		westnorth_ready=false
		district.westnorth_available=false
		if westnorth_buildings_ready:westnorth_buildings.follow(Vector2(9000,9000))
		westnorth_buildings.hide()
		life.disable_population("westnorth")
	if key=="riviera":
		riviera_ready=false
		district.riviera_available=false
		if riviera_buildings_ready:riviera_buildings.follow(Vector2(9000,9000))
		riviera_buildings.hide()
		life.disable_population("riviera")
		life.disable_population("reast")
		riviera_rail.hide()
		district.rail_studies.clear()
	if key=="reast":
		reast_ready=false
		district.reast_available=false
		if reast_buildings_ready:reast_buildings.follow(Vector2(9000,9000))
		reast_buildings.hide()
		life.disable_population("reast")
	if key=="scentral":
		scentral_ready=false
		district.scentral_available=false
		if scentral_buildings_ready:scentral_buildings.follow(Vector2(9000,9000))
		scentral_buildings.hide()
		life.disable_population("scentral")
	if key=="southgap":
		southgap_ready=false
		district.southgap_available=false
		if southgap_buildings_ready:southgap_buildings.follow(Vector2(9000,9000))
		southgap_buildings.hide()
		life.disable_population("southgap")
	if key=="wupper":
		wupper_ready=false
		district.wupper_available=false
		if wupper_buildings_ready:wupper_buildings.follow(Vector2(9000,9000))
		wupper_buildings.hide()
		life.disable_population("wupper")
	if key=="whigh":
		whigh_ready=false
		district.whigh_available=false
		if whigh_buildings_ready:whigh_buildings.follow(Vector2(9000,9000))
		whigh_buildings.hide()
		life.disable_population("whigh")
	if key=="wtop":
		wtop_ready=false
		district.wtop_available=false
		if wtop_buildings_ready:wtop_buildings.follow(Vector2(9000,9000))
		wtop_buildings.hide()
		life.disable_population("wtop")
	if key=="dobraeast":
		dobraeast_ready=false
		district.dobraeast_available=false
		if dobraeast_buildings_ready:dobraeast_buildings.follow(Vector2(9000,9000))
		dobraeast_buildings.hide()
		life.disable_population("dobraeast")
	if key=="dobranorth":
		dobranorth_ready=false
		district.dobranorth_available=false
		if dobranorth_buildings_ready:dobranorth_buildings.follow(Vector2(9000,9000))
		dobranorth_buildings.hide()
		life.disable_population("dobranorth")

func ground(x,z):
	var park_y=pustky.height_at(x,z)
	if park_y!=null:return park_y
	var ext=patch_height(x,z)
	if ext!=null:return ext
	if x>978 or z>976 or z< -1040:return east.height(x,z)
	var u = clampi(roundi(x)+1070,0,2048)
	var v = clampi(roundi(z)+1040,0,2016)
	return heights[v*2049+u]

func on_floor(p):
	return Vector3(p.x,ground(p.x,p.z)+0.12,p.z)

func display_mesh(id,parent,position3,walls=null):
	var m=MeshInstance3D.new()
	parent.add_child(m)
	m.mesh=city_sites.windows.mesh(id,assets) if id.begins_with("site_") and walls==null else assets.mesh(id,walls)
	m.position=position3
	m.name=id
	return m

func shape(body,geom,offset):
	var collision=CollisionShape3D.new()
	collision.shape=geom
	body.add_child(collision)
	collision.position=offset

func obstacle(spot,r):
	var body=StaticBody3D.new()
	add_child(body)
	var cyl=CylinderShape3D.new()
	cyl.radius=r
	cyl.height=2.0
	shape(body,cyl,on_floor(spot)+Vector3.UP*0.8)

func lighting():
	var env=Environment.new()
	var sky=Sky.new()
	var sky_mat=ShaderMaterial.new()
	sky_mat.shader=preload("res://horizon.gdshader")
	var weather=Image.new()
	weather.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/clouds.fm"))
	weather.generate_mipmaps()
	sky_mat.set_shader_parameter("weather",ImageTexture.create_from_image(weather))
	sky.radiance_size=Sky.RADIANCE_SIZE_64
	sky.process_mode=Sky.PROCESS_MODE_INCREMENTAL
	sky.sky_material=sky_mat
	env.sky=sky
	env.background_mode=Environment.BG_SKY
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("c5d6ef")
	env.ambient_light_energy=0.36
	env.fog_enabled=true
	env.fog_sky_affect=.12
	env.fog_density=0.0031
	env.fog_light_color=Color("c3d6e5")
	env.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	camera.environment=env
	sun.rotation_degrees=Vector3(-33,-56,0)
	sun.light_energy=0.38
	sun.light_color=Color("ffe1bc")
	sun.shadow_enabled=true
	# Adjacent facade panels often use opposing normals. A large offset
	# along those normals projects rectangular steps onto coplanar plaster.
	# Offset primarily in light space, keeping the near cascade for trim.
	sun.shadow_normal_bias=.2
	sun.shadow_bias=6.
	sun.directional_shadow_blend_splits=true
	sun.directional_shadow_max_distance=96
	add_child(sun)

var tree_positions={}
var tree_bodies={}
var tree_cell=Vector2i(-999,-999)
func nearby_trees(p):
	var cell=Vector2i((Vector2(p.x,p.z)/48).floor())
	if cell==tree_cell:return
	tree_cell=cell
	for key in tree_bodies.keys():
		if abs(key.x-cell.x)>2 or abs(key.y-cell.y)>2:
			tree_bodies[key].queue_free()
			tree_bodies.erase(key)
	for x in range(cell.x-1,cell.x+2):
		for z in range(cell.y-1,cell.y+2):
			var key=Vector2i(x,z)
			if tree_bodies.has(key) or not tree_positions.has(key):continue
			var body=StaticBody3D.new()
			body.position=Vector3(x*48,0,z*48)
			for item in tree_positions[key]:
				var cylinder=CylinderShape3D.new()
				cylinder.radius=item.w
				cylinder.height=2.
				shape(body,cylinder,Vector3(item.x,item.y+1.,item.z)-body.position)
			add_child(body)
			tree_bodies[key]=body

func nature():
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/nature.fm"))
	for lamp in data[1]:
		var base=Vector3(lamp[0],0,lamp[1])-ORIGIN
		base.y=ground(base.x,base.z)
		obstacle(base,.15)
		cycle.lantern(base)
	obstacle(Vector3(data[0][0],0,data[0][1])-ORIGIN,3.15)
	# Share the silhouette across the map and cull the leaf clusters by block.
	var blocks={}
	var canopy=[]
	var all_trees=data[2]+JSON.parse_string(FileAccess.get_file_as_string("res://world/groves.fm"))
	if pustky.valid:
		var move=pustky.meta.treeRelocation
		for tree in all_trees:
			if Vector2(tree[0],tree[1]).distance_to(Vector2(move.old[0],move.old[1]))<.15:
				tree[0]=move.new[0];tree[1]=move.new[1];pustky.relocated_trees+=1;break
	if south_ready and south_population.ready:all_trees.append_array(south_population.tree_rows)
	if west_ready and west_population.ready:all_trees.append_array(west_population.tree_rows)
	if westnorth_ready and westnorth_population.ready:all_trees.append_array(westnorth_population.tree_rows)
	if riviera_ready and riviera_population.ready:all_trees.append_array(riviera_population.tree_rows)
	if reast_ready and reast_population.ready:all_trees.append_array(reast_population.tree_rows)
	if scentral_ready and scentral_population.ready:all_trees.append_array(scentral_population.tree_rows)
	if southgap_ready and southgap_population.ready:all_trees.append_array(southgap_population.tree_rows)
	if wupper_ready and wupper_population.ready:all_trees.append_array(wupper_population.tree_rows)
	if whigh_ready and whigh_population.ready:all_trees.append_array(whigh_population.tree_rows)
	if wtop_ready and wtop_population.ready:all_trees.append_array(wtop_population.tree_rows)
	if dobraeast_ready and dobraeast_population.ready:all_trees.append_array(dobraeast_population.tree_rows)
	if dobranorth_ready and dobranorth_population.ready:all_trees.append_array(dobranorth_population.tree_rows)
	for t in all_trees:
		var p=Vector3(t[0],0,t[1])-ORIGIN
		p.y=ground(p.x,p.z)
		var h=clampf(t[2],3,16)
		var id=canopy.size()
		var basis=Basis(Vector3.UP,id*2.4).scaled(Vector3(.83+.05*(id%5),1,.91)*h)
		var instance=Transform3D(basis,p)
		var cell=Vector2i(floori(p.x/48),floori(p.z/48))
		if not blocks.has(cell):blocks[cell]=[]
		blocks[cell].append(instance)
		canopy.append(instance)
		if not tree_positions.has(cell):tree_positions[cell]=[]
		tree_positions[cell].append(Vector4(p.x,p.y,p.z,h*.021))
	tree_cell=Vector2i(-999,-999)
	nearby_trees(START)
	var trunks=preload("res://tree_detail.gd").create(assets)
	var leaves=assets.mesh("leaves")
	for batch in blocks.values():
		tree_batch(trunks,batch,false)
		tree_batch(leaves,batch,true)

func tree_batch(mesh,transforms,detail):
	var inst=MultiMeshInstance3D.new()
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.mesh=mesh
	mm.instance_count=transforms.size()
	for i in transforms.size():mm.set_instance_transform(i,transforms[i])
	inst.multimesh=mm
	inst.visibility_range_end=215
	if detail:
		foliage.append(inst)
		inst.visibility_range_end=66
		inst.visibility_range_end_margin=7
		inst.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(inst)

# Only one job touches the shared texture cache after initialization.
# Attach physics and scene nodes on the main thread.
var houses=[]
var resident={}
# Source-only exterior cast proxy, lazily cached only when the exact castle
# is streamed. Original visible geometry and collision are untouched.
var castle_shadow_spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://world/zamecke_castle_shadow.fm")) if FileAccess.file_exists("res://world/zamecke_castle_shadow.fm") else {}
var castle_shadow_mesh:ArrayMesh=null

# Closed inset structural casters for reviewed DOT imports. When a source
# or proxy hash changes, fall back to the original visual mesh's shadow.
var dot_shadow_specs:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://world/dot_closed_shadow_proxies.fm")).models if FileAccess.file_exists("res://world/dot_closed_shadow_proxies.fm") else {}
var dot_shadow_meshes:Dictionary={}
# Original placeholder facade rhythm on explicitly unverified source faces only.
# Source hash pins the fallback to the exact reviewed packed model.
var dot_neutral_fallbacks:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://world/dot_neutral_fallbacks.fm")).models if FileAccess.file_exists("res://world/dot_neutral_fallbacks.fm") else {}
func attach_dot_shadow_proxy(id:String,body:Node3D,facade:MeshInstance3D):
	if not dot_shadow_specs.has(id):return
	var rec=dot_shadow_specs[id]
	if not dot_shadow_meshes.has(id):
		var source="res://world/"+id+".fm"
		var proxy="res://world/"+String(rec.asset)
		if not FileAccess.file_exists(source) or not FileAccess.file_exists(proxy):return
		if FileAccess.get_sha256(source)!=rec.sourceSHA256 or FileAccess.get_sha256(proxy)!=rec.assetSHA256:return
		var mesh=assets.mesh(String(rec.asset).trim_suffix(".fm"))
		if mesh.get_surface_count()!=1 or mesh.surface_get_array_index_len(0)!=int(rec.triangleCount)*3:return
		dot_shadow_meshes[id]=mesh
	var shadow=MeshInstance3D.new()
	shadow.name="DotClosedShadowProxy"
	shadow.mesh=dot_shadow_meshes[id]
	shadow.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	facade.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	body.add_child(shadow)


var replacement_mask=Image.create(2048,1,false,Image.FORMAT_R8)
var replacement_texture=ImageTexture.create_from_image(replacement_mask)
var mask_dirty=false
# Reviewed adjacent model groups switch from fallback to detailed exteriors
# together. The original verified collision proxies stay active.
var atomic_model_groups=JSON.parse_string(FileAccess.get_file_as_string("res://world/daisy_import_groups.fm"))
var group_by_house:Dictionary={}
func pair_members(id):
	return group_by_house.get(id,[])
func model_visible(id):
	if not resident.has(id):return false
	for member in pair_members(id):
		if not resident.has(member):return false
	return true
func refresh_pair_visibility(id):
	var group=pair_members(id)
	if group.is_empty():return
	for member in group:
		var visible_now=model_visible(member)
		if resident.has(member):resident[member].visible=visible_now
		replace_block(by_id[member],visible_now)

func replace_block(row,enabled):
	if row.size()<8:return
	replacement_mask.set_pixel(int(row[7]),0,Color.WHITE if enabled else Color.BLACK)
	mask_dirty=true

func flush_mask():
	if mask_dirty:
		replacement_texture.update(replacement_mask)
		mask_dirty=false

var queue=[]
var worker=-1
var pending=[]
var prepared=[]
var focus=Vector3.INF

func location(row):
	return Vector3(row[2],0,row[4])

func pinned(row):
	return location(row).distance_to(START)<36

func decode_house(row):
	var walls=PackedVector3Array()
	# Existing solids stay authoritative while the visual LOD changes.
	var proxy=row.size()>=8 and not row[0].begins_with("AUX.")
	var mesh=assets.decode(row[0],null if proxy else walls)
	return [mesh,walls]

func build_house(row):
	prepared=decode_house(row)

var house_cache=preload("res://house_cache.gd").new()

func restore_house(row):
	var body=house_cache.take(row[0])
	if not body:return false
	body.visible=true
	body.get_child(0).lod_bias=.65 if economy and row[0]!="BU.29274925" else 1.
	register_house(row,body)
	return true

func load_house_now(row):
	if not restore_house(row):attach_house(row,decode_house(row))

var wall_occlusion=preload("res://wall_occlusion.gd").new()
func attach_house(row,result):
	var body=StaticBody3D.new()
	body.position=Vector3(row[2],row[3],row[4])
	var facade=MeshInstance3D.new()
	var visual_parts=result[0]
	if row[0]=="BU.29274919":
		visual_parts=preload("res://zamecke_1257_door.gd").visual_parts(visual_parts)
	visual_parts=preload("res://zamecke_square_roof_orientation.gd").oriented(row[0],visual_parts)
	facade.mesh=assets.upload(visual_parts)
	if dot_neutral_fallbacks.has(row[0]):
		var fallback=dot_neutral_fallbacks[row[0]]
		if FileAccess.get_sha256("res://world/"+row[0]+".fm")==fallback.sourceSHA256:
			for index in fallback.surfaces:
				assert(int(index)<facade.mesh.get_surface_count())
				facade.set_surface_override_material(int(index),block_material)
	# Keep the original PBR surface available when inspecting the source.
	if assets.square_glass.has(row[0]) and visual_parts[0][0][Mesh.ARRAY_TEX_UV2]!=null:
		facade.set_surface_override_material(0,assets.plaster)
	wall_occlusion.attach(row[0],facade,visual_parts,assets.plaster)
	if economy and row[0]!="BU.29274925":facade.lod_bias=.65
	# Window reveals and roofs can be single sheets. Allow either side to
	# cast so light cannot pass through an entire row onto the pavement.
	# The castle below still uses only its dedicated closed caster.
	facade.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	facade.name=row[0]
	body.add_child(facade)
	if not castle_shadow_spec.is_empty() and row[0]==castle_shadow_spec.owner:
		assert(FileAccess.get_sha256("res://world/"+row[0]+".fm")==castle_shadow_spec.sourceSHA256)
		assert(FileAccess.get_sha256("res://world/"+castle_shadow_spec.asset+".fm")==castle_shadow_spec.assetSHA256)
		if castle_shadow_mesh==null:
			castle_shadow_mesh=assets.mesh(castle_shadow_spec.asset)
			assert(castle_shadow_mesh.get_surface_count()==1 and castle_shadow_mesh.surface_get_array_index_len(0)==int(castle_shadow_spec.triangleCount)*3)
		var shadow=MeshInstance3D.new();shadow.name="CastleClosedShadowProxy";shadow.mesh=castle_shadow_mesh
		shadow.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		facade.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		body.add_child(shadow)
	attach_dot_shadow_proxy(row[0],body,facade)
	if not result[1].is_empty():
		var hull=ConcavePolygonShape3D.new()
		hull.backface_collision=true
		hull.set_faces(result[1])
		shape(body,hull,Vector3.ZERO)
	if row[0]=="BU.29274919":
		body.add_child(preload("res://zamecke_1257_door.gd").create(result[0][0][0],assets.plaster))
	register_house(row,body)

func register_house(row,body):
	add_child(body)
	resident[row[0]]=body
	if pair_members(row[0]).is_empty():replace_block(row,true)
	else:refresh_pair_visibility(row[0])

var house_index=preload("res://house_index.gd").new()
var by_id={}
var region=preload("res://district_land.gd").new()
var terrain=preload("res://terrain_stream.gd").new()

func prioritize(point):
	focus=Vector3(point.x,0,point.z)
	terrain.prioritize(focus,economy)
	ground_tiles.follow(focus)
	for key in terrain_patches.keys():
		if not terrain_patches[key].node.follow(Vector2(focus.x,focus.z)):
			push_error(key+" patch streaming failed; extension disabled until restart")
			disable_patch(key)
	if south_ready and south_buildings_ready:south_buildings.follow(Vector2(focus.x,focus.z))
	if west_ready and west_buildings_ready:west_buildings.follow(Vector2(focus.x,focus.z))
	if westnorth_ready and westnorth_buildings_ready:westnorth_buildings.follow(Vector2(focus.x,focus.z))
	if riviera_ready and riviera_buildings_ready:riviera_buildings.follow(Vector2(focus.x,focus.z))
	if reast_ready and reast_buildings_ready:reast_buildings.follow(Vector2(focus.x,focus.z))
	if scentral_ready and scentral_buildings_ready:scentral_buildings.follow(Vector2(focus.x,focus.z))
	if southgap_ready and southgap_buildings_ready:southgap_buildings.follow(Vector2(focus.x,focus.z))
	if wupper_ready and wupper_buildings_ready:wupper_buildings.follow(Vector2(focus.x,focus.z))
	if whigh_ready and whigh_buildings_ready:whigh_buildings.follow(Vector2(focus.x,focus.z))
	if wtop_ready and wtop_buildings_ready:wtop_buildings.follow(Vector2(focus.x,focus.z))
	if dobraeast_ready and dobraeast_buildings_ready:dobraeast_buildings.follow(Vector2(focus.x,focus.z))
	if dobranorth_ready and dobranorth_buildings_ready:dobranorth_buildings.follow(Vector2(focus.x,focus.z))
	nearby_trees(focus)
	region.track(focus)
	east.prioritize(focus)
	for key in resident.keys():
		var row=by_id[key]
		if location(row).distance_squared_to(focus)>218*218 and not pinned(row):
			replace_block(row,false)
			house_cache.remember(key,resident[key],focus)
			resident.erase(key)
			refresh_pair_visibility(key)
	house_index.select_nearby(focus,resident,pending,queue)

var stream_previous=Vector2.INF
var terrain_prefetch_enabled=true
func stream(point):
	var p=Vector2(point.x,point.z)
	var delta=p-stream_previous
	stream_previous=p
	if Vector3(point.x,0,point.z).distance_squared_to(focus)>36:
		prioritize(point)
	elif terrain_prefetch_enabled and delta.is_finite() and delta.length_squared()>.0004 and delta.length_squared()<36.:
		var ahead=p+delta.normalized()*48.
		# Never stack cold construction on a real prioritize tick.
		# One opportunistic immutable mesh globally, no extra collider.
		if not core_prefetch.has_point(ahead):
			for entry in patch_entries:
				if entry.rect.grow(128.).has_point(ahead) and entry.node.prefetch_detail(ahead):break
	terrain.poll()
	east.poll()
	if worker!=-1:
		if not WorkerThreadPool.is_task_completed(worker):return
		WorkerThreadPool.wait_for_task_completion(worker)
		if pinned(pending) or location(pending).distance_to(focus)<=218:
			attach_house(pending,prepared)
		prepared=[]
		pending=[]
		worker=-1
	if queue.is_empty():return
	# Keep the worker fed after a cheap cache hit. Limit main-thread work.
	var started=Time.get_ticks_usec()
	for i in 3:
		var next=queue.pop_front()
		if not restore_house(next):
			pending=next
			worker=WorkerThreadPool.add_task(build_house.bind(pending))
			return
		if queue.is_empty() or Time.get_ticks_usec()-started>=500:return

func _notification(what):
	if what==NOTIFICATION_WM_CLOSE_REQUEST and not busy and not test and not shots:
		save_preferences()
		if frame_monitor.recording:frame_monitor.stop_benchmark()

func _exit_tree():
	house_cache.clear()
	if worker!=-1:WorkerThreadPool.wait_for_task_completion(worker)

var block_material=ShaderMaterial.new()

func add_measured_shell(row):
	assert(row.status=="MEASURED_ROOF_AND_FOOTPRINT_ONLY_FACADE_PENDING")
	assert(FileAccess.get_sha256("res://world/"+row.mesh+".fm")==row.meshSHA256)
	var at=Vector3(row.anchor[0],row.anchor[1],row.anchor[2])
	var body=StaticBody3D.new();body.name="Measured_"+String(row.id).replace(".","_");add_child(body);body.position=at
	var measured=display_mesh(row.mesh,body,Vector3.ZERO)
	measured.visibility_range_end=335;measured.visibility_range_end_margin=22
	if row.has("surfaceTriangles"):
		assert(measured.mesh.get_surface_count()==row.surfaceTriangles.size())
		for j in row.surfaceTriangles.size():assert(measured.mesh.surface_get_array_index_len(j)==int(row.surfaceTriangles[j])*3)
	else:
		assert(measured.mesh.get_surface_count()==2)
		assert(measured.mesh.surface_get_array_index_len(0)==int(row.roofTriangles)*3 and measured.mesh.surface_get_array_index_len(1)==int(row.wallTriangles)*3)
	var collider=measured.mesh.create_trimesh_shape();collider.backface_collision=true
	shape(body,collider,Vector3.ZERO)

func district_blocks():
	block_material.shader=preload("res://blocks.gdshader")
	block_material.set_shader_parameter("replacements",replacement_texture)
	for key in ["roof_tiles","plaster_grain"]:
		var mask=Image.new()
		var status=mask.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/"+key+".fm"))
		if status!=OK:
			push_warning("Missing surface mask: "+key)
			mask=Image.create(4,4,false,Image.FORMAT_R8)
			mask.fill(Color(.5,.5,.5))
		mask.convert(Image.FORMAT_R8)
		mask.generate_mipmaps()
		var finish=ImageTexture.create_from_image(mask)
		block_material.set_shader_parameter(key,finish)
		if key=="plaster_grain":assets.plaster.set_shader_parameter(key,finish)
	var records=JSON.parse_string(FileAccess.get_file_as_string("res://world/blocks.fm"))
	var base_sources={}
	if FileAccess.file_exists("res://world/zamecke_retail_collisions.fm"):
		var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/zamecke_retail_collisions.fm"))
		assert(data.schema==1)
		base_sources=data.blocks
	var measured_shells={}
	if FileAccess.file_exists("res://world/zamecke_measured_shells.fm"):
		var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/zamecke_measured_shells.fm"))
		assert(data.schema==1)
		measured_shells=data.blocks
	for rec in records:
		# A measured multi-owner block is fully replaced only when all original
		# owners are explicitly accounted for, with old retained bytes verified.
		if measured_shells.has(rec[0]) and measured_shells[rec[0]].has("completeBlockRows"):
			var row=measured_shells[rec[0]]
			assert(not base_sources.has(rec[0]) and not assets.owners.has(rec[0]))
			var replacement_ids=[row.id]
			for extra in row.completeBlockRows:
				assert(extra.id not in replacement_ids and extra.block==rec[0] and extra.beforeBlockSHA256==row.afterBlockSHA256 and int(extra.removedTriangles)==int(row.retainedTriangles))
				replacement_ids.append(extra.id)
			assert(replacement_ids.size()==rec[1].size())
			for id in rec[1]:assert(id in replacement_ids)
			assert(FileAccess.get_sha256("res://world/"+rec[0]+".fm")==row.afterBlockSHA256)
			var original=assets.mesh(rec[0])
			assert(original.get_surface_count()==1 and original.surface_get_array_index_len(0)==int(row.retainedTriangles)*3)
			var a=original.surface_get_arrays(0);var vertices:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
			var retained=PackedVector3Array()
			for i in ix:retained.append(vertices[i])
			assert(assets.inline_key(retained.to_byte_array())=="inline:"+String(row.retainedSHA256))
			add_measured_shell(row)
			for extra in row.completeBlockRows:add_measured_shell(extra)
			continue
		# A validated sole-owner block needs no fallback mesh or old collider.
		# Retain the immutable packed source in the project for provenance.
		if measured_shells.has(rec[0]) and measured_shells[rec[0]].get("exclusiveBlock",false):
			var row=measured_shells[rec[0]]
			assert(rec[1]==[row.id] and not base_sources.has(rec[0]) and not assets.owners.has(rec[0]))
			assert(FileAccess.get_sha256("res://world/"+rec[0]+".fm")==row.beforeBlockSHA256 and row.beforeBlockSHA256==row.afterBlockSHA256)
			var original=assets.mesh(rec[0])
			assert(original.get_surface_count()==1 and original.surface_get_array_index_len(0)==int(row.removedTriangles)*3 and int(row.retainedTriangles)==0)
			add_measured_shell(row)
			continue
		var b=StaticBody3D.new()
		add_child(b)
		var m=display_mesh(rec[0],b,Vector3.ZERO)
		m.material_override=block_material
		m.visibility_range_end=335
		m.visibility_range_end_margin=22
		if base_sources.has(rec[0]):
			var row=base_sources[rec[0]]
			# Legacy single-owner records still use their original schema. New
			# reviewed groups remove all exact owner slots in one pass so a
			# neighboring old wall cannot be removed by a later replacement.
			var source_rows:Array=row.get("rows",[row])
			var slots={};var seen={}
			for source_row in source_rows:
				var slot=int(source_row.slot)
				assert(not slots.has(slot))
				assert(source_row.mapId in rec[1])
				slots[slot]=source_row
				seen[slot]=0
			b.name=rec[0]
			var arrays=m.mesh.surface_get_arrays(0)
			var v:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			var ix:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
			var own:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV2]
			assert(own.size()==v.size() and m.mesh.get_surface_count()==1)
			var retained=PackedVector3Array()
			var removed=0
			for i in range(0,ix.size(),3):
				var slot=int(own[ix[i]].x)
				assert(slot==int(own[ix[i+1]].x) and slot==int(own[ix[i+2]].x))
				if slots.has(slot):
					removed+=1
					seen[slot]+=1
					continue
				retained.append(v[ix[i]]);retained.append(v[ix[i+1]]);retained.append(v[ix[i+2]])
			assert(removed==int(row.removedFaces) and retained.size()==int(row.retainedFaces)*3)
			for slot in slots:assert(seen[slot]==int(slots[slot].removedFaces))
			if retained.is_empty():
				assert(row.retainedSHA256=="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
				if row.has("rows"):
					var covered=[]
					for source_row in source_rows:covered.append(source_row.mapId)
					var expected:Array=rec[1].duplicate();covered.sort();expected.sort()
					assert(covered==expected)
			else:
				assert(assets.inline_key(retained.to_byte_array())=="inline:"+String(row.retainedSHA256))
				var retained_shape=ConcavePolygonShape3D.new()
				retained_shape.set_faces(retained);retained_shape.backface_collision=true
				shape(b,retained_shape,Vector3.ZERO)
			for source_row in source_rows:
				var payload=FileAccess.get_file_as_bytes("res://world/"+source_row.file)
				assert(assets.inline_key(payload)=="inline:"+String(source_row.sha256))
				var source_faces=payload.to_vector3_array()
				assert(source_faces.size()==int(source_row.triangles)*3)
				var collider=ConcavePolygonShape3D.new()
				collider.set_faces(source_faces);collider.backface_collision=true
				var cs=CollisionShape3D.new();cs.name="Source_"+String(source_row.mapId).replace(".","_");cs.shape=collider;b.add_child(cs)
		else:
			var collider=m.mesh.create_trimesh_shape()
			collider.backface_collision=true
			shape(b,collider,Vector3.ZERO)
		# Permanent working shells replace only measured owners,
		# not their neighboring fallback geometry. Facades remain unverified.
		if measured_shells.has(rec[0]):
			assert(not base_sources.has(rec[0]))
			var row=measured_shells[rec[0]]
			assert(row.id in rec[1] and row.status=="MEASURED_ROOF_AND_FOOTPRINT_ONLY_FACADE_PENDING")
			assert(FileAccess.get_sha256("res://world/"+rec[0]+".fm")==row.afterBlockSHA256)
			var a=m.mesh.surface_get_arrays(0)
			var verts:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
			var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
			var retained=PackedVector3Array()
			for i in ix:retained.append(verts[i])
			assert(retained.size()==int(row.retainedTriangles)*3 and assets.inline_key(retained.to_byte_array())=="inline:"+String(row.retainedSHA256))
			add_measured_shell(row)
		# The old HTML replaced the court's visual mass but explicitly used
		# the original cadastral ring for exterior collision. Keep that
		# existing Godot owner, never remove neighboring meshes/collision.
		if rec[0]=="block_12_18" and rec[1]==["BU.29276320"]:
			b.name="SoudLegalBlock"
			var d=JSON.parse_string(FileAccess.get_file_as_string("res://world/html_soud_meta.fm")).objects[0]
			assert(d.owner=="BU.29276320" and d.fallback==rec[0])
			var court=display_mesh(d.id,b,Vector3(d.anchor[0],d.anchor[1],d.anchor[2]))
			court.visibility_range_end=335.;court.visibility_range_end_margin=15.
			assert(court.mesh.get_surface_count()==d.materials.size())
			for i in d.materials.size():
				var prop=d.materials[i]
				var mat=assets.apply_pbr(court.mesh.surface_get_material(i),{"roughness":prop.roughness,"metallic":prop.metallic})
				court.mesh.surface_set_material(i,mat)
			m.hide()

func add_zamecke_retaining_wall():
	var meta=JSON.parse_string(FileAccess.get_file_as_string("res://world/html_zamecke_wall_meta.fm"))
	assert(meta.schema==1 and meta.id=="html_zamecke_wall")
	assert(FileAccess.get_sha256("res://world/html_zamecke_wall.fm")==meta.packedSHA256)
	var b=StaticBody3D.new();b.name="ZameckeRetainingWall"
	add_child(b)
	b.position=Vector3(meta.anchor[0],meta.anchor[1],meta.anchor[2])
	var m=display_mesh(meta.id,b,Vector3.ZERO)
	assert(m.mesh.surface_get_array_index_len(0)/3==int(meta.sourceFaces))
	m.visibility_range_end=300.
	m.visibility_range_end_margin=22.
	var payload=FileAccess.get_file_as_bytes("res://world/html_zamecke_wall_collision.fm")
	assert(assets.inline_key(payload)=="inline:"+String(meta.collisionSHA256))
	var f=payload.to_vector3_array()
	assert(f.size()==int(meta.collisionTriangles)*3)
	var c=ConcavePolygonShape3D.new();c.set_faces(f);c.backface_collision=true
	shape(b,c,Vector3.ZERO)

var bridge_cells={}
var bridge_check=Vector3.ZERO
func add_rubik49_lights():
	var node=Node3D.new();node.name="RubikTunnelLights";add_child(node)
	var dark=StandardMaterial3D.new();dark.albedo_color=Color("34373a");dark.roughness=.85
	var bulb=StandardMaterial3D.new();bulb.albedo_color=Color("f6ddab");bulb.emission_enabled=true;bulb.emission=Color("ffe5b1");bulb.emission_energy_multiplier=1.6
	var case_mesh=BoxMesh.new();case_mesh.size=Vector3(.34,.18,.12);case_mesh.material=dark
	var lens=BoxMesh.new();lens.size=Vector3(.25,.095,.07);lens.material=bulb
	var start=Vector3(518.025,-20.56,303.06);var finish=Vector3(556.355,-20.56,288.065)
	var along=(finish-start).normalized();var side=Vector3(-along.z,0,along.x)
	var anchors={}
	var body=null
	if FileAccess.file_exists("res://tools/rubik66_tunnel_lights.json"):
		var data=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik66_tunnel_lights.json"))
		assert(data.rows.size()==12)
		for r in data.rows:anchors[Vector2i(int(r.side),int(r.index))]=r
		body=StaticBody3D.new();body.name="RubikTunnelFixtureCollision";body.collision_layer=5;node.add_child(body)
	for direction in [-1,1]:
		for i in 6:
			var p=start.lerp(finish,(float(i)+.5)/6.)+side*direction*7.75
			var outward=side*direction
			var key=Vector2i(direction,i)
			if anchors.has(key):
				var r=anchors[key]
				p=Vector3(r.holderPosition[0],r.holderPosition[1],r.holderPosition[2])
				outward=Vector3(r.out[0],r.out[1],r.out[2]).normalized()
			var suffix=str(direction)+"_"+str(i)
			var holder=MeshInstance3D.new();holder.name="TL_Holder_"+suffix;holder.mesh=case_mesh;node.add_child(holder);holder.position=p;holder.look_at(p-outward,Vector3.UP)
			var lamp=MeshInstance3D.new();lamp.name="TL_Lens_"+suffix;lamp.mesh=lens;node.add_child(lamp);lamp.position=p-outward*.095;lamp.rotation=holder.rotation
			if body!=null:
				# Actual visible case and lens boxes, not an invisible protrusion.
				for pair in [[holder,case_mesh.size],[lamp,lens.size]]:
					var solid=BoxShape3D.new();solid.size=pair[1]
					var shape_node=CollisionShape3D.new();shape_node.shape=solid;body.add_child(shape_node)
					shape_node.position=pair[0].position;shape_node.rotation=pair[0].rotation
			# Preserve six shadowless pools. Actual documented lighting power
			# is unknown; visual legibility only, not a measured lux survey.
			if i in [0,2,4]:
				var light=OmniLight3D.new();light.name="TL_Pool_"+suffix;node.add_child(light);light.position=p-outward*.75-Vector3.UP*.18
				light.light_color=Color("ffe6be");light.light_energy=1.25;light.omni_range=12.8;light.omni_attenuation=1.35;light.shadow_enabled=false


func bridges():
	var connection=StaticBody3D.new()
	connection.name="FrydaBridge"
	connection.collision_layer=5
	add_child(connection)
	var sections=preload("res://bridge_sections.gd").new()
	sections.install(self,"fryda_bridge",connection)
	var deck_shape=ConcavePolygonShape3D.new()
	deck_shape.backface_collision=true
	deck_shape.set_faces(FileAccess.get_file_as_bytes("res://world/fryda_bridge_collision.fm").to_vector3_array())
	shape(connection,deck_shape,Vector3.ZERO)
	for cell in JSON.parse_string(FileAccess.get_file_as_string("res://world/rubik_bridge_cells.fm")):
		bridge_cells[Vector2i(cell[0],cell[1])]=true
	var b=StaticBody3D.new()
	b.collision_layer=5
	add_child(b)
	# Three isolated original raised north at-grade approach ribbon
	# components were physically diagnosed inside documented lanes, well
	# outside the M7 slab. Independent underlying terrain support verified.
	var north_repair=FileAccess.file_exists("res://tools/rubik81_north_ground_repair_qa.json")
	if north_repair:
		var repair_info=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik81_north_ground_repair_qa.json"))
		for k in ["deck","outer","girders","paint","traffic"]:
			var row=repair_info.assets[k]
			assert(FileAccess.get_sha256("res://world/"+row.source)==row.sourceSHA256)
			assert(FileAccess.get_sha256("res://world/"+row.output)==row.outputSHA256)
	var deck=display_mesh("rubik81_adjusted_decks" if north_repair else "rubik_adjusted_decks",b,Vector3.ZERO)
	deck.name="rubik_adjusted_decks"
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://bridge.gdshader")
	deck.material_override=mat
	var collision=deck.mesh.create_trimesh_shape()
	collision.backface_collision=true
	shape(b,collision,Vector3.ZERO)
	# Preserve original physics; isolate the exact lower tunnel draw
	# surface so local lamps do not compete with distant bridge lights.
	deck.hide()
	sections.install(self,"rubik81_deck_outer" if north_repair else "rubik54_deck_outer",self,mat)
	var deck_tunnel=display_mesh("rubik54_deck_tunnel",self,Vector3.ZERO);deck_tunnel.material_override=mat
	sections.install(self,"rubik81_adjusted_girders" if north_repair else "rubik_adjusted_girders",self)
	# The precise upper plate exported from the existing HTML source, rather
	# than overlapping interpolated ribbons. Original lower deck remains.
	var plate=StaticBody3D.new();plate.name="RubikLegacyPlate";plate.collision_layer=5;add_child(plate)
	var surface=display_mesh("rubik48_plate",plate,Vector3.ZERO)
	mat.set_shader_parameter("rubik_asphalt",surface.mesh.surface_get_material(0).albedo_texture)
	var markmask=Image.new();assert(markmask.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/rubik50_mark_mask.fm"))==OK)
	mat.set_shader_parameter("rubik_mark_mask",ImageTexture.create_from_image(markmask))
	var exact_shape=surface.mesh.create_trimesh_shape();exact_shape.backface_collision=true;shape(plate,exact_shape,Vector3.ZERO)
	var structure=StaticBody3D.new();structure.name="RubikLegacyStructures";add_child(structure)
	var east_visual=FileAccess.file_exists("res://world/rubik90_east_structures.fm")
	if east_visual:
		var east_visual_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_east_visual_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik50_structures.fm")==east_visual_report.sourceSHA256)
		assert(FileAccess.get_sha256("res://world/rubik90_east_structures.fm")==east_visual_report.outputSHA256)
	var walls=display_mesh("rubik90_east_structures" if east_visual else "rubik50_structures",structure,Vector3.ZERO)
	walls.name="rubik50_structures" # Preserve existing runtime node contract.
	# Grey mineral texture interpreted from the provided street-level reference.
	# Only retaining walls and the underside are changed, not original curbs/rails.
	var concrete_detail=ShaderMaterial.new();concrete_detail.shader=preload("res://rubik49_concrete.gdshader")
	concrete_detail.set_shader_parameter("wall_joint_design",false)
	for index in [0,1]:walls.set_surface_override_material(index,concrete_detail)
	var wall_detail=concrete_detail.duplicate()
	wall_detail.set_shader_parameter("wall_joint_design",true)
	for index in [4,5]:walls.set_surface_override_material(index,wall_detail)
	var dark_soffit=concrete_detail.duplicate();dark_soffit.set_shader_parameter("soffit",true)
	walls.set_surface_override_material(13,dark_soffit)
	var joins=display_mesh("rubik50_portal_joins",structure,Vector3.ZERO);joins.material_override=concrete_detail
	var joins_shape=joins.mesh.create_trimesh_shape();joins_shape.backface_collision=true;shape(structure,joins_shape,Vector3.ZERO)
	var shoulder=display_mesh("rubik50_shoulders",structure,Vector3.ZERO);shoulder.material_override=concrete_detail
	shoulder.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	display_mesh("rubik48_lower_details",self,Vector3.ZERO)
	# Exact original top plus orthophoto-traced paving and road paint.
	# Gap infill is a physical continuation of the upper road; paint is visual only.
	var infill=display_mesh("rubik48_infill",plate,Vector3.ZERO)
	var infill_shape=infill.mesh.create_trimesh_shape();infill_shape.backface_collision=true;shape(plate,infill_shape,Vector3.ZERO)
	var extra=display_mesh("rubik49_extra_top",plate,Vector3.ZERO)
	var extra_shape=extra.mesh.create_trimesh_shape();extra_shape.backface_collision=true;shape(plate,extra_shape,Vector3.ZERO)
	# Exact municipal design slab perimeter and verified pavement support.
	var repair=display_mesh("rubik50_top_repair",plate,Vector3.ZERO)
	var repair_shape=repair.mesh.create_trimesh_shape();repair_shape.backface_collision=true;shape(plate,repair_shape,Vector3.ZERO)
	var continuous=ConcavePolygonShape3D.new();continuous.backface_collision=true
	continuous.set_faces(FileAccess.get_file_as_bytes("res://world/rubik50_safety_floor.fm").to_vector3_array())
	shape(plate,continuous,Vector3.ZERO)
	var side_closure=display_mesh("rubik50_side_closure",structure,Vector3.ZERO);side_closure.material_override=concrete_detail
	var side_shape=side_closure.mesh.create_trimesh_shape();side_shape.backface_collision=true;shape(structure,side_shape,Vector3.ZERO)
	var crossing_repair=FileAccess.file_exists("res://world/rubik90_crossing_surface.fm")
	if crossing_repair:
		var crossing_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_crossing_surface_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik52_surface.fm")==crossing_report.sourceSHA256)
		assert(FileAccess.get_sha256("res://world/rubik90_crossing_surface.fm")==crossing_report.outputSHA256)
	var traced_surface=display_mesh("rubik90_crossing_surface" if crossing_repair else "rubik52_surface",self,Vector3.ZERO)
	traced_surface.name="rubik52_surface"
	traced_surface.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var east_paint=FileAccess.file_exists("res://world/rubik90_east_cad_paint.fm")
	if east_paint:
		var east_paint_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_east_paint_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik81_cad_paint.fm")==east_paint_report.sourceSHA256)
		assert(FileAccess.get_sha256("res://world/rubik90_east_cad_paint.fm")==east_paint_report.outputSHA256)
	var traced_paint=display_mesh("rubik90_east_cad_paint" if east_paint else ("rubik81_cad_paint" if north_repair else "rubik50_cad_paint"),self,Vector3.ZERO);traced_paint.name="rubik50_cad_paint"
	traced_paint.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Exact visible 2024 OSTR69 northern dashes beyond the C401.02 drawing;
	# a separate visual-only mesh, no route or physical terrain modification.
	if FileAccess.file_exists("res://world/rubik84_north_paint.fm"):
		var north_paint_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik84_north_paint_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik81_cad_paint.fm")==north_paint_report.sourceCADSHA256)
		assert(FileAccess.get_sha256("res://world/rubik83_north_transition_mask.fm")==north_paint_report.existingMaterialSHA256)
		assert(FileAccess.get_sha256("res://world/rubik84_north_paint.fm")==north_paint_report.outputSHA256)
		var north_paint=display_mesh("rubik84_north_paint",self,Vector3.ZERO)
		north_paint.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var islands=display_mesh("rubik49_islands",plate,Vector3.ZERO)
	var island_mat=ShaderMaterial.new();island_mat.shader=preload("res://rubik49_island.gdshader")
	islands.set_surface_override_material(0,island_mat)
	var island_shape=islands.mesh.create_trimesh_shape();island_shape.backface_collision=true;shape(plate,island_shape,Vector3.ZERO)
	var tactile=display_mesh("rubik49_tactile",self,Vector3.ZERO)
	var tactile_mat=island_mat.duplicate();tactile_mat.set_shader_parameter("tactile",true);tactile.material_override=tactile_mat
	tactile.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var fascia=display_mesh("rubik48_fascia",self,Vector3.ZERO);fascia.material_override=concrete_detail
	# Actual CAD zebra connections have short continuous curb ramps;
	# the east railway bridge rail begins beyond the approached crossing.
	var curbs=display_mesh("rubik51_curb_ramps",plate,Vector3.ZERO)
	curbs.material_override=island_mat
	var curb_shape=curbs.mesh.create_trimesh_shape();curb_shape.backface_collision=true;shape(plate,curb_shape,Vector3.ZERO)
	var rail=display_mesh("rubik51_guardrail",structure,Vector3.ZERO)
	# Tunnel-mounted luminaires and warm point fill, no shadow-casting light cost.
	add_rubik49_lights()
	var signals=preload("res://rubik49_signals.gd").new();signals.name="RubikSignals";add_child(signals);life.rubik_signal_visual=signals
	var rail_shape=rail.mesh.create_trimesh_shape();rail_shape.backface_collision=true;shape(structure,rail_shape,Vector3.ZERO)
	# User stage88 feedback: only the measured missing southwest railway
	# sidewalk continuation, including the exposed outside edge. Source road,
	# terrain, existing guardrail, rail tracks and traffic remain unchanged.
	if FileAccess.file_exists("res://world/rubik90_south_walk.fm"):
		var walk_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_south_walk_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik90_south_walk.fm")==walk_report.walkSHA256)
		assert(FileAccess.get_sha256("res://world/rubik90_south_walk_edge.fm")==walk_report.edgeSHA256)
		var walk_body=StaticBody3D.new();walk_body.name="RubikSouthWalkContinuation";walk_body.collision_layer=5;add_child(walk_body)
		var walk=display_mesh("rubik90_south_walk",walk_body,Vector3.ZERO)
		var walk_shape=walk.mesh.create_trimesh_shape();walk_shape.backface_collision=true;shape(walk_body,walk_shape,Vector3.ZERO)
		var edge_body=StaticBody3D.new();edge_body.name="RubikSouthWalkOuterEdge";edge_body.collision_layer=5;add_child(edge_body)
		var walk_edge=display_mesh("rubik90_south_walk_edge",edge_body,Vector3.ZERO)
		walk_edge.set_surface_override_material(0,concrete_detail)
		var edge_shape=walk_edge.mesh.create_trimesh_shape();edge_shape.backface_collision=true;shape(edge_body,edge_shape,Vector3.ZERO)
	# Documented west end approach strips; exact visible triangles are also
	# collision, without touching the old cap or currently driven route surfaces.
	if FileAccess.file_exists("res://world/rubik63_west_end_walls.fm"):
		var west_end=StaticBody3D.new();west_end.name="RubikWestEndTransitions";west_end.collision_layer=5;add_child(west_end)
		var end_mesh=display_mesh("rubik63_west_end_walls",west_end,Vector3.ZERO)
		end_mesh.material_override=wall_detail
		var end_data=FileAccess.get_file_as_bytes("res://world/rubik63_west_end_wall_collision.fm")
		var end_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik63_west_end_wall_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik63_west_end_wall_collision.fm")==end_report.collisionSHA256)
		var end_shape=ConcavePolygonShape3D.new();end_shape.set_faces(end_data.to_vector3_array());end_shape.backface_collision=true;shape(west_end,end_shape,Vector3.ZERO)
	# Local 160mm-radius coping correction under exact SO401 root59.
	# Original solid wall/rail shapes remain byte-identical.
	if FileAccess.file_exists("res://world/rubik65_root59_coping.fm"):
		var base59=StaticBody3D.new();base59.name="RubikSO401Coping59";base59.collision_layer=5;add_child(base59)
		var mesh59=display_mesh("rubik65_root59_coping",base59,Vector3.ZERO);mesh59.material_override=wall_detail
		var bytes59=FileAccess.get_file_as_bytes("res://world/rubik65_root59_coping_collision.fm")
		var report59=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik65_root59_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik65_root59_coping_collision.fm")==report59.newPatchCollisionSHA256)
		assert(FileAccess.get_sha256("res://world/rubik50_structure_collision.fm")==report59.collisionUnchangedSHA256)
		var shape59=ConcavePolygonShape3D.new();shape59.set_faces(bytes59.to_vector3_array());shape59.backface_collision=true;shape(base59,shape59,Vector3.ZERO)
	# Documented west end rail continuation, paired visible steel geometry and
	# collision. Existing original rail segments and road surfaces untouched.
	if FileAccess.file_exists("res://world/rubik67_west_rails.fm"):
		var west_rail=StaticBody3D.new();west_rail.name="RubikWestEndRails";west_rail.collision_layer=5;add_child(west_rail)
		display_mesh("rubik67_west_rails",west_rail,Vector3.ZERO)
		var rail_data=FileAccess.get_file_as_bytes("res://world/rubik67_west_rail_collision.fm")
		var rail_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik67_west_rail_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik67_west_rail_collision.fm")==rail_report.collisionSHA256)
		var west_rail_shape=ConcavePolygonShape3D.new();west_rail_shape.set_faces(rail_data.to_vector3_array());west_rail_shape.backface_collision=true;shape(west_rail,west_rail_shape,Vector3.ZERO)
	# Current measured gap between west R2 coping and supported ramp surface.
	# Only paired visible asphalt and exact collision; no new traffic lane.
	if FileAccess.file_exists("res://world/rubik68_west_shoulder.fm"):
		var shoulder68=StaticBody3D.new();shoulder68.name="RubikWestShoulderSupport";shoulder68.collision_layer=5;add_child(shoulder68)
		display_mesh("rubik68_west_shoulder",shoulder68,Vector3.ZERO)
		var data68=FileAccess.get_file_as_bytes("res://world/rubik68_west_shoulder_collision.fm")
		var report68=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik68_west_shoulder_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik68_west_shoulder_collision.fm")==report68.collisionSHA256)
		var col68=ConcavePolygonShape3D.new();col68.set_faces(data68.to_vector3_array());col68.backface_collision=true;shape(shoulder68,col68,Vector3.ZERO)
	# Original visible coping triangles which had no coincident physical support.
	# Install only source-verified candidates; no extra visual geometry and no held faces.
	if FileAccess.file_exists("res://tools/rubik70_original_support_qa.json"):
		var support_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik70_original_support_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik50_structures.fm")==support_report.structuresSHA256)
		for row in support_report.surfaces:
			var fname="res://world/rubik70_original_support_%d.fm"%int(row.surface)
			if not FileAccess.file_exists(fname):continue
			assert(FileAccess.get_sha256(fname)==row.collisionSHA256)
			var original_support=StaticBody3D.new();original_support.name="RubikOriginalSupport%d"%int(row.surface);original_support.collision_layer=5;add_child(original_support)
			var exact_faces=FileAccess.get_file_as_bytes(fname).to_vector3_array()
			assert(exact_faces.size()==int(row.triangleCount)*3)
			var original_shape=ConcavePolygonShape3D.new();original_shape.set_faces(exact_faces);original_shape.backface_collision=true;shape(original_support,original_shape,Vector3.ZERO)
	# Remaining original S10 areas near a route are released only after the
	# actual neighboring road-plane checks; keep three conflicting S8 faces held.
	if FileAccess.file_exists("res://world/rubik71_held_asphalt_support.fm"):
		var held_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik71_held_support_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik50_structures.fm")==held_report.structuresSHA256)
		assert(FileAccess.get_sha256("res://world/rubik71_held_asphalt_support.fm")==held_report.collisionSHA256)
		var held_body=StaticBody3D.new();held_body.name="RubikHeldAsphaltSupport";held_body.collision_layer=5;add_child(held_body)
		var held_faces=FileAccess.get_file_as_bytes("res://world/rubik71_held_asphalt_support.fm").to_vector3_array()
		assert(held_faces.size()==int(held_report.triangleCount)*3)
		var held_shape=ConcavePolygonShape3D.new();held_shape.set_faces(held_faces);held_shape.backface_collision=true;shape(held_body,held_shape,Vector3.ZERO)
	# Exact visible lower-side concrete strip. Only independently supported
	# candidates, preserve all original visual geometry and held road conflicts.
	if FileAccess.file_exists("res://world/rubik72_lower_shoulder_collision.fm"):
		var lower_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik72_lower_shoulder_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik50_shoulders.fm")==lower_report.shouldersSHA256)
		assert(FileAccess.get_sha256("res://world/rubik72_lower_shoulder_collision.fm")==lower_report.collisionSHA256)
		var lower_body=StaticBody3D.new();lower_body.name="RubikLowerShoulderSupport";lower_body.collision_layer=5;add_child(lower_body)
		var lower_faces=FileAccess.get_file_as_bytes("res://world/rubik72_lower_shoulder_collision.fm").to_vector3_array()
		assert(lower_faces.size()==int(lower_report.triangleCount)*3)
		var lower_shape=ConcavePolygonShape3D.new();lower_shape.set_faces(lower_faces);lower_shape.backface_collision=true;shape(lower_body,lower_shape,Vector3.ZERO)
	# Exact visible shoulder portions safely clipped outside continuous
	# same-level vehicle and pedestrian swept corridors, without new visuals.
	if FileAccess.file_exists("res://world/rubik73_lower_shoulder_clipped.fm"):
		var clip_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik73_lower_shoulder_clipped_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik50_shoulders.fm")==clip_report.shouldersSHA256)
		assert(FileAccess.get_sha256("res://world/rubik73_lower_shoulder_clipped.fm")==clip_report.collisionSHA256)
		var clip_body=StaticBody3D.new();clip_body.name="RubikLowerClippedSupport";clip_body.collision_layer=5;add_child(clip_body)
		var clip_faces=FileAccess.get_file_as_bytes("res://world/rubik73_lower_shoulder_clipped.fm").to_vector3_array()
		assert(clip_faces.size()==int(clip_report.triangleCount)*3)
		var clip_shape=ConcavePolygonShape3D.new();clip_shape.set_faces(clip_faces);clip_shape.backface_collision=true;shape(clip_body,clip_shape,Vector3.ZERO)
	# User-reported narrow upper ramp drop: only adjacent measured gap
	# intervals between the existing shoulder and the supported road.
	# Existing visible and physical surfaces remain unchanged.
	if FileAccess.file_exists("res://world/rubik90_inner_gap.fm"):
		var gap_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_inner_gap_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik90_inner_gap.fm")==gap_report.visualSHA256)
		assert(FileAccess.get_sha256("res://world/rubik90_inner_gap_collision.fm")==gap_report.collisionSHA256)
		var gap_body=StaticBody3D.new();gap_body.name="RubikUpperInnerGapSupport";gap_body.collision_layer=5;add_child(gap_body)
		display_mesh("rubik90_inner_gap",gap_body,Vector3.ZERO)
		var gap_faces=FileAccess.get_file_as_bytes("res://world/rubik90_inner_gap_collision.fm").to_vector3_array()
		assert(gap_faces.size()==int(gap_report.newCollisionTriangles)*3)
		var gap_shape=ConcavePolygonShape3D.new();gap_shape.set_faces(gap_faces);gap_shape.backface_collision=true;shape(gap_body,gap_shape,Vector3.ZERO)
		if FileAccess.file_exists("res://world/rubik90_inner_gap_weld.fm"):
			var weld_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_inner_gap_weld_qa.json"))
			assert(FileAccess.get_sha256("res://world/rubik90_inner_gap_collision.fm")==weld_report.sourceCollisionSHA256)
			assert(FileAccess.get_sha256("res://world/rubik90_inner_gap_weld.fm")==weld_report.weldSHA256)
			var weld_faces=FileAccess.get_file_as_bytes("res://world/rubik90_inner_gap_weld.fm").to_vector3_array()
			assert(weld_faces.size()==int(weld_report.collisionTriangles)*3)
			var weld_shape=ConcavePolygonShape3D.new();weld_shape.set_faces(weld_faces);weld_shape.backface_collision=true;shape(gap_body,weld_shape,Vector3.ZERO)
	# Local east approach: actual 5cm ray-verified missing upper floor.
	if FileAccess.file_exists("res://world/rubik90_east_gap.fm"):
		var east_report=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_east_gap_qa.json"))
		assert(FileAccess.get_sha256("res://world/rubik90_east_gap.fm")==east_report.visualSHA256)
		assert(FileAccess.get_sha256("res://world/rubik90_east_gap_collision.fm")==east_report.collisionSHA256)
		var east=StaticBody3D.new();east.name="RubikEastTransitionSupport";east.collision_layer=5;add_child(east)
		display_mesh("rubik90_east_gap",east,Vector3.ZERO)
		var east_faces=FileAccess.get_file_as_bytes("res://world/rubik90_east_gap_collision.fm").to_vector3_array()
		assert(east_faces.size()==int(east_report.newCollisionTriangles)*3)
		var east_shape=ConcavePolygonShape3D.new();east_shape.backface_collision=true;east_shape.set_faces(east_faces);shape(east,east_shape,Vector3.ZERO)
		if FileAccess.file_exists("res://world/rubik90_east_weld.fm"):
			var weld=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_east_weld_qa.json"))
			assert(FileAccess.get_sha256("res://world/rubik90_east_weld.fm")==weld.visualSHA256)
			assert(FileAccess.get_sha256("res://world/rubik90_east_weld_collision.fm")==weld.collisionSHA256)
			display_mesh("rubik90_east_weld",east,Vector3.ZERO)
			var weld_faces=FileAccess.get_file_as_bytes("res://world/rubik90_east_weld_collision.fm").to_vector3_array()
			assert(weld_faces.size()==int(weld.newCollisionTriangles)*3)
			var east_weld=ConcavePolygonShape3D.new();east_weld.backface_collision=true;east_weld.set_faces(weld_faces);shape(east,east_weld,Vector3.ZERO)
			if FileAccess.file_exists("res://world/rubik90_east_pinholes.fm"):
				var pin=JSON.parse_string(FileAccess.get_file_as_string("res://tools/rubik90_east_pinholes_qa.json"))
				assert(FileAccess.get_sha256("res://world/rubik90_east_gap_collision.fm")==pin.sourceGapSHA256)
				assert(FileAccess.get_sha256("res://world/rubik90_east_weld_collision.fm")==pin.sourceWeldSHA256)
				assert(FileAccess.get_sha256("res://world/rubik90_east_pinholes.fm")==pin.collarSHA256)
				var pin_faces=FileAccess.get_file_as_bytes("res://world/rubik90_east_pinholes.fm").to_vector3_array()
				assert(pin_faces.size()==int(pin.collisionTriangles)*3)
				var pin_shape=ConcavePolygonShape3D.new();pin_shape.backface_collision=true;pin_shape.set_faces(pin_faces);shape(east,pin_shape,Vector3.ZERO)
	var wall_faces=FileAccess.get_file_as_bytes("res://world/rubik50_structure_collision.fm").to_vector3_array()
	assert(wall_faces.size()>0 and wall_faces.size()%3==0)
	var wall_collision=ConcavePolygonShape3D.new();wall_collision.backface_collision=true;wall_collision.set_faces(wall_faces);shape(structure,wall_collision,Vector3.ZERO)
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/rubik_piers.fm"))
	bridge_check=Vector3(data[0][0],data[0][1],data[0][2])
	var concrete=StandardMaterial3D.new()
	concrete.albedo_color=Color("908c80")
	var post=CylinderMesh.new()
	post.top_radius=.93
	post.bottom_radius=1.0
	post.height=1.
	post.radial_segments=12
	post.material=concrete
	for row in data[1]:
		var pier=MeshInstance3D.new()
		pier.mesh=post
		add_child(pier)
		pier.position=Vector3(row[0],row[1]-row[3]*.5,row[2])
		pier.scale.y=row[3]
		obstacle(Vector3(row[0],0,row[2]),1.)

# Source HTML exterior: monumental portal, statues, sign, flags, roof and
# sidewalk mosaic. No replacement of the existing city building.
func magistrat_exterior():
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/magistrat_html_meta.fm"))
	assert(data.schema==1)
	var display=display_mesh("magistrat_html_overlay",self,Vector3.ZERO)
	display.visibility_range_end=160.
	display.visibility_range_end_margin=15.
	assert(display.mesh.get_surface_count()==data.materials.size())
	for i in data.materials.size():
		var p=data.materials[i]
		if p.transparent:
			display.mesh.surface_set_material(i,assets.apply_alpha(display.mesh.surface_get_material(i),{"mode":"BLEND","opacity":p.opacity,"textured":p.textured}))
	var steps=StaticBody3D.new();steps.name="MagistratExteriorSteps";add_child(steps)
	var step_faces=FileAccess.get_file_as_bytes("res://world/magistrat_steps_collision.fm").to_vector3_array()
	var stair=ConcavePolygonShape3D.new();stair.backface_collision=true;stair.set_faces(step_faces);shape(steps,stair,Vector3.ZERO)

# Direct legacy HTML public façade additions. Existing map-owned block
# collision is unchanged; these are the original cosmetic facade details.
func csob_exteriors():
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://world/html_csob_meta.fm"))
	assert(data.schema==1 and data.objects.size()==2)
	for obj in data.objects:
		var loc=Vector3(obj.anchor[0],obj.anchor[1],obj.anchor[2])
		var display=display_mesh(obj.id,self,loc)
		display.visibility_range_end=140.
		display.visibility_range_end_margin=15.
		assert(display.mesh.get_surface_count()==obj.materials.size())
		for i in obj.materials.size():
			var m=obj.materials[i]
			var mat=assets.apply_pbr(display.mesh.surface_get_material(i),{"roughness":m.roughness,"metallic":m.metallic})
			if m.transparent:mat=assets.apply_alpha(mat,{"mode":"BLEND","opacity":m.opacity,"textured":m.textured})
			display.mesh.surface_set_material(i,mat)

func bridge_at(point):
	var ray=PhysicsRayQueryParameters3D.create(point+Vector3.UP*.66,point-Vector3.UP*1.35,4)
	ray.hit_back_faces=true
	return get_world_3d().direct_space_state.intersect_ray(ray)

func _ready():
	get_viewport().use_occlusion_culling=true
	var start=Time.get_ticks_msec()
	add_child(camera)
	camera.fov=65
	camera.far=420
	lighting()
	add_child(region)
	heights=region.initialize(assets)
	add_child(east)
	east.initialize(assets,region,block_material)
	add_child(ground_tiles)
	ground_tiles.core=heights
	ground_tiles.outer=east.samples
	add_child(mistek_square)
	if mistek_square.initialize(self):
		district.mistek_center_available=true
		district.mistek_square_start=mistek_square.pedestrian_start
		district.mistek_square_polygon=mistek_square.polygon
	else:push_warning("Mistek square study rejected; original terrain retained")
	# All extension checks use the same immutable owner list for this scene.
	var base_building_owners=south_buildings.existing_owners()
	south_ready=register_patch("south",south,"res://world/patches/south14","north")
	if south_ready:
		add_child(south_buildings)
		south_buildings_ready=south_buildings.initialize("res://world/patches/south14/buildings",south,block_material,{},base_building_owners)
		district.south_available=south_buildings_ready
		if not south_buildings_ready:
			push_warning("South building source rejected; extension disabled until restart")
			disable_patch("south")
	else:push_warning("South extension unavailable; retaining previous city bounds")
	west_ready=register_patch("west",west,"res://world/patches/west14","east")
	if west_ready:
		add_child(west_buildings)
		west_buildings_ready=west_buildings.initialize("res://world/patches/west14/buildings",west,block_material,south_buildings.records,base_building_owners)
		district.west_available=west_buildings_ready
		if not west_buildings_ready:
			push_warning("West building source rejected; extension disabled until restart")
			disable_patch("west")
	else:push_warning("West extension unavailable; retaining previous city bounds")
	westnorth_ready=register_patch("westnorth",westnorth,"res://world/patches/westnorth14","east")
	if westnorth_ready:
		add_child(westnorth_buildings)
		var owners=south_buildings.records.duplicate()
		owners.merge(west_buildings.records)
		westnorth_buildings_ready=westnorth_buildings.initialize("res://world/patches/westnorth14/buildings",westnorth,block_material,owners,base_building_owners)
		district.westnorth_available=westnorth_buildings_ready
		if not westnorth_buildings_ready:
			push_warning("Westnorth building source rejected; extension disabled until restart")
			disable_patch("westnorth")
	else:push_warning("Westnorth extension unavailable; retaining previous city bounds")
	riviera_ready=register_patch("riviera",riviera,"res://world/patches/riviera14","north")
	if riviera_ready:
		add_child(riviera_buildings)
		var owners=south_buildings.records.duplicate()
		owners.merge(west_buildings.records)
		owners.merge(westnorth_buildings.records)
		riviera_buildings_ready=riviera_buildings.initialize("res://world/patches/riviera14/buildings",riviera,block_material,owners,base_building_owners)
		district.riviera_available=riviera_buildings_ready
		if not riviera_buildings_ready:
			push_warning("Riviera building source rejected; extension disabled until restart")
			disable_patch("riviera")
	else:push_warning("Riviera extension unavailable; retaining previous city bounds")
	reast_ready=register_patch("reast",reast,"res://world/patches/rivieraeast14","north")
	if reast_ready:
		add_child(reast_buildings)
		var owners=south_buildings.records.duplicate()
		owners.merge(west_buildings.records)
		owners.merge(westnorth_buildings.records)
		owners.merge(riviera_buildings.records)
		reast_buildings_ready=reast_buildings.initialize("res://world/patches/rivieraeast14/buildings",reast,block_material,owners,base_building_owners)
		district.reast_available=reast_buildings_ready
		if not reast_buildings_ready:
			push_warning("Riviera east buildings rejected; extension disabled until restart")
			disable_patch("reast")
	else:push_warning("Riviera east extension unavailable; retaining previous city bounds")
	scentral_ready=register_patch("scentral",scentral,"res://world/patches/southcentral14","north")
	if scentral_ready:
		add_child(scentral_buildings)
		var owners=south_buildings.records.duplicate()
		owners.merge(west_buildings.records)
		owners.merge(westnorth_buildings.records)
		owners.merge(riviera_buildings.records)
		owners.merge(reast_buildings.records)
		scentral_buildings_ready=scentral_buildings.initialize("res://world/patches/southcentral14/buildings",scentral,block_material,owners,base_building_owners)
		district.scentral_available=scentral_buildings_ready
		if not scentral_buildings_ready:
			push_warning("South-central buildings rejected; extension disabled until restart")
			disable_patch("scentral")
	else:push_warning("South-central extension unavailable; retaining previous city bounds")
	southgap_ready=register_patch("southgap",southgap,"res://world/patches/southgap14","north")
	if southgap_ready:
		add_child(southgap_buildings)
		var owners=south_buildings.records.duplicate()
		owners.merge(west_buildings.records)
		owners.merge(westnorth_buildings.records)
		owners.merge(riviera_buildings.records)
		owners.merge(reast_buildings.records)
		owners.merge(scentral_buildings.records)
		southgap_buildings_ready=southgap_buildings.initialize("res://world/patches/southgap14/buildings",southgap,block_material,owners,base_building_owners)
		district.southgap_available=southgap_buildings_ready
		if not southgap_buildings_ready:
			push_warning("South-gap buildings rejected; extension disabled until restart")
			disable_patch("southgap")
	else:push_warning("South-gap extension unavailable; retaining previous city bounds")
	wupper_ready=register_patch("wupper",wupper,"res://world/patches/westupper14","east")
	if wupper_ready:
		add_child(wupper_buildings)
		var owners=south_buildings.records.duplicate()
		for b in [west_buildings,westnorth_buildings,riviera_buildings,reast_buildings,scentral_buildings,southgap_buildings]:owners.merge(b.records)
		wupper_buildings_ready=wupper_buildings.initialize("res://world/patches/westupper14/buildings",wupper,block_material,owners,base_building_owners)
		district.wupper_available=wupper_buildings_ready
		if not wupper_buildings_ready:
			push_warning("West upper buildings rejected; extension disabled until restart")
			disable_patch("wupper")
	else:push_warning("West upper extension unavailable; retaining previous city bounds")
	whigh_ready=register_patch("whigh",whigh,"res://world/patches/westhigh14","east")
	if whigh_ready:
		add_child(whigh_buildings)
		var owners=south_buildings.records.duplicate()
		for b in [west_buildings,westnorth_buildings,riviera_buildings,reast_buildings,scentral_buildings,southgap_buildings,wupper_buildings]:owners.merge(b.records)
		whigh_buildings_ready=whigh_buildings.initialize("res://world/patches/westhigh14/buildings",whigh,block_material,owners,base_building_owners)
		district.whigh_available=whigh_buildings_ready
		if not whigh_buildings_ready:
			push_warning("West high buildings rejected; extension disabled until restart")
			disable_patch("whigh")
	else:push_warning("West high extension unavailable; retaining previous city bounds")
	wtop_ready=register_patch("wtop",wtop,"res://world/patches/westtop14","east")
	if wtop_ready:
		add_child(wtop_buildings)
		var owners=south_buildings.records.duplicate()
		for b in [west_buildings,westnorth_buildings,riviera_buildings,reast_buildings,scentral_buildings,southgap_buildings,wupper_buildings,whigh_buildings]:owners.merge(b.records)
		wtop_buildings_ready=wtop_buildings.initialize("res://world/patches/westtop14/buildings",wtop,block_material,owners,base_building_owners)
		district.wtop_available=wtop_buildings_ready
		if not wtop_buildings_ready:
			push_warning("West top buildings rejected; extension disabled until restart")
			disable_patch("wtop")
	else:push_warning("West top extension unavailable; retaining previous city bounds")
	dobraeast_ready=register_patch("dobraeast",dobraeast,"res://world/patches/dobraeast14","west")
	if dobraeast_ready:
		add_child(dobraeast_buildings)
		var owners=south_buildings.records.duplicate()
		for b in [west_buildings,westnorth_buildings,riviera_buildings,reast_buildings,scentral_buildings,southgap_buildings,wupper_buildings,whigh_buildings,wtop_buildings]:owners.merge(b.records)
		dobraeast_buildings_ready=dobraeast_buildings.initialize("res://world/patches/dobraeast14/buildings",dobraeast,block_material,owners,base_building_owners)
		district.dobraeast_available=dobraeast_buildings_ready
		if not dobraeast_buildings_ready:
			push_warning("Dobra east buildings rejected; extension disabled until restart")
			disable_patch("dobraeast")
	else:push_warning("Dobra east extension unavailable; retaining previous city bounds")
	dobranorth_ready=register_patch("dobranorth",dobranorth,"res://world/patches/dobranorth14","west")
	if dobranorth_ready:
		add_child(dobranorth_buildings)
		var owners=south_buildings.records.duplicate()
		for b in [west_buildings,westnorth_buildings,riviera_buildings,reast_buildings,scentral_buildings,southgap_buildings,wupper_buildings,whigh_buildings,wtop_buildings,dobraeast_buildings]:owners.merge(b.records)
		dobranorth_buildings_ready=dobranorth_buildings.initialize("res://world/patches/dobranorth14/buildings",dobranorth,block_material,owners,base_building_owners)
		district.dobranorth_available=dobranorth_buildings_ready
		if not dobranorth_buildings_ready:
			push_warning("Dobra north buildings rejected; extension disabled until restart")
			disable_patch("dobranorth")
	else:push_warning("Dobra north extension unavailable; retaining previous city bounds")
	add_child(terrain)
	terrain.streets=region.streets
	terrain.initialize(START)
	district.atlas=east.overview
	add_child(life)
	life.initialize()
	if south_ready and south_buildings_ready:
		if south_population.initialize("res://world/patches/south14/life",south):
			life.extend_population(south_population)
		else:push_warning("South population data rejected; retaining validated terrain and buildings")
	if west_ready and west_buildings_ready:
		if west_population.initialize("res://world/patches/west14/life",west):
			life.extend_population(west_population,"west")
		else:push_warning("West population data rejected; retaining validated terrain and buildings")
	if westnorth_ready and westnorth_buildings_ready and west_ready and west_population.ready:
		if westnorth_population.initialize("res://world/patches/westnorth14/life",westnorth,[west]):
			life.extend_population(westnorth_population,"westnorth")
		else:push_warning("Westnorth population data rejected; retaining validated terrain and buildings")
	if riviera_ready and riviera_buildings_ready:
		if riviera_population.initialize("res://world/patches/riviera14/life",riviera):
			life.extend_population(riviera_population,"riviera")
		else:push_warning("Riviera population data rejected; retaining validated terrain and buildings")
	if reast_ready and reast_buildings_ready and riviera_ready and riviera_population.ready:
		if reast_population.initialize("res://world/patches/rivieraeast14/life",reast,[riviera]):
			life.extend_population(reast_population,"reast")
		else:push_warning("Riviera east population rejected; retaining validated terrain and buildings")
	if scentral_ready and scentral_buildings_ready:
		if scentral_population.initialize("res://world/patches/southcentral14/life",scentral):
			life.extend_population(scentral_population,"scentral")
		else:push_warning("South-central population rejected; retaining validated terrain and buildings")
	if southgap_ready and southgap_buildings_ready:
		if southgap_population.initialize("res://world/patches/southgap14/life",southgap):
			life.extend_population(southgap_population,"southgap")
		else:push_warning("South-gap population rejected; retaining validated terrain and buildings")
	if wupper_ready and wupper_buildings_ready:
		if wupper_population.initialize("res://world/patches/westupper14/life",wupper):
			life.extend_population(wupper_population,"wupper")
		else:push_warning("West upper population rejected; retaining validated terrain and buildings")
	if whigh_ready and whigh_buildings_ready:
		if whigh_population.initialize("res://world/patches/westhigh14/life",whigh):
			life.extend_population(whigh_population,"whigh")
		else:push_warning("West high population rejected; retaining validated terrain and buildings")
	if wtop_ready and wtop_buildings_ready:
		if wtop_population.initialize("res://world/patches/westtop14/life",wtop):
			life.extend_population(wtop_population,"wtop")
		else:push_warning("West top population rejected; retaining validated terrain and buildings")
	if dobraeast_ready and dobraeast_buildings_ready:
		if dobraeast_population.initialize("res://world/patches/dobraeast14/life",dobraeast):
			life.extend_population(dobraeast_population,"dobraeast")
		else:push_warning("Dobra east population rejected; retaining validated terrain and buildings")
	if dobranorth_ready and dobranorth_buildings_ready:
		if dobranorth_population.initialize("res://world/patches/dobranorth14/life",dobranorth):
			life.extend_population(dobranorth_population,"dobranorth")
		else:push_warning("Dobra north population rejected; retaining validated terrain and buildings")
	add_child(riviera_rail)
	if riviera_ready and riviera_buildings_ready and riviera_population.ready:
		if riviera_rail.initialize(self):district.rail_studies=riviera_rail.spans.duplicate()
		else:push_warning("Riviera rail study rejected; service unchanged")
	add_child(train)
	train.initialize(assets,self)
	add_child(bus_pilot)
	if bus_pilot.initialize(self):
		district.bus_pilot_available=true
		district.bus_pilot_start=bus_pilot.point(0.)
		district.bus_pilot_route=bus_pilot.preview_points("309")
		district.bus_return_available=bus_pilot.route_options.has("310")
		if district.bus_return_available:
			district.bus_return_route=bus_pilot.preview_points("310")
			district.bus_return_start=district.bus_return_route[0]
		district.bus_extra_available=bus_pilot.route_options.has(bus_pilot.EXTRA_KEY)
		if district.bus_extra_available:
			district.bus_extra_route=bus_pilot.preview_points(bus_pilot.EXTRA_KEY)
			district.bus_extra_start=district.bus_extra_route[0]
	for i in range(0,train.route.size(),20):
		district.rail_world.append(train.route[i])
	houses=JSON.parse_string(FileAccess.get_file_as_string("res://world/houses.fm"))
	houses.append_array(JSON.parse_string(FileAccess.get_file_as_string("res://world/neighborhood.fm")))
	for group in atomic_model_groups:
		for id in group:
			assert(not group_by_house.has(id))
			group_by_house[id]=group
	house_index.build(houses)
	for row in houses:
		by_id[row[0]]=row
		if pinned(row) or row[1].begins_with("Zámecké nám.") or location(row).distance_to(START)<88:
			attach_house(row,decode_house(row))
	city_sites.install(self)
	add_child(station_entrance)
	prioritize(START)
	district_blocks()
	bridges()
	magistrat_exterior()
	for site in ["polarka","fryda","autobus","nadrazi","vypravna","mcd","skola","penny","kb","albert","billa","richtr","kovarna","adria"]:
		var facade=display_mesh("site_"+site,self,Vector3.ZERO)
		facade.visibility_range_end=355. if site in ["polarka","fryda","richtr","kovarna","kb","mcd","nadrazi"] else 175.
		facade.visibility_range_end_margin=15.
	for site in ["eurobit","shell","mol","capka","parada"]:
		var id="site_"+site
		var exterior=display_mesh(id,self,Vector3.ZERO)
		exterior.visibility_range_end=335.
		exterior.visibility_range_end_margin=22.
		if site!="capka":
			var station=StaticBody3D.new()
			station.name=id+"_body"
			add_child(station)
			var geometry=ConcavePolygonShape3D.new()
			geometry.backface_collision=true
			geometry.set_faces(FileAccess.get_file_as_bytes("res://world/"+id+"_collision.fm").to_vector3_array())
			shape(station,geometry,Vector3.ZERO)
	obstacle(Vector3(147.7,0,487.7),.22)
	obstacle(Vector3(473.26,0,842.42),.15)
	obstacle(Vector3(470.11,0,837.55),.15)
	csob_exteriors()
	var rail_mat=ShaderMaterial.new()
	rail_mat.shader=preload("res://rails.gdshader")
	for id in JSON.parse_string(FileAccess.get_file_as_string("res://world/track.fm"))+JSON.parse_string(FileAccess.get_file_as_string("res://world/line.fm")):
		var track=display_mesh(id,self,Vector3.ZERO)
		track.material_override=rail_mat
		track.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		track.visibility_range_end=215
	display_mesh("props",self,Vector3.ZERO)
	add_zamecke_retaining_wall()
	add_child(pustky)
	assert(pustky.initialize(assets),"Na Pustkach source rejected")
	add_child(cycle)
	add_child(streetlights)
	streetlights.initialize(self)
	for position in mistek_square.heritage_lamps:streetlights.register_heritage(position)
	nature()
	streetlights.setup_halos(cycle.lamps)
	add_child(car)
	car.collision_mask=3
	add_child(player)
	# Keep the full 1.82 x 4.52 m upper collision envelope, but bevel
	# the lower shell. The old square lower corners can hit the inner
	# edges of sloped HeightMap triangles before the support sphere.
	var shell=ConvexPolygonShape3D.new()
	var hull=PackedVector3Array()
	for ring in [[.355,.58,1.45],[.57,.91,2.26],[1.405,.91,2.26]]:
		for x in [-ring[1],ring[1]]:
			for z in [-ring[2],ring[2]]:
				hull.append(Vector3(x,ring[0],z))
	shell.points=hull
	shape(car,shell,Vector3.ZERO)
	var support=SphereShape3D.new()
	support.radius=.65
	shape(car,support,Vector3.UP*.65)
	for c in car.get_children():
		if c is CollisionShape3D:car_shapes.append(c)
	car.safe_margin=.004
	chassis=display_mesh("car",car,Vector3.ZERO)
	# Surface order in octavia_estate.js, then the interior liner.
	var finishes=[[.65,.06],[.24,.42],[.28,.76],[.105,.18],[.19,.25],[.24,.13],[.93,0.]]
	for i in finishes.size():
		var mat=assets.solid.duplicate()
		mat.roughness=finishes[i][0]
		mat.metallic=finishes[i][1]
		if i==1:
			mat.clearcoat_enabled=true
			mat.clearcoat=.67
			mat.clearcoat_roughness=.18
		chassis.set_surface_override_material(i,mat)
	for i in 4:
		var axle=Vector3(-.779 if i<2 else .779,.317,-1.343 if i%2==0 else 1.343)
		wheels.append(display_mesh("wheel"+str(i),car,axle))
	var capsule=CapsuleShape3D.new()
	capsule.height=1.78
	capsule.radius=.32
	shape(player,capsule,Vector3.UP*.89)
	player.add_child(avatar)
	prepare_avatar()
	cycle.landmark_windows=city_sites.windows
	cycle.blocks=block_material
	var fountains=preload("res://square_water.gd").new()
	fountains.install(self)
	cycle.water_surfaces=fountains.surfaces
	if mistek_square.valid:
		cycle.stone_surfaces=[mistek_square.surface.material_override,mistek_square.arcades.material_override]
	cycle.initialize(camera,sun,assets.plaster,car,chassis)
	garage.initialize(self)
	car.add_child(motorcycle)
	if not motorcycle.initialize(assets,car):push_warning("Original motorcycle source unavailable")
	add_child(drift)
	drift.initialize(self)
	garage.connect_lods(self)
	for body in [car,player]:
		body.floor_snap_length=.45
		body.floor_constant_speed=true
	add_child(city_sound)
	city_sound.initialize()
	tasks.configure("" if test or shots or DisplayServer.get_name()=="headless" else tasks.SAVE_PATH)
	road_task.initialize()
	walk_task.initialize()
	add_child(walk_marker)
	walk_marker.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	walk_marker.font_size=42
	walk_marker.pixel_size=.018
	walk_marker.outline_size=8
	walk_marker.modulate=Color("d9efa5")
	walk_marker.visibility_range_end=85.
	walk_marker.hide()
	reset()
	interface()
	preferences.configure("" if test or shots or DisplayServer.get_name()=="headless" else preferences.PATH)
	preferences.apply(self)
	frame_monitor.configure(not test and not shots and DisplayServer.get_name()!="headless")
	if not test and not shots: Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	print("CITY READY ",resident.size()," houses in ",Time.get_ticks_msec()-start," ms")
	busy=false
	if test or shots: verify()

# The captured poses use a single topology, so only positions and normals
# change. Keep one material, UV buffer and index buffer for the entire cycle.
func prepare_avatar():
	var base=assets.mesh("walk0")
	var arrays=base.surface_get_arrays(0)
	var poses=[]
	var mesh=ArrayMesh.new()
	mesh.blend_shape_mode=Mesh.BLEND_SHAPE_MODE_NORMALIZED
	for i in 13:
		var frame=assets.mesh("walk"+str(i+1)).surface_get_arrays(0)
		assert(frame[Mesh.ARRAY_INDEX]==arrays[Mesh.ARRAY_INDEX])
		var pose=[]
		pose.resize(Mesh.ARRAY_MAX)
		pose[Mesh.ARRAY_VERTEX]=frame[Mesh.ARRAY_VERTEX]
		pose[Mesh.ARRAY_NORMAL]=frame[Mesh.ARRAY_NORMAL]
		mesh.add_blend_shape("step"+str(i))
		poses.append(pose)
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,poses)
	mesh.surface_set_material(0,base.surface_get_material(0))
	avatar.mesh=mesh

func animate_walk(dt,moving,run):
	if not moving and walk_weight==0.:return
	walk_weight=move_toward(walk_weight,1. if moving else 0.,dt*7.)
	if moving:stride=fmod(stride+dt*(18 if run else 11),13.)
	var current=int(stride)
	var fraction=stride-current
	for i in 13:
		var weight=0.
		if i==current:weight=1.-fraction
		elif i==(current+1)%13:weight=fraction
		avatar.set_blend_shape_value(i,weight*walk_weight)

func interface():
	var layer=CanvasLayer.new()
	add_child(layer)
	for label in [hud,hint,task_hud,frame_hud,travel_label]:
		layer.add_child(label)
		var panel=StyleBoxFlat.new()
		panel.bg_color=Color("0c1a21dd")
		panel.set_corner_radius_all(10)
		panel.content_margin_left=18
		panel.content_margin_right=18
		panel.content_margin_top=10
		panel.content_margin_bottom=10
		panel.border_color=Color("9fb991")
		panel.border_width_left=3
		label.add_theme_stylebox_override("normal",panel)
		label.add_theme_font_size_override("font_size",16)
		label.add_theme_color_override("font_color",Color("effad3"))
	hud.position=Vector2(22,20)
	hint.position=Vector2(22,650)
	task_hud.position=Vector2(830,78)
	task_hud.add_theme_font_size_override("font_size",14)
	task_hud.mouse_filter=Control.MOUSE_FILTER_IGNORE
	task_hud.text=tasks.message()
	frame_hud.position=Vector2(830,352)
	frame_hud.add_theme_font_size_override("font_size",14)
	frame_hud.mouse_filter=Control.MOUSE_FILTER_IGNORE
	frame_hud.hide()
	travel_label.position=Vector2(435,310)
	travel_label.text="NAČÍTÁM OKOLÍ…  •  chvíli počkej"
	travel_label.add_theme_font_size_override("font_size",24)
	travel_label.mouse_filter=Control.MOUSE_FILTER_IGNORE
	travel_label.hide()
	layer.add_child(drive_dashboard)
	drive_dashboard.position=Vector2(22,524)
	drive_dashboard.size=drive_dashboard.PANEL
	drive_dashboard.mouse_filter=Control.MOUSE_FILTER_IGNORE
	drive_dashboard.hide()
	layer.add_child(district)
	district.position=Vector2(778,22)
	district.size=district.PANEL_SIZE
	district.mouse_filter=Control.MOUSE_FILTER_STOP
	district.houses=houses
	district.hide()
	district.action_requested.connect(map_action)
	district.visibility_changed.connect(map_visibility_changed)
	layer.add_child(settings)
	settings.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	settings.initialize(self)

func save_preferences()->bool:
	preferences.capture(self)
	return preferences.persist()

func race():
	district.hide()
	reset()
	car.position=drift.origin
	car.rotation.y=drift.start_yaw
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	drift.begin()
	drift.coupe.show()
	chassis.hide()
	garage.car_far.hide()
	suspension(1.,0.,0.)
	pitch=.15

func reset():
	moto_swap_requested=false
	if moto_active:set_motorcycle(false)
	traffic_wait.reset()
	drive_dashboard.hide()
	road_task.cancel()
	walk_task.cancel()
	walk_marker.hide()
	walk_marker_index=-1
	travel_resume_pending=false
	travel_phase=0
	travel_label.hide()
	tasks.cancel()
	task_train_target=-1
	bus_pilot.deactivate()
	life.external_bus=null
	jump_requested=false
	player.floor_snap_length=.45
	city_sound.reset_motion()
	trail.clear()
	rescue_requested=false
	note_left=0.
	district.hide()
	drift.active=false
	drift.coupe.hide()
	chassis.show()
	garage.car_far.show()
	drift.refresh()
	train.riding=false
	ground_tiles.follow(START)
	for entry in terrain_patches.values():entry.node.follow(Vector2(START.x,START.z))
	if south_buildings_ready:south_buildings.follow(Vector2(START.x,START.z))
	if west_buildings_ready:west_buildings.follow(Vector2(START.x,START.z))
	if westnorth_buildings_ready:westnorth_buildings.follow(Vector2(START.x,START.z))
	if riviera_buildings_ready:riviera_buildings.follow(Vector2(START.x,START.z))
	if reast_buildings_ready:reast_buildings.follow(Vector2(START.x,START.z))
	if scentral_buildings_ready:scentral_buildings.follow(Vector2(START.x,START.z))
	if southgap_buildings_ready:southgap_buildings.follow(Vector2(START.x,START.z))
	if wupper_buildings_ready:wupper_buildings.follow(Vector2(START.x,START.z))
	if whigh_buildings_ready:whigh_buildings.follow(Vector2(START.x,START.z))
	if wtop_buildings_ready:wtop_buildings.follow(Vector2(START.x,START.z))
	if dobraeast_buildings_ready:dobraeast_buildings.follow(Vector2(START.x,START.z))
	if dobranorth_buildings_ready:dobranorth_buildings.follow(Vector2(START.x,START.z))
	nearby_trees(START)
	driving=false
	player.visible=true
	player.collision_layer=1
	player.collision_mask=3
	player.position=on_floor(START)
	player.velocity=Vector3.ZERO
	garage.reset(self)
	car.position=on_floor(PARK)-Vector3.UP*.096
	car.rotation.y=1.57
	car.velocity=Vector3.ZERO
	rotation_wheel=0.
	steering=0.
	speed=0
	road_slip=0.
	suspension(1.,0.,0.)
	heading=-.72
	pitch=.16

func set_motorcycle(on:bool):
	moto_active=on
	motorcycle.set_active(on)
	for c in car_shapes:c.set_deferred("disabled",on)
	chassis.visible=not on
	garage.car_far.visible=not on and not drift.active
	for wheel in wheels:wheel.visible=not on
	steering=0.
	road_slip=0.
	speed=0.
	trail.clear()
	city_sound.reset_motion()

func swap_motorcycle()->bool:
	if not motorcycle.ready_model or district.visible or drift.active or train.riding or bus_pilot.riding or absf(speed)>.35:return false
	if not driving and player.position.distance_to(car.position)>4.4:return false
	var requested=car_shapes if moto_active else motorcycle.shapes
	for c in requested:
		var query=PhysicsShapeQueryParameters3D.new()
		query.shape=c.shape
		query.transform=car.global_transform*c.transform
		query.transform.origin.y+=.14
		query.exclude=[car.get_rid()]
		query.collision_mask=3
		if not get_world_3d().direct_space_state.intersect_shape(query,1).is_empty():return false
	set_motorcycle(not moto_active)
	return true

func interact():
	jump_requested=false
	if bus_pilot.riding:
		leave_bus_pilot()
		return
	if not driving and not train.riding and bus_pilot.can_board(player.position):
		enter_bus_pilot()
		return
	if train.riding:
		leave_train()
		return
	if not driving and train.can_board(player.position):
		board(false)
		return
	if not driving:
		garage.enter_nearest(self)
		if player.position.distance_to(car.position)>4.4:return
		driving=true
		player.visible=false
		player.collision_layer=0
		player.collision_mask=0
		heading=car.rotation.y
		pitch=.22
	elif abs(speed)<.7:
		road_slip=0.
		for side in [-1,1]:
			var exit_point=on_floor(car.position+car.basis.x*2*side)
			var floor_hit=bridge_at(car.position+car.basis.x*2*side)
			if not floor_hit.is_empty():exit_point.y=maxf(exit_point.y,floor_hit.position.y+.12)
			if absf(exit_point.y-car.position.y)>1.:continue
			var query=PhysicsShapeQueryParameters3D.new()
			query.shape=player.get_child(0).shape
			query.transform=Transform3D(Basis.IDENTITY,exit_point+Vector3.UP*.89)
			if not get_world_3d().direct_space_state.intersect_shape(query).is_empty():continue
			player.position=exit_point
			player.velocity=Vector3.ZERO
			player.collision_layer=1
			player.collision_mask=3
			player.visible=true
			driving=false
			garage.reverse.hide()
			speed=0
			if walk_task.begin_station(player.position,train.dobra_access):
				road_task.cancel()
				update_walk_marker()
			break

func visit(index):
	district.hide()
	reset()
	if index==0:return
	var stop=district.STOPS[index]
	var point=Vector3(stop[1],0,stop[2])
	car.position=bridge_check+Vector3.UP*.1 if index==3 else on_floor(point)
	car.rotation.y=stop[3]
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	suspension(1.,0.,0.)

func visit_bus_pilot(line_key="309"):
	if not bus_pilot.valid:return
	district.hide()
	reset()
	if not bus_pilot.activate(self,line_key):
		rescue_note="MHD pilot: "+bus_pilot.last_obstacle;note_left=4.;return
	enter_bus_pilot()

func enter_bus_pilot():
	tasks.board(bus_pilot.current_line,bus_pilot.distance)
	bus_pilot.riding=true
	player.visible=false
	player.collision_layer=0
	player.collision_mask=0
	heading=.4;pitch=.21
	city_sound.effect("bus_door","bus_fx",bus_pilot.body.position,.35)

func leave_bus_pilot():
	if not bus_pilot.can_leave():return
	var p=bus_pilot.release_point(self)
	if p==null:
		hint.text="Výstup blokován – zůstaň v autobusu"
		return
	if tasks.leave(bus_pilot.current_line,bus_pilot.arrived,bus_pilot.route_length(),bus_pilot.distance):
		city_sound.effect("confirm","ui",Vector3.ZERO,.45)
	bus_pilot.riding=false
	prioritize(p)
	player.position=p
	player.velocity=Vector3.ZERO
	player.collision_layer=1
	player.collision_mask=3
	player.visible=true
	heading=bus_pilot.body.rotation.y+PI/2.
	city_sound.effect("bus_door","bus_fx",p,.35)

func bus_journey(dt):
	var at=bus_pilot.body.position
	stream(at)
	cycle.tick(dt,false,false)
	block_material.set_shader_parameter("night",cycle.night)
	var angle=bus_pilot.body.rotation.y+heading
	var origin=at+Vector3.UP*2.7
	if bus_pilot.inside_view:
		camera.position=bus_pilot.body.to_global(Vector3(-.48,1.67,.6))
		var ahead=Vector3(-sin(angle)*cos(pitch),sin(pitch),-cos(angle)*cos(pitch))
		camera.look_at(camera.position+ahead)
	else:
		var delta=Vector3(0,sin(pitch),cos(pitch)).rotated(Vector3.UP,angle)*17.
		var ray=PhysicsRayQueryParameters3D.create(origin,origin+delta,1)
		var hit=get_world_3d().direct_space_state.intersect_ray(ray)
		camera.position=origin+delta if hit.is_empty() else hit.position+hit.normal*.15
		if camera.position.distance_to(origin)>.05:camera.look_at(origin)
	hud.text="MHD "+bus_pilot.line_number()+" • "+bus_pilot.current_from.to_upper()+" → "+bus_pilot.current_to.to_upper()+" • ZKUŠEBNÍ ÚSEK"+(" / bez bodů" if bus_pilot.current_line==bus_pilot.EXTRA_KEY else "")
	if bus_pilot.arrived:hint.text=bus_pilot.current_to+(" • E vystoupit • M mapa" if bus_pilot.door_open>.9 else " • otevírám dveře")
	elif bus_pilot.dwell>0.:hint.text=bus_pilot.current_from+" • odjezd za %d s • E vystoupit"%ceili(bus_pilot.dwell)
	elif bus_pilot.blocked:hint.text="Autobus čeká na volnou cestu • M mapa"
	else:hint.text="%d km/h • zbývá %d m • V pohled • myš kamera • M mapa"%[roundi(bus_pilot.speed*3.6),ceili(bus_pilot.route_length()-bus_pilot.distance)]

func visit_mistek_center():
	if not mistek_square.valid:return
	district.hide()
	reset()
	# Pedestrian start on the mapped square. The car remains on the
	# separately mapped public residential street U Staré pošty.
	car.position=on_floor(mistek_square.car_start)
	car.rotation.y=mistek_square.car_yaw
	player.position=on_floor(mistek_square.pedestrian_start)
	prioritize(player.position)
	walk_task.initialize()
	walk_task.begin(player.position)
	update_walk_marker()
	suspension(1.,0.,0.)

# Plain free-play access to the actual imported model area, no task or points.
func visit_daisy_models():
	district.hide()
	reset()
	car.position=on_floor(district.DAISY_START)
	car.rotation.y=district.DAISY_YAW
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	suspension(1.,0.,0.)

func visit_south():
	if not south_ready or not south_buildings_ready:return
	district.hide()
	reset()
	car.position=on_floor(district.SOUTH_START)
	car.rotation.y=district.SOUTH_YAW
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	suspension(1.,0.,0.)

func visit_west():
	if not west_ready or not west_buildings_ready:return
	district.hide()
	reset()
	car.position=on_floor(district.WEST_START)
	car.rotation.y=district.WEST_YAW
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	suspension(1.,0.,0.)

func visit_westnorth():
	if not westnorth_ready or not westnorth_buildings_ready:return
	district.hide()
	reset()
	car.position=on_floor(district.WESTNORTH_START)
	car.rotation.y=district.WESTNORTH_YAW
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	suspension(1.,0.,0.)

func visit_riviera():
	if not riviera_ready or not riviera_buildings_ready:return
	district.hide()
	reset()
	car.position=on_floor(district.RIVIERA_START)
	car.rotation.y=district.RIVIERA_YAW
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	suspension(1.,0.,0.)

func visit_reast():
	if not reast_ready or not reast_buildings_ready:return
	district.hide()
	reset()
	car.position=on_floor(district.REAST_START)
	car.rotation.y=district.REAST_YAW
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	suspension(1.,0.,0.)

func visit_scentral():
	if not scentral_ready or not scentral_buildings_ready:return
	district.hide()
	reset()
	car.position=on_floor(district.SCENTRAL_START)
	car.rotation.y=district.SCENTRAL_YAW
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	suspension(1.,0.,0.)

func visit_southgap():
	if not southgap_ready or not southgap_buildings_ready:return
	district.hide()
	reset()
	car.position=on_floor(district.SOUTHGAP_START)
	car.rotation.y=district.SOUTHGAP_YAW
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	suspension(1.,0.,0.)

func visit_wupper():
	if not wupper_ready or not wupper_buildings_ready:return
	district.hide()
	reset()
	car.position=on_floor(district.WUPPER_START)
	car.rotation.y=district.WUPPER_YAW
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	suspension(1.,0.,0.)

func visit_whigh():
	if not whigh_ready or not whigh_buildings_ready:return
	district.hide()
	reset()
	car.position=on_floor(district.WHIGH_START)
	car.rotation.y=district.WHIGH_YAW
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	suspension(1.,0.,0.)

func visit_wtop():
	if not wtop_ready or not wtop_buildings_ready:return
	district.hide()
	reset()
	car.position=on_floor(district.WTOP_START)
	car.rotation.y=district.WTOP_YAW
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	suspension(1.,0.,0.)

func visit_dobraeast():
	if not dobraeast_ready or not dobraeast_buildings_ready:return
	district.hide()
	reset()
	car.position=on_floor(district.DOBRAEAST_START)
	car.rotation.y=district.DOBRAEAST_YAW
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	suspension(1.,0.,0.)

func visit_dobranorth():
	if not dobranorth_ready or not dobranorth_buildings_ready:return
	district.hide()
	reset()
	car.position=on_floor(district.DOBRANORTH_START)
	car.rotation.y=district.DOBRANORTH_YAW
	prioritize(car.position)
	player.position=car.position+car.basis.x*2
	interact()
	suspension(1.,0.,0.)

func board(express):
	jump_requested=false
	if express:
		var departure=1 if (car.position if driving else player.position).x>3000 else 0
		reset()
		train.depart_from(departure,4.)
	elif driving or not train.can_board(player.position):return
	district.hide()
	player.visible=false
	player.collision_layer=0
	player.collision_mask=0
	train.riding=true
	task_train_target=train.destination
	var task_line=tasks.RAIL_LINES[0 if task_train_target==1 else 1]
	tasks.board(task_line,absf(train.distance-train.stations[1-task_train_target]))
	city_sound.effect("rail_door","train_fx",train.point(train.distance),.38)
	heading=1.13
	pitch=.22
	prioritize(train.point(train.distance))

func leave_train():
	if train.dwell<=0:return
	if task_train_target in [0,1]:
		var task_line=tasks.RAIL_LINES[0 if task_train_target==1 else 1]
		var length=absf(train.stations[1]-train.stations[0])
		var reached=absf(train.distance-train.stations[task_train_target])<.02 and train.destination!=task_train_target
		if tasks.leave(task_line,reached,length,absf(train.distance-train.stations[1-task_train_target])):city_sound.effect("confirm","ui",Vector3.ZERO,.45)
	task_train_target=-1
	train.riding=false
	city_sound.effect("rail_door","train_fx",train.point(train.distance),.38)
	var stop=train.platform()
	prioritize(stop)
	player.position=stop+Vector3.UP*.51
	player.velocity=Vector3.ZERO
	player.collision_layer=1
	player.collision_mask=3
	player.visible=true
	heading=atan2(stop.x-train.point(train.distance).x,stop.z-train.point(train.distance).z)
	pitch=.15

func journey(dt):
	var pos=train.point(train.distance)
	stream(pos)
	cycle.tick(dt,false,false)
	block_material.set_shader_parameter("night",cycle.night)
	var at=pos+Vector3.UP*2.15
	var yaw=train.coaches[0].rotation.y+heading
	var delta=Vector3(0,sin(pitch),cos(pitch)).rotated(Vector3.UP,yaw)*20.
	var ray=PhysicsRayQueryParameters3D.create(at,at+delta,1)
	var hit=get_world_3d().direct_space_state.intersect_ray(ray)
	camera.position=at+delta if hit.is_empty() else hit.position+hit.normal*.15
	if camera.position.distance_to(at)>.05:camera.look_at(at)
	hud.text="MAČKEJ F-M    /    "+BUILD_LABEL+"    •    REGIONOVA    /    směr "+train.names[train.destination]+"    •    "+cycle.time_text()
	if train.dwell>0:
		hint.text="%s     •     odjezd za %d s     •     E vystoupit     •     M mapa"%[train.names[1-train.destination],ceili(train.dwell)]
	else:
		hint.text="%d km/h     •     zbývá %d m     •     myš kamera     •     mezerník přeskočit jízdu     •     M mapa"%[roundi(train.speed*3.6),roundi(abs(train.stations[train.destination]-train.distance))]

var map_previous_mouse=Input.MOUSE_MODE_VISIBLE
func map_visibility_changed():
	task_hud.visible=show_tasks and not district.visible
	if district.visible:
		travel_resume_pending=false
		travel_phase=0
		travel_label.hide()
	if district.visible:
		map_previous_mouse=Input.mouse_mode
		district.pointer=Vector2(-1,-1)
		Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	else:
		Input.mouse_mode=map_previous_mouse

func map_action(key:int):
	if busy or test or shots or not district.visible:return false
	if key in [KEY_P,KEY_Z,KEY_X,KEY_C,KEY_V,KEY_B,KEY_N,KEY_J,KEY_L,KEY_K,KEY_O,KEY_I]:
		var available=false
		for entry in district.extension_actions():
			if entry.key==key:available=true;break
		if not available:return true
	if key>=KEY_1 and key<=KEY_8:
		var stop_index=key-KEY_1+district.page*8
		visit(stop_index)
		if driving and stop_index in [2,5]:road_task.begin(0 if stop_index==2 else 1,car.position)
		request_travel_warmup()
		return true
	match key:
		KEY_M:district.hide()
		KEY_TAB:district.page=1-district.page;district.queue_redraw()
		KEY_0:race()
		KEY_9:board(true)
		KEY_Y:visit_bus_pilot(district.selected_bus_line())
		KEY_H:
			if district.bus_extra_available:visit_bus_pilot(bus_pilot.EXTRA_KEY)
		KEY_U:visit_mistek_center()
		KEY_F:visit_daisy_models()
		KEY_P:visit_south()
		KEY_Z:visit_west()
		KEY_X:visit_westnorth()
		KEY_C:visit_riviera()
		KEY_V:visit_reast()
		KEY_B:visit_scentral()
		KEY_N:visit_southgap()
		KEY_J:visit_wupper()
		KEY_L:visit_whigh()
		KEY_K:visit_wtop()
		KEY_O:visit_dobraeast()
		KEY_I:visit_dobranorth()
		_:return false
	if key in [KEY_U,KEY_F,KEY_P,KEY_Z,KEY_X,KEY_C,KEY_V,KEY_B,KEY_N,KEY_J,KEY_L,KEY_K,KEY_O,KEY_I] and not district.visible:request_travel_warmup()
	return true

func request_travel_warmup():
	if bus_pilot.riding or train.riding or drift.active:return
	travel_phase=2
	travel_resume_pending=true
	travel_label.show()
	frame_monitor.pause()

func _unhandled_input(e):
	if busy or test or shots:return
	if settings.active:
		if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode in [KEY_F10,KEY_ESCAPE]:settings.close()
		return
	if e is InputEventKey and e.pressed and not e.echo:
		if district.visible and e.physical_keycode in [KEY_SPACE,KEY_E,KEY_G,KEY_BACKSPACE]:return
		if district.visible and map_action(e.physical_keycode):return
		match e.physical_keycode:
			KEY_G:
				if drift.active or (not train.riding and (car.position if driving else player.position).distance_to(drift.origin)<13.):race()
			KEY_SPACE:
				if train.riding and train.dwell==0:
					tasks.cancel()
					task_train_target=-1
					train.depart_from(train.destination,25.)
					prioritize(train.point(train.distance))
				elif not train.riding and not bus_pilot.riding and not driving and not district.visible and not drift.active and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
					jump_requested=true
			KEY_ESCAPE: Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
			KEY_R: reset();request_travel_warmup()
			KEY_BACKSPACE: rescue_requested=true
			KEY_E:
				if not drift.active:interact()
			KEY_B:
				if not district.visible:moto_swap_requested=true
			KEY_F12: capture_gameplay()
			KEY_F11: DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode()==DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN)
			KEY_M:
				district.page=0
				district.visible=not district.visible
			KEY_V:
				if bus_pilot.riding:
					bus_pilot.inside_view=not bus_pilot.inside_view;heading=0.;pitch=.05
			KEY_T: cycle.set_hour(cycle.hour+3.)
			KEY_F3: stats=not stats;save_preferences()
			KEY_F4: quality(not economy);save_preferences()
			KEY_F2: sun.shadow_enabled=not sun.shadow_enabled;save_preferences()
			KEY_F5: show_tasks=not show_tasks;task_hud.visible=show_tasks and not district.visible;save_preferences()
			KEY_F6: city_sound.toggle_mute();save_preferences()
			KEY_F7: city_sound.set_volume(city_sound.volume-.1);save_preferences()
			KEY_F8: city_sound.set_volume(city_sound.volume+.1);save_preferences()
			KEY_F9: toggle_frame_benchmark()
			KEY_F10: settings.open()
			KEY_H:
				if driving and not district.visible:city_sound.effect("horn","car_fx",car.position,.23)
	if e is InputEventMouseButton and e.pressed and not district.visible:Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	if e is InputEventMouseMotion and not district.visible and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
		heading-=e.relative.x*.003
		pitch=clamp(pitch+e.relative.y*.003,-.15,.85)

func quality(low):
	block_material.set_shader_parameter("finishes",not low)
	assets.plaster.set_shader_parameter("finishes",not low)
	economy=low
	for id in resident:
		if id!="BU.29274925":resident[id].get_child(0).lod_bias=.65 if low else 1.
	var actor=bus_pilot.body.position if bus_pilot.riding else (train.point(train.distance) if train.riding else (car.position if driving else player.position))
	terrain.prioritize(actor,low)
	get_viewport().msaa_3d=Viewport.MSAA_DISABLED if low else Viewport.MSAA_2X
	sun.directional_shadow_max_distance=48 if low else 96
	for inst in foliage:inst.visibility_range_end=34 if low else 66
	camera.environment.fog_density=.0042 if low else .0031

func axis(a,b):
	return float(Input.is_physical_key_pressed(a))-float(Input.is_physical_key_pressed(b))

# The collision body stays upright. Sample the one-metre terrain grid under
# each tire and filter the visual pitch and roll separately from steering.
func surface_height(point):
	var park_y=pustky.height_at(point.x,point.z)
	if park_y!=null:return park_y
	var ext=patch_height(point.x,point.z)
	if ext!=null:return ext
	if point.x>978 or point.z>976 or point.z< -1040:return east.height(point.x,point.z)
	var x=clampf(point.x+1070,0,2047.999)
	var z=clampf(point.z+1040,0,2015.999)
	var k=int(z)*2049+int(x)
	var top=lerpf(heights[k],heights[k+1],x-int(x))
	var bottom=lerpf(heights[k+2049],heights[k+2050],x-int(x))
	return lerpf(top,bottom,z-int(z))

func road_height(point):
	var y=surface_height(point)
	if bridge_cells.has(Vector2i(floori(point.x/24.),floori(point.z/24.))):
		var hit=bridge_at(point)
		if not hit.is_empty():return maxf(hit.position.y,y)
	return y

func suspension(dt,accel,distance):
	if moto_active:
		motorcycle.suspension(self,dt,accel,distance)
		return
	rotation_wheel=wrapf(rotation_wheel-distance/.317,-PI,PI)
	var levels=Vector4.ZERO
	for i in 4:
		var wheel=wheels[i]
		var point=car.to_global(Vector3(wheel.position.x,0.,wheel.position.z))
		# A ray beside a bridge can return the terrain a storey below.
		# Keep suspension travel relative to the supported vehicle body.
		levels[i]=clampf(road_height(point)-car.position.y,-.24,.24)
		wheel.position.y=.317+levels[i]
		wheel.rotation=Vector3(rotation_wheel,steering if i%2==0 else 0.,0.)
	var rise=(levels.x+levels.z-levels.y-levels.w)*.5
	var crossfall=(levels.z+levels.w-levels.x-levels.y)*.5
	var blend=1.-exp(-dt*12.)
	chassis.position.y=lerpf(chassis.position.y,levels.dot(Vector4.ONE)*.25,blend)
	chassis.rotation.x=lerpf(chassis.rotation.x,atan2(rise,2.686)+clampf(accel*.002,-.033,.02),blend)
	chassis.rotation.z=lerpf(chassis.rotation.z,atan2(crossfall,1.558)+steering*minf(abs(speed)*.007,.102),blend)
	if drift.active:drift.coupe.transform=chassis.transform

# Kinematic bicycle, steering travel, engine drag, braking and hill resistance.
func drift_drive(dt,throttle,steer,brake):
	var v=absf(speed)
	var lock_angle=lerpf(.65,.32,smoothstep(4.,18.,v))
	steering=move_toward(steering,-steer*lock_angle,dt*2.9)
	var torque=throttle*(8.9 if throttle>0 else 5.2)
	if throttle*speed<0:torque=throttle*12.
	if brake:torque*=.32
	speed=clampf(move_toward(speed+torque*dt,0.,dt*(.85+.017*v*v+(5.2 if brake else 0.))),-5.,21.)
	var limit=1.95 if brake else 1.36
	var turn=clampf(speed*tan(steering)/2.7,-limit,limit)
	var grip=8.
	if speed>4.:
		if brake:grip=1.48
		elif throttle>0 and absf(steering)>.14:grip=2.65
		elif throttle>0 and absf(drift.slip)>.17:grip=3.45
		if steering*drift.slip<0:grip=6.
	drift.slip=clampf((drift.slip+turn*dt)*exp(-dt*grip),-.92,.92)
	car.rotation.y+=turn*dt
	car.velocity=Vector3.FORWARD.rotated(Vector3.UP,car.rotation.y-drift.slip)*speed+Vector3.DOWN*2
	heading=lerp_angle(heading,car.rotation.y-drift.slip*.71,minf(1.,dt*6.))

func drive(dt,throttle,steer,brake):
	if drift.active:
		if not drift.result.is_empty():
			speed=0.
			car.velocity=Vector3.DOWN*2
		else:drift_drive(dt,throttle,steer,brake)
		return
	if moto_active:
		motorcycle.drive(self,dt,throttle,steer,brake)
		return
	var v=absf(speed)
	var high=smoothstep(14.,22.,v)
	var limit=1.15*lerpf(.53,.14,smoothstep(3.,19.,v))*lerpf(1.,.86,high)
	var steer_rate=1.15*lerpf(1.38,.90,high)
	var center_rate=lerpf(1.9,2.25,high)
	steering=move_toward(steering,-steer*limit,dt*(center_rate if absf(steer)<.01 else steer_rate))
	var opposing=throttle*speed<0
	var forward=-car.basis.z
	var front=clampf(road_height(car.position+forward*1.343),car.position.y-.45,car.position.y+.45)
	var back=clampf(road_height(car.position-forward*1.343),car.position.y-.45,car.position.y+.45)
	var slope=clampf((front-back)/2.686,-.32,.32)
	var sliding=brake and absf(steer)>.15 and v>4. and speed>0.
	if brake or opposing:
		speed=move_toward(speed,0.,dt*(10. if sliding else (12.5 if brake else 8.)))
	else:
		var acceleration=throttle*((8.1 if garage.electric else 5.8) if throttle>0 else 3.4)
		var resistance=.58+.0095*v*v
		if throttle!=0 or v>.05:
			speed+=dt*(acceleration-9.81*slope)
		speed=move_toward(speed,0.,resistance*dt)
		speed=clampf(speed,-6.,22.)
	var yaw=speed*tan(steering)/2.686
	var grip=8.4/maxf(v,1.)
	var turn=clampf(yaw,-grip,grip)
	car.rotation.y+=turn*dt
	var slip_target=clampf(turn*.385,-HANDBRAKE_SLIP_MAX,HANDBRAKE_SLIP_MAX) if sliding else 0.
	road_slip=move_toward(road_slip,slip_target,dt*(.715 if sliding else 1.1))
	car.velocity=Vector3.FORWARD.rotated(Vector3.UP,car.rotation.y-road_slip)*speed+Vector3.DOWN*2
	if absf(speed)>1:heading=lerp_angle(heading,car.rotation.y-road_slip*.35,minf(dt*4,1))

# Playable union, not the bounding box. Five-metre safety apron
# everywhere except an attached seam, where the base and extension join.
func playable(p:Vector3):
	var point=Vector2(p.x,p.z)
	if BASE_WORLD.grow(-5.).has_point(point):return true
	for entry in terrain_patches.values():
		var r=entry.rect.grow(-5.)
		for edge in entry.connections:
			if entry.connections[edge]!="base" and not terrain_patches.has(entry.connections[edge]):continue
			match edge:
				"north":
					r.position.y-=10.;r.size.y+=10.
				"south":r.size.y+=10.
				"west":
					r.position.x-=10.;r.size.x+=10.
				"east":r.size.x+=10.
		if r.has_point(point):return true
	return false

func wet_at(p:Vector3):
	var patch=patch_at(Vector2(p.x,p.z))
	if patch!=null:
		var ext=patch.is_water(Vector2(p.x,p.z))
		if ext!=null:return ext
	if p.x>978 or p.z>976 or p.z< -1040:return east.is_water(p)
	var px=clampi(int((p.x+1070)*2),0,4095)
	var pz=clampi(int((p.z+1040)*2),0,4031)
	return region.network.get_pixel(px,pz).r>.9

# Physical small exterior thresholds: only grounded walking, full capsule
# clearance up/forward/down and a genuine supported landing. No wall
# teleport, no jump assist, no car/train change.
func try_walk_threshold(direction:Vector3,remaining:float)->bool:
	if remaining<.006 or not player.is_on_floor():return false
	var origin=player.transform
	var obstacle=KinematicCollision3D.new()
	if not player.test_move(origin,direction*maxf(remaining,.13),obstacle) or obstacle.get_normal().y>=.71:return false
	var lifted=origin;lifted.origin+=Vector3.UP*.32
	if player.test_move(origin,Vector3.UP*.32):return false
	var forward=direction*minf(remaining+.18,.25)
	if player.test_move(lifted,forward):return false
	lifted.origin+=forward
	var down=KinematicCollision3D.new()
	if not player.test_move(lifted,Vector3.DOWN*.43,down):return false
	if down.get_normal().y<.71:return false
	var landing=lifted.origin+down.get_travel()
	var rise=landing.y-origin.origin.y
	if rise<.018 or rise>.32:return false
	player.position=landing
	player.velocity=Vector3.DOWN*2.
	player.move_and_slide()
	return player.is_on_floor()

func motion(dt,throttle,steer,brake,run):
	var body=car if driving else player
	var previous=speed
	var step_dir=Vector3.ZERO;var step_budget=0.
	if driving:
		jump_requested=false
		drive(dt,throttle,steer,brake)
	else:
		var dir=Vector3(steer,0,-throttle).normalized().rotated(Vector3.UP,heading)
		var vertical=player.velocity.y
		var grounded=player.is_on_floor()
		var launched=jump_requested and grounded
		if grounded and not launched and dir.length_squared()>.1:
			step_dir=dir;step_budget=(5.6 if run else 2.45)*dt
		jump_requested=false
		if launched:
			vertical=JUMP_SPEED
			player.floor_snap_length=0.
		elif grounded:
			vertical=-2.
			player.floor_snap_length=.45
		else:
			vertical=maxf(-24.,vertical-WALK_GRAVITY*dt)
			player.floor_snap_length=0. if vertical>0. else .45
		player.velocity=dir*(5.6 if run else 2.45)+Vector3.UP*vertical
		if dir.length_squared()>.1:
			avatar.rotation.y=lerp_angle(avatar.rotation.y,atan2(-dir.x,-dir.z),minf(dt*13,1))
		animate_walk(dt,dir.length_squared()>.1 and grounded and not launched,run)
	garage.reverse.visible=driving and not moto_active and not drift.active and speed<-.3
	cycle.tick(dt,driving and not moto_active,brake or throttle*previous<0)
	motorcycle.lighting(cycle.night,driving and moto_active,brake or throttle*previous<0)
	block_material.set_shader_parameter("night",cycle.night)
	var last=body.position
	body.move_and_slide()
	if not driving and step_budget>0.:
		var remaining=step_budget-maxf(0.,(player.position-last).dot(step_dir))
		try_walk_threshold(step_dir,remaining)
	var wet=wet_at(body.position)
	if wet and bridge_at(body.position).is_empty():
		body.position=last
		body.velocity=Vector3.ZERO
		speed=0.
	if driving:
		var impact=false
		if body.is_on_wall():
			for i in body.get_slide_collision_count():
				var normal=body.get_slide_collision(i).get_normal()
				if absf(normal.y)<.69 and normal.dot(-car.basis.z*signf(speed))<-.16:
					impact=true
					break
		if drift.active:drift.advance(last,body.position,speed,impact,dt)
		if impact:
			city_sound.impact(car.position,absf(previous))
			speed*=.4
		suspension(dt,(speed-previous)/dt,-body.get_position_delta().dot(car.basis.z))
	if body.position.y < -100 or not playable(body.position):
		if body.position.y >= -100 and playable(last):
			body.position=last
			body.velocity=Vector3.ZERO
			speed=0.
		else:
			reset()
			return
	var target=body.position+Vector3.UP*(1.55 if driving else 1.48)
	var offset=Vector3(0,sin(pitch),cos(pitch)).rotated(Vector3.UP,heading)*(7.3 if driving else 4.1)
	var ray=PhysicsRayQueryParameters3D.create(target,target+offset,1,[body.get_rid()])
	var hit=get_world_3d().direct_space_state.intersect_ray(ray)
	camera.position=target+offset if hit.is_empty() else hit.position+hit.normal*.15
	if camera.position.distance_to(target)>.05:camera.look_at(target)
	hud.text="MAČKEJ F-M 2.0    /    "+BUILD_LABEL+"    •    "+cycle.time_text()+"   [T]     M mapa"
	if economy:hud.text+="    •    VÝKON"
	if city_sound.muted:hud.text+="    •    BEZ ZVUKU"
	if stats and not district.visible:
		hud.text+="\n%d FPS    •    %d/%d domů    •    čeká %d    •    centrum %d/42    •    okolí %d/1958    •    F4 kvalita"%[Engine.get_frames_per_second(),resident.size(),houses.size(),queue.size()+int(worker!=-1),terrain.active.size(),region.active.size()]
	if stats and not district.visible and south_ready:hud.text+="\nJižní terén    %d / 9 kolizních dlaždic"%south.resident.size()
	if stats and not district.visible and west_ready:hud.text+="    •    Západ %d / 9"%west.resident.size()
	if stats and not district.visible and west_buildings_ready:hud.text+="    •    %d západních bloků"%west_buildings.resident.size()
	if stats and not district.visible and south_buildings_ready:hud.text+="    •    %d bloků zástavby"%south_buildings.resident.size()
	if stats and not district.visible:hud.text+="\nProvoz    %d aut    •    %d chodců"%[life.vehicles.size(),life.walkers.size()]
	if not district.visible and body.position.y>-21. and Vector2(body.position.x,body.position.z).distance_to(life.RUBIK_CENTER)<62. and life.rubik_signal_group==life.RUBIK_WALK_GROUP:
		hud.text+="\nRubikova • "+("pěší zelená, auta stojí" if life.rubik_walk_green() else "pěší přechody se uvolňují")
	if driving:
		hint.text="%s  %d km/h  •  W S plyn/brzda  •  A D řízení  •  Mezerník brzda  •  E vystoupit  •  B vyměnit (stání)"%["Motorka" if moto_active else "Auto",int(abs(speed)*3.6)]
	else:
		var other=garage.nearer(self)
		var dist=player.position.distance_to(garage.parked.position if other else car.position)
		var label="Elektro" if garage.electric!=other else "Benzín"
		hint.text="W A S D  pohyb     Shift  běh     Mezerník  skok     %s     R  návrat     F10  pauza"%("E nastoupit • "+("Motorka" if moto_active and not other else label) if dist<4.4 else "%s %d m"%["Motorka" if moto_active and not other else label,int(dist)])

		if train.can_board(player.position):hint.text="E   nastoupit do vlaku    •    směr "+train.names[train.destination]

	if drift.active:
		hud.text=drift.status(car.position,car.rotation.y)
		hint.text="%d km/h    •    W A S D    •    mezerník ruční brzda    •    G znovu     R návrat"%int(abs(speed)*3.6)
	elif body.position.distance_to(drift.origin)<13.:
		hint.text="G    •    Frýda Drift    /    Hrom ’69    /    rekord %d"%drift.best

var trail=[]
var rescue_requested=false
var rescue_note=""
var note_left=0.

func remember_position():
	if not driving or drift.active or not car.is_on_floor() or car.is_on_wall():return
	if not trail.is_empty() and car.position.distance_squared_to(trail.back().origin)<16.:return
	trail.append(car.transform)
	if trail.size()>7:trail.pop_front()

func recover():
	rescue_requested=false
	if not driving or train.riding or drift.active:return
	var query=PhysicsShapeQueryParameters3D.new()
	var primary= motorcycle.shapes[0] if moto_active else car_shapes[0]
	query.shape=primary.shape
	if query.shape==null:return
	query.collision_mask=3
	query.exclude=[car.get_rid()]
	note_left=2.
	rescue_note="Zatím není volné místo pro návrat"
	for i in range(trail.size()-1,-1,-1):
		var place=trail[i]
		# Trail points are recorded every four metres, but a long fall or
		# unloaded area can make an old point stale. Never jump across town.
		var distance=place.origin.distance_to(car.position)
		if distance<5. or distance>30.:continue
		query.transform=place*primary.transform
		query.transform.origin.y+=.04
		if not get_world_3d().direct_space_state.intersect_shape(query,1).is_empty():continue
		# Ensure a recent trail point still has a supporting road or terrain.
		# Layer 1 is the world and layer 4 is the dedicated bridge ray body.
		var ground_ray=PhysicsRayQueryParameters3D.create(place.origin+Vector3.UP*.85,place.origin-Vector3.UP*.65,5,[car.get_rid()])
		var ground_hit=get_world_3d().direct_space_state.intersect_ray(ground_ray)
		if ground_hit.is_empty() or ground_hit.normal.y<.60:continue
		car.transform=place
		car.position.y+=.04
		car.velocity=Vector3.ZERO
		speed=0.
		road_slip=0.
		steering=0.
		heading=car.rotation.y
		trail.resize(i+1)
		prioritize(car.position)
		suspension(1.,0.,0.)
		rescue_note="Vozidlo je zpět na trase"
		return

func map_frame():
	var at=train.point(train.distance)
	district.train=at
	district.drive_route_active=road_task.active
	district.drive_route_world=road_task.preview if road_task.active else PackedVector3Array()
	district.drive_next=road_task.next_point()
	district.walk_route_active=walk_task.active
	district.walk_route_world=walk_task.points if walk_task.active else PackedVector3Array()
	district.walk_next=walk_task.next_point()
	district.bus_pilot_active=bus_pilot.active
	if bus_pilot.active:district.bus_pilot_position=bus_pilot.body.position
	district.actor=bus_pilot.body.position if bus_pilot.riding else (at if train.riding else (car.position if driving else player.position))
	district.yaw=bus_pilot.body.rotation.y+heading if bus_pilot.riding else (train.coaches[0].rotation.y+heading if train.riding else (car.rotation.y if driving else heading))
	district.behind_wheel=driving and not train.riding
	district.queue_redraw()
	hint.text="Pauza    •    M pokračovat    •    Tab další místa    •    klikni na cíl nebo použij jeho klávesu"

func update_city_sound(dt,run=false,brake=false):
	var actor=bus_pilot.body.position if bus_pilot.riding else (train.point(train.distance) if train.riding else (car.position if driving else player.position))
	var traffic_sources=[]
	for agent in life.vehicles:
		if agent.root.position.distance_squared_to(actor)<70.*70.:
			traffic_sources.append({"id":agent.order,"pos":agent.root.position,"speed":agent.speed})
	var hard=city_sound.hard_surface(actor)
	var patch=patch_at(Vector2(actor.x,actor.z))
	if patch!=null:
		var pixel=patch.surface_at(Vector2(actor.x,actor.z))
		if pixel!=null:hard=pixel.g>=.5 or pixel.b>=.5
	city_sound.electric=garage.electric and not moto_active and not drift.active
	city_sound.tick(dt,actor,car.position,speed,driving,train.point(train.distance),train.speed,actor,-1.,run,hard,brake,not train.riding and not bus_pilot.riding and (driving or player.is_on_floor()),train.riding,bus_pilot.active,bus_pilot.body.position if bus_pilot.active else Vector3.ZERO,bus_pilot.speed,bus_pilot.riding,traffic_sources)
	var signal_visual=life.rubik_signal_visual
	if signal_visual!=null and life.rubik_signal_enabled:
		city_sound.update_crossing_audio(dt,actor,signal_visual.pedestrian_audio_positions,life.rubik_walk_green())
	else:city_sound.update_crossing_audio(dt,actor,PackedVector3Array(),false)

func update_walk_marker():
	if not walk_task.active:
		walk_marker.hide();walk_marker_index=-1;return
	if walk_marker_index!=walk_task.index:
		walk_marker_index=walk_task.index
		var p=walk_task.next_point()
		walk_marker.position=(p if walk_task.task_id==walk_task.STATION_ID else on_floor(p))+Vector3.UP*2.35
		walk_marker.text="◆  %d/%d"%[walk_task.index+1,walk_task.checkpoints.size()]
	walk_marker.visible=not district.visible

func update_walk_task(dt):
	var previous=walk_task.index
	var id=walk_task.advance(player.position,not driving and not train.riding and not bus_pilot.riding and not drift.active,player.is_on_floor(),dt)
	if not id.is_empty() and tasks.award_walk(id):city_sound.effect("confirm","ui",Vector3.ZERO,.45)
	elif walk_task.active and walk_task.index>previous:city_sound.effect("ui","ui",Vector3.ZERO,.19)
	update_walk_marker()

func update_road_task(dt):
	var previous=road_task.checkpoint
	var id=road_task.advance(car.position,driving,speed,dt)
	if not id.is_empty() and tasks.award_drive(id):city_sound.effect("confirm","ui",Vector3.ZERO,.45)
	elif road_task.active and road_task.checkpoint>previous:city_sound.effect("ui","ui",Vector3.ZERO,.19)

func capture_gameplay():
	if screenshot.pending:return
	if not screenshot.available():
		rescue_note="Snímek: headless grafiku nevykresluje";note_left=3.;return
	screenshot.pending=true
	frame_monitor.pause()
	# Capture only after the actual rendered viewport frame has completed.
	await RenderingServer.frame_post_draw
	if not is_inside_tree() or not screenshot.pending:return
	var image=get_viewport().get_texture().get_image()
	var base=screenshot.make_base(int(Time.get_unix_time_from_system()),Time.get_ticks_msec())
	var actor=bus_pilot.body.position if bus_pilot.riding else (train.point(train.distance) if train.riding else (car.position if driving else player.position))
	var mode="bus" if bus_pilot.riding else ("train" if train.riding else ("car" if driving else "walk"))
	var meta={"gameBuild":BUILD_LABEL,"mode":mode,"economy":economy,"gameHour":cycle.hour,"actor":[actor.x,actor.y,actor.z],"camera":[camera.position.x,camera.position.y,camera.position.z],"windowPixels":[DisplayServer.window_get_size().x,DisplayServer.window_get_size().y]}
	if screenshot.save_image(image,base,meta):
		rescue_note="Snímek uložen • fm-screenshots/"+screenshot.last_path.get_file()
	else:rescue_note="Snímek se nepodařilo uložit"
	note_left=5.;screenshot.pending=false;frame_monitor.pause()

func toggle_frame_benchmark():
	if not frame_monitor.enabled:
		rescue_note="FPS: v headless režimu se grafika neměří";note_left=3.
		return
	if frame_monitor.recording:frame_monitor.stop_benchmark()
	else:
		var file="user://fps-check-%s-%s.csv"%[str(int(Time.get_unix_time_from_system())),str(Time.get_ticks_msec())]
		frame_monitor.begin_benchmark(file)

func _process(dt):
	city_sites.tick(dt,cycle.night)
	if busy or test or shots:return
	# Let at least one process/render opportunity show the loading label
	# before a cold broadphase query, even with multiple physics substeps.
	if travel_phase==2:travel_phase=1
	if not frame_monitor.enabled:return
	var active=not district.visible and not settings.active and travel_phase==0 and not travel_resume_pending and not screenshot.pending
	if not active:
		frame_monitor.pause();frame_hud.hide();return
	var mode="bus" if bus_pilot.riding else ("train" if train.riding else ("car" if driving else "walk"))
	frame_monitor.observe(Time.get_ticks_usec(),true,mode,economy,DisplayServer.window_get_size(),life.vehicles.size(),life.walkers.size())
	frame_hud.visible=frame_monitor.enabled and (stats or frame_monitor.recording or frame_monitor.notice_left>0. or frame_monitor.advisory_left>0.)
	frame_hud_refresh+=dt
	if frame_hud_refresh>=.25:
		frame_hud_refresh=0.
		if frame_hud.visible:frame_hud.text=frame_monitor.label_text()

func _physics_process(dt):
	flush_mask()
	if busy or test or shots:return
	if settings.active:
		traffic_wait.reset()
		drive_dashboard.hide()
		walk_marker.hide()
		city_sound.set_paused(true)
		return
	task_hud.visible=show_tasks and not district.visible
	task_refresh+=dt
	if task_refresh>=.2:
		task_refresh=0.
		var road_message=road_task.message(-car.basis.z)
		var walk_message=walk_task.message(Vector3.FORWARD.rotated(Vector3.UP,heading))
		var guidance=walk_message if not walk_message.is_empty() else road_message
		task_hud.text=tasks.message()+("\n"+guidance if not guidance.is_empty() else "")
	if district.visible:
		traffic_wait.reset()
		drive_dashboard.hide()
		walk_marker.hide()
		city_sound.set_paused(true)
		map_frame()
		return
	if travel_phase>0:
		traffic_wait.reset()
		drive_dashboard.hide()
		city_sound.set_paused(true)
		frame_monitor.pause()
		if travel_phase==2:return
		var body=car if driving else player
		stream(body.position)
		var warm_start=Time.get_ticks_usec()
		body.test_move(body.transform,Vector3.DOWN*.45)
		travel_warmup_us=Time.get_ticks_usec()-warm_start
		travel_phase=0
		travel_label.hide()
		return
	# A render may occur several times before the first resumed 30 Hz
	# simulation tick. Start measuring only with the resumed game.
	if travel_resume_pending:
		travel_resume_pending=false
		frame_monitor.pause()
	if rescue_requested:recover()
	if moto_swap_requested:
		moto_swap_requested=false
		if swap_motorcycle():return # The deferred collision swap settles before motion.
		else:
			note_left=2.
			rescue_note="B: zastav u volného vozidla"
	note_left=maxf(0.,note_left-dt)
	train.tick(dt)
	station_entrance.refresh(train,cycle,camera.global_position,dt)
	if bus_pilot.riding:stream(bus_pilot.body.position)
	local_life(dt)
	if bus_pilot.active:
		var was_arrived=bus_pilot.arrived
		bus_pilot.tick(self,dt)
		if bus_pilot.arrived and not was_arrived:city_sound.effect("bus_door","bus_fx",bus_pilot.body.position,.35)
	if bus_pilot.riding:
		drive_dashboard.hide()
		if walk_task.active:walk_task.cancel("Pěší úkol přerušen");update_walk_marker()
		tasks.advance(bus_pilot.current_line,bus_pilot.distance,dt)
		bus_journey(dt)
		update_city_sound(dt)
		return
	if train.riding:
		drive_dashboard.hide()
		if walk_task.active:walk_task.cancel("Pěší úkol přerušen");update_walk_marker()
		if task_train_target in [0,1]:
			var task_line=tasks.RAIL_LINES[0 if task_train_target==1 else 1]
			tasks.advance(task_line,absf(train.distance-train.stations[1-task_train_target]),dt)
		journey(dt)
		update_city_sound(dt)
		return
	stream(car.position if driving else player.position)
	var active=Input.mouse_mode==Input.MOUSE_MODE_CAPTURED
	var braking=not active or Input.is_key_pressed(KEY_SPACE)
	var running=Input.is_key_pressed(KEY_SHIFT)
	var throttle=axis(KEY_W,KEY_S) if active else 0.
	motion(dt,throttle,axis(KEY_D,KEY_A) if active else 0,braking,running)
	var near_vehicle=driving and not drift.active and throttle>.35 and not braking and absf(speed)<.8 and life.vehicle_ahead(car.transform)
	if traffic_wait.observe(dt,driving and not drift.active,throttle,braking,speed,near_vehicle):
		hint.text="Vozidlo před tebou • S opatrně couvni • F10 méně provozu"
	drive_dashboard.visible=driving and not drift.active
	if drive_dashboard.visible:drive_dashboard.update_state(speed,braking,city_sound.gear,city_sound.electric)
	update_road_task(dt)
	update_walk_task(dt)
	update_city_sound(dt,running,braking)
	remember_position()
	if note_left>0:hint.text=rescue_note

func settle(point):
	prioritize(point)
	while worker!=-1 or not queue.is_empty() or not terrain.ready_for_view():
		stream(point)
		await get_tree().process_frame
	flush_mask()
	for row in houses:
		if row.size()>=8 and (replacement_mask.get_pixel(int(row[7]),0).r>.5)!=model_visible(row[0]):return false
		var distance=location(row).distance_to(focus)
		var present=resident.has(row[0])
		if (pinned(row) or distance<188) and not present:return false
		if not pinned(row) and distance>218 and present:return false
	for i in terrain.instances.size():
		var d=terrain.distance_to_tile(i)
		if d<=terrain.radius and not terrain.active.has(i):return false
		if d>terrain.radius+terrain.MARGIN and terrain.active.has(i):return false
	print("STREAM ",focus," houses ",resident.size()," detail ",terrain.active.size())
	return true

func prepare_still(point):
	# A still camera can teleport across the map without physics frames.
	prioritize(point)
	terrain.flush_still()
	while not east.todo.is_empty():east.poll()
	for row in queue:load_house_now(row)
	flush_mask()
	queue.clear()

func rail_stills():
	board(true)
	cycle.set_hour(15.)
	for i in [309,650,1340,2700,4460,5591]:
		if i==5591:train.depart_from(1,25.)
		elif i!=309:
			train.distance=i
			train.dwell=0.
			train.speed=train.limits[i]
			train.place()
		prepare_still(train.point(train.distance))
		journey(1./60)
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(OS.get_environment("TMPDIR")+"/godot"+str(i)+".jpg",.94)
	get_tree().quit()

func district_stills():
	cycle.set_hour(15.)
	for pose in [[313.51, -150.73, 290.6, -155.4, 15, 3.55], [-17.96, -745.29, -16.4, -725.2, 15, 3.55], [665.94, -1667.9, 663.2, -1635.9, 15, 3.55], [-1.13, -1119.49, 34.9, -1091.1, 15, 3.55], [1225.03, -194.74, 1222.6, -176.3, 15, 3.55], [1117.75, 935.46, 1124.8, 954.1, 15, 3.55], [1124.68, 553.11, 1139.0, 558.9, 15, 3.55], [233.54, 91.57, 252.8, 91.8, 15, 3.55], [-46.89, -662.41, -48.9, -685.0, 15, 3.55], [815.78, -391.94, 814.7, -377.0, 15, 3.55], [723.79, -335.8, 725.7, -350.5, 15, 3.55], [1062.76, -599.73, 1064.7, -578.3, 15, 3.55], [1528.86, 169.69, 1514.4, 181.0, 15, 3.55], [1171.87, -695.56, 1156.0, -688.4, 15, 3.55], [-51.96, -782.29, -104.7, -815.6, 15, 3.55]]:
		var eye=Vector3(pose[0],0,pose[1])
		prepare_still(eye)
		motion(.001,0,0,false,false)
		camera.position=on_floor(eye)+Vector3.UP*pose[5]
		camera.look_at(on_floor(Vector3(pose[2],0,pose[3]))+Vector3.UP*3.1)
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(OS.get_environment("TMPDIR")+"/godot"+str(roundi(pose[0]))+".jpg",.94)
	get_tree().quit()

func local_life(dt):
	var actor=car.position if driving else player.position
	var center=bus_pilot.body.position if bus_pilot.riding else (train.point(train.distance) if train.riding else actor)
	streetlights.update_lights(center,cycle.night,economy)
	drift.parked.visible=not drift.active and center.distance_squared_to(drift.origin)<115*115
	if life.visible==drift.active:
		life.visible=not drift.active
		for vehicle in life.vehicles:
			vehicle.root.collision_layer=0 if drift.active else 2
	if not drift.active:life.tick(dt,center,center,car.position,train.point(train.distance),cycle.night,economy,car.transform,speed if driving and not train.riding else 0.,Callable(self,"road_height"),bus_pilot.traffic_data())

func street_stills():
	for i in [0,1,6,8,11,12,13,14,15]:
		visit(i)
		var observer=car.position if driving else player.position
		prepare_still(observer)
		cycle.set_hour(21. if "--night" in OS.get_cmdline_user_args() else 16.)
		motion(.001,0,0,false,false)
		local_life(.001)
		for step in 90:local_life(1./60)
		print("TRAFFIC ",i," cars ",life.vehicles.size()," walkers ",life.walkers.size())
		for kind in 2:
			var group=life.vehicles if kind==0 else life.walkers
			if group.is_empty():continue
			var a=group[0]
			for candidate in group:
				if candidate.root.position.distance_to(observer)<a.root.position.distance_to(observer):a=candidate
			var pos=a.root.position
			var dir=a.forward if kind==0 else a.root.basis.z
			var lateral=Vector3.UP.cross(dir)
			var target=pos+Vector3.UP*.95
			var origin=pos+dir*(6.5 if kind==0 else 4.)+lateral*(3.25 if kind==0 else 1.65)+Vector3.UP*1.72
			var ray=PhysicsRayQueryParameters3D.create(target,origin,1)
			var hit=get_world_3d().direct_space_state.intersect_ray(ray)
			camera.position=origin if hit.is_empty() else hit.position+hit.normal*.15
			if camera.position.distance_to(target)>.05:camera.look_at(target)
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg(OS.get_environment("TMPDIR")+"/godot"+str(i)+"-"+str(kind)+".jpg",.94)
	get_tree().quit()

func sky_stills():
	for i in [0,6,8]:
		visit(i)
		var observer=car.position if driving else player.position
		prepare_still(observer)
		for hour in [14,18,22]:
			cycle.set_hour(hour)
			motion(.016,0,0,false,false)
			local_life(.016)
			camera.position=observer+Vector3.UP*2.7+car.basis.z*6.
			camera.look_at(observer+Vector3.UP*2.95)
			for j in 3:await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg(OS.get_environment("TMPDIR")+"/godot"+str(i)+"-"+str(hour)+".jpg",.94)
	get_tree().quit()

func drift_check():
	race()
	prepare_still(car.position)
	cycle.set_hour(20.)
	for frame in 130:
		motion(1./60,1 if frame>=15 else 0,1 if frame>=110 else 0,frame>=110,false)
		await get_tree().physics_frame
		if shots and frame in [12,90,129]:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg(OS.get_environment("TMPDIR")+"/godot11-"+str(frame)+".jpg",.94)
	print("DRIFT ",drift.origin," to ",car.position," slip ",drift.slip," gate count ",drift.passes," floor ",car.is_on_floor()," wall ",car.is_on_wall())
	var valid=car.is_on_floor() and drift.passes>0 and absf(drift.slip)>.17
	reset()
	return valid and not drift.active and chassis.visible and not drift.coupe.visible

func lap_check():
	race()
	prepare_still(car.position)
	var collisions=0
	var last_gate=0
	for frame in 2000:
		stream(car.position)
		var g=drift.gates[drift.passes%10]
		var delta=g[0]-car.position
		delta.y=0.
		var target=delta+g[1]*2.2
		var yaw=atan2(-target.x,-target.z)
		var turn=wrapf(yaw-car.rotation.y,-PI,PI)
		var desired=7.8 if absf(turn)<.6 else 5.1
		var throttle=clampf((desired-speed)*.7,-1.,1.)
		motion(1./60,throttle,clampf(-turn*2.35,-1.,1.),false,false)
		await get_tree().physics_frame
		if car.is_on_wall():
			collisions+=1
			if collisions==1:
				for k in car.get_slide_collision_count():
					var contact=car.get_slide_collision(k)
					print("Contact ",contact.get_collider().get_path()," ",contact.get_normal()," ",contact.get_position()," ",contact.get_collider_shape().shape)
		if drift.passes>last_gate:
			last_gate=drift.passes
			print("Gate ",last_gate," pos ",car.position," score ",drift.score," collisions ",collisions)
		if last_gate>=10 or collisions>10 or not drift.result.is_empty():break
	print("LAP ",last_gate," score ",drift.score," collisions ",collisions," pos ",car.position)
	return last_gate>=10 and collisions==0 and drift.score>0

func race_stills():
	race()
	prepare_still(car.position)
	for i in 4:
		cycle.set_hour([15,17,20,22][i])
		motion(.016,0,0,false,false)
		local_life(.016)
		if i in [1,2]:
			camera.position=car.to_global(Vector3(3.55,1.46,-4.8 if i==1 else 4.85))
			camera.look_at(car.position+Vector3.UP*.82)
		for j in 3:await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(OS.get_environment("TMPDIR")+"/godot11-"+str(i)+".jpg",.94)
	get_tree().quit()

func verify():
	if shots and "--racephotos" in OS.get_cmdline_user_args():
		await get_tree().physics_frame
		await race_stills()
		return
	if "--lap" in OS.get_cmdline_user_args():
		var ok_lap=await lap_check()
		get_tree().quit(0 if ok_lap else 1)
		return
	if "--drift" in OS.get_cmdline_user_args():
		var success=await drift_check()
		get_tree().quit(0 if success else 1)
		return
	if shots and "--skyshots" in OS.get_cmdline_user_args():
		await get_tree().physics_frame
		await sky_stills()
		return
	if shots and "--streetshots" in OS.get_cmdline_user_args():
		await get_tree().physics_frame
		await street_stills()
		return
	if shots and "--districtshots" in OS.get_cmdline_user_args():
		await district_stills()
		return
	if shots and "--railshots" in OS.get_cmdline_user_args():
		await rail_stills()
		return
	if test:
		await get_tree().physics_frame
		board(true)
		train.tick(5.)
		train.tick(.5)
		leave_train()
		if not train.riding or train.speed<=0.:
			get_tree().quit(1)
			return
		for dest in [1,0]:
			for i in 5500:
				train.tick(.1)
				if train.dwell>0 and train.destination!=dest:break
			if train.dwell<=0 or abs(train.distance-train.stations[dest])>.02:
				push_error("Missed station")
				get_tree().quit(1)
				return
			journey(1./60)
			leave_train()
			for i in 15:
				motion(1./60,0,0,false,false)
				await get_tree().physics_frame
			print("STATION ",dest," ",player.position," floor ",player.is_on_floor())
			if not player.is_on_floor() or not train.can_board(player.position):
				get_tree().quit(1)
				return
			interact()
			if not train.riding:
				get_tree().quit(1)
				return
		reset()
		var river_hit=bridge_at(bridge_check)
		if river_hit.is_empty() or absf(river_hit.position.y-bridge_check.y)>.15:
			push_error("Bridge surface test failed")
			get_tree().quit(1)
			return
		for i in range(1,district.STOPS.size()):
			visit(i)
			var start_point=car.position
			var cpu=0
			for step in 40:
				var tick=Time.get_ticks_usec()
				motion(1./60.,1.,0.,false,false)
				cpu+=Time.get_ticks_usec()-tick
				await get_tree().physics_frame
			var moved=start_point.distance_to(car.position)
			print("VISIT ",i," floor ",car.is_on_floor()," moved ",moved," motion us ",cpu/40.)
			if not driving or not car.is_on_floor() or moved<.4:
				get_tree().quit(1)
				return
		visit(0)
		cycle.set_hour(21)
		cycle.tick(.01,true,true)
		var lit=cycle.lamps[0].visible and cycle.beams[0].visible and cycle.night>.9
		cycle.set_hour(39)
		cycle.tick(.01,false,false)
		if not lit or cycle.lamps[0].visible or cycle.beams[0].visible:
			get_tree().quit(1)
			return
		quality(true)
		if block_material.get_shader_parameter("finishes") or foliage.is_empty() or foliage[0].visibility_range_end!=34 or get_viewport().msaa_3d!=Viewport.MSAA_DISABLED:
			get_tree().quit(1)
			return
		if not await settle(START):
			get_tree().quit(1)
			return
		quality(false)
		for key in ["roof_tiles","plaster_grain"]:
			var tex=block_material.get_shader_parameter(key)
			if not block_material.get_shader_parameter("finishes") or tex==null or tex.get_width()<128:
				get_tree().quit(1)
				return
		for point in [Vector3(667,0,-1665),Vector3(1125,0,553),Vector3(-860,0,730),Vector3(715,0,-850),Vector3(590,0,-150),Vector3(420,0,65),Vector3(175,0,-130),Vector3(-140,0,95),START]:
			if not await settle(point):
				get_tree().quit(1)
				return
	if shots:prepare_still(START)
	await get_tree().physics_frame
	for i in 12:
		motion(1./60,0,0,false,false)
		await get_tree().physics_frame
	print("START ",player.position," ",car.position," ",player.is_on_floor())
	if shots:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(OS.get_environment("TMPDIR")+"/godot0.jpg",.94)
		for pose in [[2311,1049,2350,1051,12,8],[10,16,5,12,17.7],[7,13,16,-4,21],[14,6,22,-4,21],[52,37,48,54,21],[18,-6,9,-26,21],[480,-125,528,-115,13],[430,106,435,82,16],[-392,202,-501,140,11,115],[-67,715,10,660,14,30],[54,648,160,590,12,17],[440,850,483,885,14,30],[-702,665,-681,688,13,35]]:
			cycle.set_hour(pose[4])
			district.visible=false
			motion(0.001,0,0,false,false)
			prepare_still(Vector3(pose[0],0,pose[1]))
			camera.position=on_floor(Vector3(pose[0],0,pose[1]))+Vector3.UP*(pose[5] if pose.size()>5 else 2.15)
			camera.look_at(on_floor(Vector3(pose[2],0,pose[3]))+Vector3.UP*3.1)
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg(OS.get_environment("TMPDIR")+"/godot"+str(pose[0])+".jpg",.94)
		prepare_still(car.position)
		interact()
		district.hide()
		cycle.set_hour(22)
		motion(1./60,0,0,false,false)
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(OS.get_environment("TMPDIR")+"/godot-drive.jpg",.94)
		district.show()
		motion(1./60,0,0,false,false)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(OS.get_environment("TMPDIR")+"/godot-map.jpg",.94)
		get_tree().quit()
		return
	interact()
	var origin=car.position
	for i in 170:
		motion(1./60,1,.12,false,false)
		await get_tree().physics_frame
	var rolling=abs(rotation_wheel)>.001 and steering<0 and wheels[0].rotation.y<0
	var travel=origin.distance_to(car.position)
	print("DRIVE ",driving," ",travel," ",car.position)
	var ok=driving and rolling and travel>10 and car.is_on_floor()
	for i in 115:
		motion(1./60,0,0,true,false)
		await get_tree().physics_frame
	ok=ok and absf(speed)<.01
	for i in 45:
		motion(1./60,-1,0,false,false)
		await get_tree().physics_frame
	ok=ok and speed < -1.
	for i in 20:
		motion(1./60,0,0,true,false)
		await get_tree().physics_frame
	interact()
	ok=ok and not driving and player.visible
	for i in 18:
		motion(1./60,1,0,false,false)
		await get_tree().physics_frame
	var mix_total=0.
	for i in 13:mix_total+=avatar.get_blend_shape_value(i)
	ok=ok and is_equal_approx(mix_total,1.)
	for i in 12:
		motion(1./60,0,0,false,false)
		await get_tree().physics_frame
	ok=ok and walk_weight==0.
	for i in 30:
		local_life(1./60)
		await get_tree().physics_frame
	print("Street population ",life.vehicles.size()," / ",life.walkers.size())
	ok=ok and not life.vehicles.is_empty() and not life.walkers.is_empty()
	var drift_ok=await drift_check()
	ok=ok and drift_ok
	print("CHECK ",ok)
	get_tree().quit(0 if ok else 1)
