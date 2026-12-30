extends SceneTree
## Builds the ready material of every shared surface: godot --headless --path . -s tools/make_materials.gd
const ROOT := "res://model_library/materials/"

func _init() -> void:
	var n := 0
	for id: String in JSON.parse_string(FileAccess.get_file_as_string(ROOT + "materials.json")):
		var d := ROOT + id + "/"
		var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(d + "material.json"))
		var from: String = j.base if j.base != "" else id
		var b := ROOT + from + "/" + from
		var m := StandardMaterial3D.new()
		m.resource_name = id
		m.albedo_texture = load(d + id + "_color.jpg")
		m.normal_enabled = true
		m.normal_texture = load(b + "_normal.jpg")
		m.roughness_texture = load(b + "_orm.jpg")
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		if j.metallic:
			m.metallic = 1.0
			m.metallic_texture = load(b + "_orm.jpg")
			m.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE
		# UVs of floors and walls are in metres, so one picture covers as many metres as it did in the real world
		if j.metres > 0.0:
			m.uv1_scale = Vector3.ONE / float(j.metres)
		m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		ResourceSaver.save(m, d + id + ".tres")
		n += 1
	var g := StandardMaterial3D.new()
	g.resource_name = "glass_dark"
	g.albedo_color = Color(0.05, 0.07, 0.09)
	g.roughness = 0.12
	g.metallic_specular = 0.8
	DirAccess.make_dir_recursive_absolute(ROOT + "glass_dark")
	ResourceSaver.save(g, ROOT + "glass_dark/glass_dark.tres")
	# plain ones, made here: cloth, paint, water, lamps
	for x: Array in [["cloth_red", "#8e2f27", 0.95], ["cloth_green", "#47654a", 0.95], ["cloth_cream", "#cdbb95", 0.95], ["cloth_blue", "#3d5a7c", 0.95], ["cloth_ochre", "#b9822f", 0.95], ["paint_white", "#d8d8d2", 0.8], ["paint_yellow", "#d3a52c", 0.8], ["paint_black", "#17181a", 0.7], ["paint_red", "#8f2a22", 0.6], ["paint_green", "#3b5a45", 0.6], ["steel", "#8b9096", 0.35], ["rail", "#6d6a66", 0.4], ["toon_grass", "#7dbb55", 0.95], ["toon_grass_dark", "#5b9a4b", 0.95], ["toon_sand", "#ecd39a", 0.95], ["toon_earth", "#a9784f", 0.95], ["toon_snow", "#d9e4ef", 0.8], ["toon_stone", "#9aa2ae", 0.9], ["toon_dark", "#3a3f4d", 0.9], ["toon_road", "#8d94ad", 0.9], ["toon_pave", "#b4bbc9", 0.9], ["toon_red_sand", "#d98a63", 0.95], ["toon_water", "#4fb4dd", 0.15]]:
		var c := StandardMaterial3D.new()
		c.resource_name = x[0]
		c.albedo_color = Color(String(x[1]))
		c.roughness = x[2]
		if x[0] in ["steel", "rail"]: c.metallic = 0.9
		if String(x[0]).begins_with("cloth"):
			c.cull_mode = BaseMaterial3D.CULL_DISABLED
			c.normal_enabled = true
			c.normal_texture = load(ROOT + "carpet/carpet_normal.jpg")
			c.normal_scale = 0.35
			c.backlight_enabled = true
			c.backlight = Color(String(x[1])) * 0.55
		DirAccess.make_dir_recursive_absolute(ROOT + x[0])
		ResourceSaver.save(c, ROOT + "%s/%s.tres" % [x[0], x[0]])
		n += 1
	for x: Array in [["lamp_warm", "#ffd9a0", 3.0], ["lamp_white", "#eaf2ff", 3.0], ["lamp_red", "#ff5040", 2.0], ["lamp_green", "#59ff8f", 2.0], ["lamp_blue", "#58b8ff", 2.0]]:
		var c := StandardMaterial3D.new()
		c.resource_name = x[0]
		c.albedo_color = Color(String(x[1]))
		c.emission_enabled = true
		c.emission = Color(String(x[1]))
		c.emission_energy_multiplier = x[2]
		DirAccess.make_dir_recursive_absolute(ROOT + x[0])
		ResourceSaver.save(c, ROOT + "%s/%s.tres" % [x[0], x[0]])
		n += 1
	for x: Array in [["terrain_forest", "forest_floor", "dirt", "rock_wall", Color(0.47, 0.58, 0.42), Color(0.56, 0.58, 0.46), Color(0.75, 0.66, 0.55), Color(1.5, 1.9, 2.4), 0.0],
		["terrain_field", "grass_field", "dirt", "rock_wall", Color("#a9cf96"), Color("#efe3bc"), Color("#e8d8c4"), Color(1.5, 1.9, 2.4), 0.0],
		["terrain_desert", "sand", "rocky_ground", "rock_wall", Color("#f3d2a4"), Color("#e6b98a"), Color(1.15, 1.35, 1.45), Color(1.55, 1.75, 1.95), 0.0],
		["terrain_shore", "sand", "grass_field", "rock_wall", Color("#fff0d4"), Color("#f2dcb8"), Color("#c2cf95"), Color(1.5, 1.9, 2.4), 1.0],
		["terrain_snow", "snow", "gravel", "rock_wall", Color.WHITE, Color("#e8f0fa"), Color("#c8ccd4"), Color(1.6, 2.3, 3.6), 0.0]]:
		var t := ShaderMaterial.new()
		t.resource_name = x[0]
		t.shader = load("res://model_library/shared/terrain.gdshader")
		for q: Array in [["ground_c", x[1], "color"], ["ground_n", x[1], "normal"], ["path_c", x[2], "color"], ["path_n", x[2], "normal"], ["rock_c", x[3], "color"]]:
			t.set_shader_parameter(q[0], load(ROOT + "%s/%s_%s.jpg" % [q[1], q[1], q[2]]))
		t.set_shader_parameter("ground_tint", x[4])
		t.set_shader_parameter("other_tint", x[5])
		t.set_shader_parameter("path_tint", x[6])
		t.set_shader_parameter("rock_tint", x[7])
		t.set_shader_parameter("wet", x[8])
		DirAccess.make_dir_recursive_absolute(ROOT + x[0])
		ResourceSaver.save(t, ROOT + "%s/%s.tres" % [x[0], x[0]])
		n += 1
	var gl := StandardMaterial3D.new()
	gl.resource_name = "glass_clear"
	gl.albedo_color = Color(0.75, 0.86, 0.88, 0.16)
	gl.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	gl.roughness = 0.05
	gl.cull_mode = BaseMaterial3D.CULL_DISABLED
	DirAccess.make_dir_recursive_absolute(ROOT + "glass_clear")
	ResourceSaver.save(gl, ROOT + "glass_clear/glass_clear.tres")
	n += 1
	var w := ShaderMaterial.new()
	w.resource_name = "water"
	w.shader = load("res://model_library/shared/water.gdshader")
	DirAccess.make_dir_recursive_absolute(ROOT + "water")
	ResourceSaver.save(w, ROOT + "water/water.tres")
	print("materials: ", n + 2)
	quit()

## Surfaces called "mat:<id>" take the shared material of that name.
static func dress(n: Node) -> int:
	var k := 0
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(s)
			if m and m.resource_name.begins_with("mat:"):
				var id := m.resource_name.substr(4)
				mi.set_surface_override_material(s, load(ROOT + id + "/" + id + ".tres"))
				k += 1
	return k
