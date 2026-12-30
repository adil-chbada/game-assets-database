extends Node
## Pictures of the effects at their best moment: godot --path . --fixed-fps 30 res://tools/effect_sheet.tscn [-- id ...]
func _ready() -> void:
	var dir := "res://model_library/kits/effects/"
	var ps: Array = JSON.parse_string(FileAccess.get_file_as_string(dir + "kit.json")).pieces
	var only := OS.get_cmdline_user_args()
	if not only.is_empty(): ps = ps.filter(func(p: Dictionary) -> bool: return p.id in only)
	var S := 230
	var cols := mini(8, ps.size())
	var vp := SubViewport.new()
	vp.size = Vector2i(S, S)
	vp.own_world_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(vp)
	var we := WorldEnvironment.new()
	we.environment = Environment.new()
	we.environment.background_mode = Environment.BG_COLOR
	we.environment.background_color = Color("#3b4452")
	we.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	we.environment.ambient_light_color = Color("#8d99ad")
	vp.add_child(we)
	var g := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(60, 60)
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color("#59606b")
	pm.material = gm
	g.mesh = pm
	vp.add_child(g)
	var cam := Camera3D.new()
	cam.fov = 32
	vp.add_child(cam)
	var out := Image.create(cols * S, ceili(float(ps.size()) / cols) * (S + 18), false, Image.FORMAT_RGB8)
	out.fill(Color("#dfe4e8"))
	for i in ps.size():
		var p: Dictionary = ps[i]
		var n: Node3D = load(dir + "pieces/%s.scn" % p.id).instantiate()
		var z := Vector3(p.size[0], p.size[1], p.size[2])
		var mid: bool = not p.lasts and p.id not in ["explosion", "explosion_big", "water_splash", "confetti", "heal", "level_up", "magic_cast", "ice_cast", "dust_landing", "dust_step"]
		n.position.y = 1.0 if mid else 0.0
		vp.add_child(n)
		var c := Vector3(0, 1.0 if mid else z.y * 0.45, 0)
		cam.position = c + Vector3(0.75, 0.32, 1).normalized() * z.length() * (1.35 if z.x < 8 else 0.75)
		cam.look_at(c)
		var frames := 14 if p.lasts else maxi(2, int(p.seconds * 30.0 * (0.2 if p.id != "confetti" else 0.35)))
		if p.id == "muzzle_flash": frames = 1
		for k in frames: await get_tree().process_frame
		vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
		var im := vp.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		print(p.id, " ", Time.get_ticks_msec())
		out.blit_rect(im, Rect2i(0, 0, S, S), Vector2i(i % cols * S, i / cols * (S + 18)))
		n.free()
	out.save_jpg(ProjectSettings.globalize_path(dir + "pieces.jpg") if only.is_empty() else "/tmp/s/fx.jpg", 0.88)
	print("effects ", ps.size())
	OS.kill(OS.get_process_id())
