extends RefCounted
# All ground shaders use one upload. The mask is linear data, not sRGB.
static var coefficients:ImageTexture
static func bind_ground(material:ShaderMaterial):
	if coefficients==null:
		var image=Image.new()
		var status=image.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/street_detail.fm"))
		if status!=OK or image.generate_mipmaps()!=OK:
			push_error("Street material could not be decoded")
			return
		coefficients=ImageTexture.create_from_image(image)
	material.set_shader_parameter("street_detail",coefficients)

static var centers={}
static func bind_center(material:ShaderMaterial,city:String):
	if not centers.has(city):
		var image=Image.new()
		if image.load_png_from_buffer(FileAccess.get_file_as_bytes("res://world/"+city+"_shade.fm"))!=OK:return
		if image.generate_mipmaps()!=OK:return
		centers[city]=ImageTexture.create_from_image(image)
	material.set_shader_parameter("center_relief",centers[city])
	material.set_shader_parameter("center_origin",Vector2(16,0) if city=="frydek" else Vector2(-453,1143))
