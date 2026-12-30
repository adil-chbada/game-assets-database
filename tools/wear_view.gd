extends Node
## People wearing things: godot --path . res://tools/wear_view.tscn -- <out.png> <person>:<piece>[+<piece>][:angle] ...
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var vp := SubViewport.new()
	vp.size = Vector2i(230, 260)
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
	var n := a.size() - 1
	var sheet := Image.create(230 * 6, 260 * ceili(n / 6.0), false, Image.FORMAT_RGBA8)
	for r in n:
		var w := a[r + 1].split(":")
		var p: Node3D = load(Lib.scene_path(w[0])).instantiate()
		vp.add_child(p)
		var back := false
		for x in w[1].split("+"):
			if LibraryHold.wear(p, load("res://model_library/kits/wear/pieces/%s.scn" % x)) == null: print("does not fit ", w[0], " ", x)
			back = back or x.begins_with("back_")
		var ap := Lib.anim_of(p)
		ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		var c := "idle" if ap.has_animation("idle") else "idle-loop"
		ap.play(c, 0.0)
		ap.seek(0.0, true)
		await get_tree().process_frame
		var sk: Skeleton3D = p.find_children("*", "Skeleton3D", true, false)[0]
		var at := (sk.global_transform * sk.get_bone_global_pose(maxi(sk.find_bone("Head"), sk.find_bone("head")))).origin
		var H := at.y
		var top := H * 1.1
		for m: MeshInstance3D in p.find_children("*", "MeshInstance3D", true, false): if m.skin: top = maxf(top, (m.global_transform * m.get_aabb()).end.y)
		var rr := maxf(top - H, H * 0.12)
		var g := deg_to_rad(float(w[2]) if w.size() > 2 else 25.0)
		at.y = H * 0.75 if back else H + rr * 0.4
		cam.look_at_from_position(at + Vector3(sin(g), 0.12, cos(g)).normalized() * (H * 0.55 if back else rr * 1.25) / sin(deg_to_rad(13.0)), at)
		for k in 3: await RenderingServer.frame_post_draw
		var img := vp.get_texture().get_image()
		img.convert(Image.FORMAT_RGBA8)
		sheet.blit_rect(img, Rect2i(0, 0, 230, 260), Vector2i(230 * (r % 6), 260 * (r / 6)))
		p.free()
	sheet.save_png(a[0])
	OS.kill(OS.get_process_id())
