extends SceneTree
var lib
var keys=[]
var expected={}
var results=[]
func _init():call_deferred("run")
func signature(key):
	var payload=PackedByteArray([64]);payload.append_array(key.to_ascii_buffer())
	var decoded=lib.decode_material(payload)
	if not decoded is Array or decoded[0]!=key:return "invalid"
	var img:Image=decoded[1]
	if img.is_empty():return "empty"
	var hash=HashingContext.new();hash.start(HashingContext.HASH_SHA256);hash.update(img.get_data())
	return "%dx%d:%s"%[img.get_width(),img.get_height(),hash.finish().hex_encode()]
func worker(worker_id):
	var mismatches=0
	for round_no in 3:
		for k in keys.size():
			var key=keys[(k*13+worker_id*7+round_no*11)%keys.size()]
			if signature(key)!=expected[key]:mismatches+=1
	results[worker_id]=mismatches
func run():
	lib=preload("res://assets.gd").new()
	var all=lib.map_index.keys();all.sort()
	for i in 64:keys.append(all[floori(i*float(all.size())/64.)])
	for key in keys:expected[key]=signature(key);assert(expected[key]!="invalid" and expected[key]!="empty")
	results.resize(4)
	var jobs=[]
	for i in 4:jobs.append(WorkerThreadPool.add_task(worker.bind(i)))
	# Meanwhile the main thread uploads different shared maps, exercising
	# both the map seek/read lock and concurrent weak-cache insert/prune.
	var held=[]
	for key in all:
		if key in keys:continue
		var payload=PackedByteArray([64]);payload.append_array(key.to_ascii_buffer())
		held.append(lib.material(payload))
		if held.size()==128:break
	assert(held.size()==128)
	for job in jobs:WorkerThreadPool.wait_for_task_completion(job)
	assert(results==[0,0,0,0],str(results))
	print("PASS concurrent packed map reads, ",4*3*keys.size()," exact image digests, ",keys.size()," distinct maps and ",held.size()," concurrent main uploads")
	quit()
