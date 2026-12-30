extends Node
## What the player would see: -- <out> glb:clip:moment ...
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var out := Image.create(420 * (a.size() - 1), 260, false, Image.FORMAT_RGB8)
	var vp := SubViewport.new()
	vp.size = Vector2i(420, 260)
	vp.own_world_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var we := WorldEnvironment.new()
	we.environment = Environment.new()
	we.environment.background_mode = Environment.BG_COLOR
	we.environment.background_color = Color("#8b95a3")
	we.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	we.environment.ambient_light_color = Color.WHITE
	we.environment.ambient_light_energy = 0.7
	vp.add_child(we)
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-50, 30, 0)
	vp.add_child(s)
	var cam := Camera3D.new()
	cam.fov = 70
	cam.near = 0.02
	vp.add_child(cam)
	for i in range(1, a.size()):
		var p := a[i].split(":")
		var g := GLTFDocument.new()
		var st := GLTFState.new()
		g.append_from_file(p[0], st)
		var m: Node3D = g.generate_scene(st)
		cam.add_child(m)
		var ap: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false)[0]
		for c in ap.get_animation_list():
			if c.trim_suffix("-loop") == p[1]:
				ap.play(c)
				ap.seek(ap.get_animation(c).length * float(p[2]), true)
				ap.pause()
		for k in 3: await RenderingServer.frame_post_draw
		var im := vp.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		out.blit_rect(im, Rect2i(0, 0, 420, 260), Vector2i((i - 1) * 420, 0))
		m.free()
	out.save_jpg(a[0], 0.88)
	print("done")
	get_tree().quit()
