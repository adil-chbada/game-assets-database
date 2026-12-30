extends Node
## A picture list of every piece in a kit, with names and a person's height for size.
## godot --path . --resolution 1600x1000 res://tools/kit_sheet.tscn -- id ...
func _ready() -> void:
	var we := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("#dfe4e8")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("#cfd9e6")
	e.ambient_light_energy = 0.75
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 1.25
	we.environment = e
	add_child(we)
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-50, 40, 0)
	s.light_energy = 1.7
	add_child(s)
	var cam := Camera3D.new()
	add_child(cam)
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.far = 400
	var b := Basis.from_euler(Vector3(deg_to_rad(-24), deg_to_rad(32), 0))
	# "top:<word>|<word>" as the first name looks from above (up is -z) at the pieces with that word, for building maps
	var top := ""
	if OS.get_cmdline_user_args()[0].begins_with("top:"):
		top = OS.get_cmdline_user_args()[0].substr(4)
		b = Basis.from_euler(Vector3(deg_to_rad(-90), 0, 0))
	for id: String in OS.get_cmdline_user_args().slice(1 if top != "" else 0):
		var dir := "res://model_library/kits/" + id
		var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "/kit.json"))
		var ps: Array = info.pieces
		if top != "":
			ps = ps.filter(func(p: Dictionary) -> bool: return Array(top.split("|")).any(func(w: String) -> bool: return w in p.id))
		var wide := 1.6
		var cols := clampi(int(ceilf(sqrt(ps.size() * wide * 1.15))), 6, 22)
		var rows := int(ceilf(float(ps.size()) / cols))
		var holder := Node3D.new()
		add_child(holder)
		for i in ps.size():
			var p: Dictionary = ps[i]
			var n: Node3D = load(dir + "/pieces/%s.scn" % p.id).instantiate()
			var z := Vector3(p.size[0], p.size[1], p.size[2])
			var f := 0.98 / maxf(0.01, maxf(z.length() * 0.86, 0.01))
			if top != "": f = 0.88 / maxf(z.x, z.z)
			var at := b * Vector3((i % cols) - cols * 0.5 + 0.5, (rows * 0.5 - 0.5 - i / cols) * 1.15 + 0.1, 0)
			n.scale = Vector3.ONE * f
			n.position = at - Vector3(p.at[0], p.low + z.y * 0.5, p.at[1]) * f
			holder.add_child(n)
			var l := Label3D.new()
			l.text = p.id
			l.font_size = 22
			l.pixel_size = 0.0042 if String(p.id).length() < 22 else 0.0042 * 22.0 / String(p.id).length()
			l.modulate = Color("#20262c")
			l.outline_size = 0
			l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			l.position = b * Vector3((i % cols) - cols * 0.5 + 0.5, (rows * 0.5 - 0.5 - i / cols) * 1.15 - 0.52, 40)
			if top != "": l.text = str(p.id, " ", p.size[0], "x", p.size[2], "\n", p.at[0], ",", p.at[1])
			holder.add_child(l)
		var h := rows * 1.15 + 0.3
		get_window().size = Vector2i(1600, clampi(int(1600.0 * h / (cols + 0.3)), 300, 1500))
		cam.keep_aspect = Camera3D.KEEP_WIDTH
		cam.size = cols + 0.3
		cam.global_transform = Transform3D(b, b * Vector3(0, 0, 100))
		for k in 4: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path(dir + "/pieces.jpg") if top == "" else "/tmp/s/top_%s.jpg" % id, 0.86)
		print(id, " ", ps.size())
		holder.queue_free()
		await get_tree().process_frame
	OS.kill(OS.get_process_id())
