extends Node
## Looks at fresh glb files before they enter the library: -- <out.png> <columns> path[:clip:moment:angle] ...
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var cols := int(a[1])
	var vp := SubViewport.new()
	vp.size = Vector2i(260, 260)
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
	we.environment.ambient_light_energy = 0.8
	vp.add_child(we)
	for l: Array in [[-38, 32, 1.7], [-12, -140, 0.7]]:
		var s := DirectionalLight3D.new()
		s.rotation_degrees = Vector3(l[0], l[1], 0)
		s.light_energy = l[2]
		vp.add_child(s)
	var cam := Camera3D.new()
	cam.fov = 26
	vp.add_child(cam)
	var n := a.size() - 2
	var out := Image.create(cols * 260, ceili(float(n) / cols) * 260, false, Image.FORMAT_RGB8)
	for i in n:
		var p := a[i + 2].split(":")
		var g := GLTFDocument.new()
		var st := GLTFState.new()
		if g.append_from_file(p[0], st) != OK: continue
		var m: Node3D = g.generate_scene(st)
		vp.add_child(m)
		var b := AABB()
		var first := true
		for x: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
			var q := x.get_aabb()
			b = q if first else b.merge(q)
			first = false
		var ap: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false).pop_front()
		if ap and p.size() > 2:
			for c in ap.get_animation_list():
				if c.trim_suffix("-loop") == p[1]:
					ap.play(c, 0.0)
					ap.seek(ap.get_animation(c).length * float(p[2]), true)
					ap.pause()
		var c := b.get_center()
		var r := b.size.length() * 0.5
		var dir := Vector3(0, 0.22, 1).rotated(Vector3.UP, deg_to_rad(float(p[3]) if p.size() > 3 else 40.0)).normalized()
		cam.global_position = c + dir * r / tan(deg_to_rad(13)) * 0.86
		cam.near = r * 0.05
		cam.look_at(c)
		for k in 3: await RenderingServer.frame_post_draw
		var im := vp.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		out.blit_rect(im, Rect2i(0, 0, 260, 260), Vector2i(i % cols, i / cols) * 260)
		m.free()
	out.save_jpg(a[0], 0.85)
	print("done ", n)
	get_tree().quit()
