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
