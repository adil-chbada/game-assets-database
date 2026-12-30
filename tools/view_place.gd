extends Node
## Pictures of a place: godot --path . res://tools/view_place.tscn -- <id> <out folder> <day|night|inside> "x y z tx ty tz [fov]" ...
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var sea := a[2] == "sea"
	if sea: a[2] = "toon"
	var toon := a[2].begins_with("toon")
	var when: String = a[2].trim_prefix("toon") if a[2] != "toon" else "day"
	var we := WorldEnvironment.new()
	var e := Environment.new()
	var sky := Sky.new()
	var pm := PanoramaSkyMaterial.new()
	pm.panorama = load("res://planets/realistic/sky.hdr")
	pm.energy_multiplier = {"day": 1.0, "night": 0.05, "inside": 0.5}[when]
	sky.sky_material = pm
	e.sky = sky
	e.background_mode = Environment.BG_SKY
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = {"day": 0.9, "night": 0.6, "inside": 0.55}[when]
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 1.1
	e.ssao_enabled = true
	e.glow_enabled = true
	e.glow_intensity = 0.4
	if toon:
		e.background_mode = Environment.BG_COLOR
		e.background_color = {"day": Color("#a8d8f4"), "night": Color("#1c2342"), "inside": Color("#2a3040")}[when]
		e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		e.ambient_light_color = {"day": Color("#cfe0f6"), "night": Color("#6f7fb8"), "inside": Color("#c8d2ea")}[when]
		e.ambient_light_energy = {"day": 0.85, "night": 0.45, "inside": 0.6}[when]
		e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
		e.tonemap_exposure = 1.0
		e.fog_enabled = when != "inside"
		e.fog_light_color = e.background_color
		e.fog_density = 0.0008
		e.fog_sky_affect = 0.0
	if sea:
		e.background_color = Color("#1f83a8")
		e.ambient_light_color = Color("#5fb6d6")
		e.fog_light_color = Color("#1f83a8")
		e.fog_density = 0.028
	we.environment = e
	add_child(we)
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-46, 142, 0)
	s.light_color = Color("#fff0d8") if when != "night" else Color("#8fa8d8")
	s.light_energy = {"day": 1.9, "night": 0.12, "inside": 1.4}[when]
	if toon: s.light_energy = {"day": 1.35, "night": 0.25, "inside": 0.7}[when]
	s.shadow_enabled = true
	s.directional_shadow_max_distance = 90
	add_child(s)
	var p: Node3D = load("res://model_library/places/%s/%s.tscn" % [a[0], a[0]]).instantiate()
	add_child(p)
	var cam := Camera3D.new()
	add_child(cam)
	cam.current = true
	var i := 0
	for v: String in a.slice(3):
		var f := v.split_floats(" ")
		cam.fov = f[6] if f.size() > 6 else 62.0
		p.show_roof(f[1] < 8.0 or f.size() > 7)
		var from := Vector3(f[0], f[1], f[2])
		var to := Vector3(f[3], f[4], f[5])
		cam.look_at_from_position(from, to, Vector3.UP if absf((to - from).normalized().y) < 0.98 else Vector3.FORWARD)
		for k in 3: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg("%s/%s_%d.jpg" % [a[1], a[0], i], 0.88)
		print("%s %d: %d draws, %d triangles, %.0f MB" % [a[0], i, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])
		i += 1
	OS.kill(OS.get_process_id())
