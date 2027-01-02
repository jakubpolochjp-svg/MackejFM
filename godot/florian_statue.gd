extends RefCounted
# Reassemble the group that the original HTML props exporter skipped.
# The waved standard is already in props.fm. Coordinates follow fig in
# Frydek-Mistek.html, with its -90 degree turn relative to the pedestal.
var batch=SurfaceTool.new()

func oval(p,r):
	var sphere=SphereMesh.new()
	sphere.radius=1.
	sphere.height=2.
	sphere.radial_segments=12
	sphere.rings=7
	batch.append_from(sphere,0,Transform3D(Basis.IDENTITY.scaled(r),p))

func pole(a,b,r,s):
	var tube=CylinderMesh.new()
	tube.bottom_radius=r
	tube.top_radius=s
	tube.height=a.distance_to(b)
	tube.radial_segments=9
	tube.rings=0
	var rot=Basis(Quaternion(Vector3.UP,(b-a).normalized()))
	batch.append_from(tube,0,Transform3D(rot,(a+b)*.5))

func install(game,center):
	batch.begin(Mesh.PRIMITIVE_TRIANGLES)
	for row in [
		[-.17,2.55,.13,.115,.12,.19],[.16,2.55,.04,.11,.11,.16],
		[0,3.06,0,.265,.36,.175],[0,3.37,.015,.25,.27,.15],
		[-.01,3.69,.035,.115,.17,.12],[-.012,3.78,.007,.13,.13,.127],
		[0,3.68,.145,.043,.041,.046],[-.38,3.01,.23,.069,.073,.064],
		[.36,3.57,.22,.07,.07,.066]]:
		oval(Vector3(row[0],row[1],row[2]),Vector3(row[3],row[4],row[5]))
	pole(Vector3(-.17,2.56,.065),Vector3(-.13,3.01,.015),.09,.12)
	pole(Vector3(.16,2.55,-.03),Vector3(.15,3.04,.02),.086,.12)
	pole(Vector3(-.018,3.85,-.011),Vector3(-.018,4.08,-.055),.067,0.)
	pole(Vector3(-.22,3.46,-.02),Vector3(-.34,3.18,.13),.073,.1)
	pole(Vector3(-.34,3.18,.13),Vector3(-.37,3.02,.23),.065,.073)
	pole(Vector3(.21,3.46,0),Vector3(.33,3.27,.11),.074,.095)
	pole(Vector3(.33,3.27,.11),Vector3(.36,3.56,.22),.065,.076)
	for k in 8:
		var u=(k-3.5)/3.5
		pole(Vector3(u*.19,3.56,-.11),Vector3(u*.32,2.57+absf(u)*.18,-.21+.034*cos(k)),.035,.068)
	pole(Vector3(.35,2.46,.22),Vector3(.38,4.36,.22),.018,.021)
	var plinth=BoxMesh.new()
	plinth.size=Vector3(1.01,.1,1.04)
	batch.append_from(plinth,0,Transform3D(Basis.IDENTITY,Vector3(0,2.44,0)))
	for x in [-1,1]:
		for z in [-1,1]:
			pole(Vector3(.38*z,1.82,-.36*x),Vector3(.65*z,1.8,-.36*x),.032,.027)
	var cast=StandardMaterial3D.new()
	cast.albedo_color=Color("504f49")
	cast.metallic=.55
	cast.roughness=.53
	batch.set_material(cast)
	var figure=MeshInstance3D.new()
	figure.name="FlorianCast"
	figure.mesh=batch.commit()
	figure.position=Vector3(center.x,1.524,center.y)
	figure.rotation.y=-PI*.5
	figure.visibility_range_end=108.
	game.add_child(figure)
