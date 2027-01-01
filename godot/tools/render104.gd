extends SceneTree
# Visual regression in the real game scene; actual fixed street cameras,
# original detail, source AO, shadows retained. No user desktop capture.
func _init():call_deferred("run")
func shot(folder,name):
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image()
	assert(not img.is_empty() and img.save_png(folder+"/"+name+".png")==OK)
	print("CAPTURE ",name)
func run():
	var g=load("res://main.tscn").instantiate()
	root.add_child(g);await physics_frame
	g.busy=true;g.life.set_population_enabled(false);g.cycle.set_hour(15.366)
	g.district.hide();g.player.hide();g.hud.hide();g.hint.hide();g.task_hud.hide()
	var folder=OS.get_environment("FM_VISUAL_QA")
	assert(DisplayServer.get_name()!="headless" and not folder.is_empty() and DirAccess.dir_exists_absolute(folder),"Set FM_VISUAL_QA to an existing output directory and use a graphics renderer")
	var poses=[[1334, 744, 1386, 762], [1615, 632, 1653, 592], [2422.3903999999993, 1028.7792, 2452.72, 1023.56], [2422.11, 1052.26, 2417.96, 1027.68], [2283.23, 1036.61, 2287.36, 1061.2], [2385, 1090, 2426, 1102], [2355.8515999999995, 1080.9728, 2385.89, 1080.76], [1938.4876, 1017.6075999999999, 1943.55, 1045.07], [1989.03, 1024.37, 1993.22, 1048.95], [1988.4727999999998, 1039.6283999999998, 1988.82, 1067.55], [1087.1483999999998, 746.3, 1115.07, 745.74], [1755.73, 983.87, 1731.23, 988.51], [2382.2484000000004, 1066.4232000000002, 2359.21, 1092.9], [1278.2967999999998, 1082.4651999999996, 1291.86, 1106.87], [1458, 1093, 1421.16, 1074.95], [1458, 1093, 1420.9, 1096.48], [1458, 1093, 1420.73, 1117.93], [1149.9396, 590.2492, 1177.85, 589.23], [1006.9408000000001, 1116.9684000000002, 1004.32, 1089.17], [1704.49, 1103.44, 1698.07, 1127.54], [1998.0136, 1110.2688, 2001.06, 1142.2], [2019.87, 1128.18, 2022.59, 1156.69], [2043.39, 1142.76, 2046.2, 1171.68], [2163.7, 803.7, 2139.65, 810.25], [2104.4684, 1126.1992000000002, 2101.31, 1155.42], [1797.2948000000004, 726.1547999999999, 1770.65, 734.51], [1771.32, 711.54, 1778.8, 735.33], [1887.88, 703.29, 1895.48, 727.04], [1895.2979999999998, 702.67, 1903.81, 729.27], [1904.48, 707.88, 1912.08, 731.63], [1911.708, 707.3, 1920.22, 733.9], [1901.8712, 744.6120000000001, 1928.46, 736.1], [1998.0972000000002, 1189.0224, 2026.03, 1189.0], [2204.0, 785.53, 2174.26, 796.49], [2071.1828, 1198.5588, 2043.25, 1198.57], [2012.7284000000002, 1230.0348, 2040.65, 1229.99], [2033.7852, 1198.7484000000002, 2033.83, 1226.67], [2027.12, 1198.59, 2027.1, 1223.52], [2020.41, 1195.4, 2020.39, 1220.33], [2013.42, 1192.19, 2013.66, 1217.13], [2007.0396000000003, 1186.0584, 2006.95, 1213.98], [2000.2524, 1182.8783999999998, 2000.23, 1210.8], [1993.5424, 1179.6883999999998, 1993.52, 1207.61], [1986.83, 1179.56, 1986.81, 1204.49],[-102,906,-142,890],[-127,920,-150,955],[-166,986,-151,955]]
	print("shadow defaults ",g.sun.shadow_bias," ",g.sun.shadow_normal_bias," ",g.sun.directional_shadow_mode)
	for i in [44,45,46,1]+range(2,44)+[0]:
		var pose=poses[i]
		g.cycle.set_hour(9.0 if i in [0,1,2,4,8,9] else 15.366)
		var eye=Vector3(pose[0],0,pose[1])
		g.prepare_still(eye)
		g.player.position=g.on_floor(eye)+Vector3.DOWN*20
		g.camera.position=g.on_floor(eye)+Vector3.UP*(17. if i in [0,1,5,10,14,15,16,17,44,45,46] else 8.)
		g.camera.look_at(g.on_floor(Vector3(pose[2],0,pose[3]))+Vector3.UP*(8. if i in [0,10,14,15,16,17,44,45,46] else 3.) )
		await shot(folder,str(i)+"street")
		if i in [1,4]:
			g.quality(true)
			await shot(folder,str(i)+"performance")
			g.quality(false)
	print("PASS street models")
	g.queue_free()
	await process_frame
	quit()
