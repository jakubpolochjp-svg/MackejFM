extends SceneTree

# Compare the real source buffers byte for byte, including the alpha contract.
func _init():
	var lib=preload("res://assets.gd").new()
	var rows=JSON.parse_string(FileAccess.get_file_as_string("res://world/houses.fm"))
	rows.append_array(JSON.parse_string(FileAccess.get_file_as_string("res://world/neighborhood.fm")))
	var surfaces=0
	var vertices=0
	var old_us=0
	var new_us=0
	var stream=StreamPeerBuffer.new()
	for row in rows:
		var id:String=row[0]
		var path="model_"+id if id.begins_with("AUX.") else id
		var bytes=FileAccess.get_file_as_bytes("res://world/"+path+".fm")
		stream.data_array=bytes.slice(8).decompress(bytes.decode_u32(0),FileAccess.COMPRESSION_DEFLATE)
		stream.seek(0)
		for part in bytes.decode_u32(4):
			lib.read(stream)
			lib.read(stream)
			var rgba=lib.read(stream)
			var start=Time.get_ticks_usec()
			var expected=PackedColorArray()
			expected.resize(rgba.size()>>2)
			for j in expected.size():
				expected[j]=Color8(rgba[4*j],rgba[4*j+1],rgba[4*j+2])
			var mid=Time.get_ticks_usec()
			var actual=lib.vertex_colors(rgba)
			old_us+=mid-start
			new_us+=Time.get_ticks_usec()-mid
			assert(expected.to_byte_array()==actual.to_byte_array(),id)
			vertices+=actual.size()
			surfaces+=1
			for i in 3:lib.read(stream)
	for size in [0,1,63,64,256,16384,16385,150003]:
		var data=PackedByteArray()
		data.resize(size*4)
		for i in data.size():data[i]=(i*113+(i>>2))%256
		var saved=data.duplicate()
		var result=lib.vertex_colors(data)
		assert(data==saved and result.size()==size)
		for i in size:assert(result[i]==Color8(data[4*i],data[4*i+1],data[4*i+2]))
	print("PASS vertex colors ",rows.size()," buildings ",surfaces," surfaces ",vertices," vertices old_us ",old_us," new_us ",new_us)
	quit()
