extends SceneTree

func _init():
	var count=0
	var depth_sum=0.
	for name_id in ["region","outer"]:
		var outer=name_id=="outer"
		var w=64 if outer else 128
		var d=48 if outer else 96
		var nx=50 if outer else 16
		var nz=40 if outer else 21
		var stride=nx*w+1
		var data=FileAccess.get_file_as_bytes("res://world/"+name_id+".fm").decompress(stride*(nz*d+1)*4,FileAccess.COMPRESSION_DEFLATE)
		var start=Time.get_ticks_usec()
		var bounds=preload("res://terrain_bounds.gd").new(name_id,data,nx*nz)
		print(name_id," bounds us ",Time.get_ticks_usec()-start)
		assert(bounds.heights.size()==nx*nz*2)
		var h=data.to_float32_array()
		for z in nz:
			for x in nx:
				if outer and z>=8 and z<29 and x<16:continue
				if not outer and x>=7 and x<14 and z>=7 and z<13:continue
				var box=bounds.box(z*nx+x)
				assert(box.size.x==128 and box.size.z==96)
				count+=1
				depth_sum+=box.size.y
				var lo=box.position.y
				var hi=box.end.y
				for row in range(maxi(0,z*d-1),mini(nz*d+1,(z+1)*d+2)):
					for col in range(maxi(0,x*w-1),mini(stride,(x+1)*w+2)):
						var y=h[row*stride+col]
						assert(lo<y and y<hi)
		var stale=preload("res://terrain_bounds.gd").new(name_id,PackedByteArray([1]),nx*nz)
		assert(stale.box(0).size.y==200)
	assert(count==1958)
	print("PASS bounds ",count," mean height ",depth_sum/count)
	quit()
