extends Node
## Renders 4-angle QA contact sheets (Front | Right Side | Back | 3/4 Hero) to docs/qa_sheets/<id>.png
## Usage: godot --path . res://tools/visual_qa_sheets.tscn -- bull anime_zombie medieval_knight hoverbike speedboat stone_golem

func _ready() -> void:
	var out_dir := ProjectSettings.globalize_path("res://docs/qa_sheets")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var vp := SubViewport.new()
	vp.size = Vector2i(256, 256)
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)

	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#141d2e")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#dce4f5")
	env.ambient_light_energy = 0.85
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	we.environment = env
	vp.add_child(we)
	for l: Array in [[-38, 35, 1.6], [-18, -145, 0.7]]:
		var s := DirectionalLight3D.new()
		s.rotation_degrees = Vector3(l[0], l[1], 0)
		s.light_energy = l[2]
		vp.add_child(s)
	var cam := Camera3D.new()
	cam.fov = 28
	vp.add_child(cam)
	cam.current = true

	var only := OS.get_cmdline_user_args()
	if only.is_empty():
		only = PackedStringArray(["bull", "anime_zombie", "medieval_knight", "hoverbike", "speedboat", "stone_golem"])

	var angles := [
		Vector3(0.0, 0.14, 1.0).normalized(),       # Front (+Z)
		Vector3(1.0, 0.14, 0.0).normalized(),       # Right side (+X)
		Vector3(0.0, 0.14, -1.0).normalized(),      # Back (-Z)
		Vector3(0.62, 0.28, 0.82).normalized(),     # 3/4 Hero
	]

	for id: String in only:
		if not Lib.models.has(id) or Lib.is_set(id):
			continue
		var a := Actor.make(id)
		if a == null:
			continue
		vp.add_child(a)
		if a.ap:
			if a.has("walk"):
				a.play("walk", 0.0)
				a.ap.seek(0.25, true)
			else:
				a.ap.seek(0.3, true)
		var b := a.box()
		var r := maxf(b.size.length() * 0.52, 0.35)
		var c := b.get_center()
		var sheet := Image.create(256 * 4, 256, false, Image.FORMAT_RGBA8)
		for i in angles.size():
			cam.look_at_from_position(c + angles[i] * (r / sin(deg_to_rad(14.0))), c)
			for _f in 3:
				await RenderingServer.frame_post_draw
			var img := vp.get_texture().get_image()
			img.convert(Image.FORMAT_RGBA8)
			sheet.blit_rect(img, Rect2i(0, 0, 256, 256), Vector2i(i * 256, 0))
		sheet.save_png(out_dir.path_join("%s_qa.png" % id))
		print("Saved QA sheet: docs/qa_sheets/%s_qa.png" % id)
		a.free()
	OS.kill(OS.get_process_id())
