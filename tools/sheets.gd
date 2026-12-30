extends Node
## One row of views per model, to look at them all: godot --path . res://tools/sheets.tscn -- <folder> <kinds, eras or ids>
func _ready() -> void:
	var vp := SubViewport.new()
	vp.size = Vector2i(320, 320)
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var we := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0, 0, 0, 0)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("#d5dcec")
	e.ambient_light_energy = 0.8
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	we.environment = e
	vp.add_child(we)
	for l: Array in [[-38, 32, 1.7], [-12, -140, 0.7]]:
		var s := DirectionalLight3D.new()
		s.rotation_degrees = Vector3(l[0], l[1], 0)
		s.light_energy = l[2]
		vp.add_child(s)
	var cam := Camera3D.new()
	cam.fov = 26
	vp.add_child(cam)
	cam.current = true
	we.environment.background_color = Color("#8b95a3")
	vp.transparent_bg = false
	vp.size = Vector2i(240, 288)
	var args := OS.get_cmdline_user_args()
	for id in Lib.order:
		var d: Dictionary = Lib.models[id]
		if not (id in args or d.kind in args or d.kind + "." + d.style in args or d.era in args): continue
		var a := Actor.make(id)
		vp.add_child(a)
		var b := a.box()
		var row: Array[Image] = []
		var views := []
		var still := a.ap == null
		var h: float = d.height
		for ang: float in [0.0, 40.0, 90.0, 180.0]: views.append(["idle", 0.3, ang, 1.0])
		if d.kind == "people" or d.kind == "creatures" and not still: views.append(["idle", 0.3, 20.0, 0.0])
		if not still:
			for c: Array in [["walk", 0.0], ["walk", 0.25], ["walk", 0.5], ["run", 0.0], ["run", 0.25], ["run", 0.5], ["attack", 0.4], ["sit", 0.5]]:
				if a.has(c[0]): views.append([c[0], c[1], 65.0, 1.0])
		while views.size() > 13: views.pop_back()
		for w: Array in views:
			if a.ap and a.has(w[0]):
				a.ap.play(w[0], 0.0)
				a.ap.seek(a.ap.get_animation(w[0]).length * w[1], true)
				a.ap.pause()
			var c := b.get_center()
			if d.kind in ["people", "creatures", "machines"] and not still: c.x = 0.0
			var r := maxf(b.size.y * 0.56, b.size.z * 0.62 if d.kind != "people" else 0.0)
			if w[3] == 0.0:
				c = Vector3(0, h * (0.92 if d.style != "cartoon" else 0.78), 0)
				r = h * (0.12 if d.style != "cartoon" else 0.3)
			var dir := Vector3(sin(deg_to_rad(w[2])), 0.12, cos(deg_to_rad(w[2]))).normalized()
			cam.look_at_from_position(c + dir * r / sin(deg_to_rad(13.0)), c)
			for i in 2: await RenderingServer.frame_post_draw
			row.append(vp.get_texture().get_image())
		var sheet := Image.create(240 * row.size(), 288, false, row[0].get_format())
		for i in row.size(): sheet.blit_rect(row[i], Rect2i(0, 0, 240, 288), Vector2i(240 * i, 0))
		sheet.save_png(args[0].path_join(id + ".png"))
		a.free()
	print("sheets done")
	OS.kill(OS.get_process_id())
