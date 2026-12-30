extends Node
## Looks at any GLB file before it goes in the library: godot --path . res://tools/peek.tscn -- <out.png> <file.glb> [clip:part:angle:zoom ...]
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
	we.environment.ambient_light_energy = 0.55
	vp.transparent_bg = false
	vp.size = Vector2i(320, 420)
	var args := OS.get_cmdline_user_args()
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	doc.append_from_file(args[1], st)
	var n := doc.generate_scene(st) as Node3D
	vp.add_child(n)
	var ap := Lib.anim_of(n)
	if ap: ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var b := AABB()
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): b = b.merge(mi.global_transform * mi.get_aabb())
	var pics: Array[Image] = []
	for v: String in args.slice(2):
		var p := v.split(":")
		if ap and p[0] != "":
			var c := p[0] if ap.has_animation(p[0]) else p[0] + "-loop"
			if ap.has_animation(c):
				ap.play(c, 0.0)
				ap.seek(ap.get_animation(c).length * float(p[1]), true)
			else: print("no clip ", p[0], " in ", ap.get_animation_list())
		var c := Vector3(0, b.end.y * 0.5, 0)
		var r := b.end.y * 0.56
		if p.size() > 3 and p[3] == "face":
			c.y = b.end.y * 0.915
			r = b.end.y * 0.10
		elif p.size() > 3: r *= float(p[3])
		var ang := deg_to_rad(float(p[2]))
		cam.look_at_from_position(c + Vector3(sin(ang), 0.1, cos(ang)).normalized() * r / sin(deg_to_rad(13.0)), c)
		for i in 3: await RenderingServer.frame_post_draw
		pics.append(vp.get_texture().get_image())
	var w := mini(pics.size(), 8)
	var sheet := Image.create(320 * w, 420 * ceili(pics.size() / 8.0), false, pics[0].get_format())
	for i in pics.size(): sheet.blit_rect(pics[i], Rect2i(0, 0, 320, 420), Vector2i(320 * (i % 8), 420 * (i / 8)))
	sheet.save_png(args[0])
	OS.kill(OS.get_process_id())
