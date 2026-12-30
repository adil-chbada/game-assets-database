extends Node
## People with something in the hand: godot --path . res://tools/hold_view.tscn -- <out.png> <person>:<thing>[:clip] ...
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var vp := SubViewport.new()
	vp.size = Vector2i(260, 300)
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var we := WorldEnvironment.new()
	we.environment = Environment.new()
	we.environment.background_mode = Environment.BG_COLOR
	we.environment.background_color = Color("#8b95a3")
	we.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	we.environment.ambient_light_color = Color("#d5dcec")
	we.environment.ambient_light_energy = 0.7
	vp.add_child(we)
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-38, 32, 0)
	vp.add_child(s)
	var cam := Camera3D.new()
	cam.fov = 26
	vp.add_child(cam)
	var sheet := Image.create(260 * 5, 300 * (a.size() - 1), false, Image.FORMAT_RGBA8)
	for r in range(1, a.size()):
		var w := a[r].split(":")
		var p: Node3D = load(Lib.scene_path(w[0])).instantiate()
		vp.add_child(p)
		if LibraryHold.tool(p, load(Lib.scene_path(w[1]))) == null: print("no hand ", w[0])
		var ap := Lib.anim_of(p)
		ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		var H := 1.75
		for m: MeshInstance3D in p.find_children("*", "MeshInstance3D", true, false): if not m.get_parent() is Node3D or not String(m.owner.name if m.owner else &"").contains("Tool"): H = maxf(0.3, (m.global_transform * m.get_aabb()).end.y) if m.skin else H
		var shots := [["idle", 0.0, 35.0], ["idle", 0.0, 90.0], [w[2] if w.size() > 2 else "attack", 0.25, 35.0], [w[2] if w.size() > 2 else "attack", 0.45, 35.0], [w[2] if w.size() > 2 else "attack", 0.65, 35.0]]
		for i in shots.size():
			var c: String = shots[i][0]
			if not ap.has_animation(c): c += "-loop"
			if ap.has_animation(c):
				ap.play(c, 0.0)
				ap.seek(ap.get_animation(c).length * float(shots[i][1]), true)
			var g := deg_to_rad(shots[i][2])
			var at := Vector3(0, H * 0.52, 0)
			cam.look_at_from_position(at + Vector3(sin(g), 0.12, cos(g)).normalized() * H * 0.72 / sin(deg_to_rad(13.0)), at)
			for k in 3: await RenderingServer.frame_post_draw
			var img := vp.get_texture().get_image()
			img.convert(Image.FORMAT_RGBA8)
			sheet.blit_rect(img, Rect2i(0, 0, 260, 300), Vector2i(260 * i, 300 * (r - 1)))
		p.free()
	sheet.save_png(a[0])
	OS.kill(OS.get_process_id())
