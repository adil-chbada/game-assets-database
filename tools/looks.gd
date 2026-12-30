extends Node
## Pictures of everyone who can change, in every hair colour and both ends of every slider:
## godot --path . res://tools/looks.tscn -- <out.png> hair|shape [id ...]
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var hair := a[1] == "hair"
	var W := 150
	var H := 170 if hair else 230
	var vp := SubViewport.new()
	vp.size = Vector2i(W, H)
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var we := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("#8b95a3")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("#d5dcec")
	e.ambient_light_energy = 0.6
	we.environment = e
	vp.add_child(we)
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-38, 32, 0)
	s.light_energy = 1.4
	vp.add_child(s)
	var cam := Camera3D.new()
	cam.fov = 20
	vp.add_child(cam)
	cam.current = true
	var rows: Array = []
	for id: String in (a.slice(2) if a.size() > 2 else PackedStringArray(Lib.order)):
		var x := Actor.make(id)
		if (hair and not x.has_hair()) or (not hair and not x.can_shape()):
			x.free()
			continue
		vp.add_child(x)
		if x.ap: x.ap.seek(0.5, true); x.ap.active = false
		var row: Array[Image] = []
		var looks: Array = []
		if hair:
			for c: Color in Actor.HAIR: looks.append({"hair": c})
		else:
			var far := 1.0 if x.data.style == "realistic" else 1.8
			looks = [{}]
			for k: String in ["build", "belly", "shoulders", "head"]: looks += [{k: -far}, {k: far}]
			looks += [{"height": 0.85}, {"height": 1.15}] if x.data.style != "x" else []
			looks.append({"build": far, "belly": far, "shoulders": far})
		for l: Dictionary in looks:
			x.wear(l)
			var top: float = x.data.height
			var sk := x.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
			var c := Vector3(0, top * 0.5, 0)
			var r := top * 0.62
			if hair:
				c = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("Head")).origin + Vector3.UP * top * 0.045
				r = top * (0.11 if x.data.style == "realistic" else 0.2)
			var side := 0.6 if hair else 1.05
			var d := Vector3(sin(side), 0.22, cos(side)).normalized()
			cam.look_at_from_position(c + d * r / sin(deg_to_rad(10.0)), c)
			for i in 2: await RenderingServer.frame_post_draw
			row.append(vp.get_texture().get_image())
		rows.append(row)
		print(id)
		vp.remove_child(x)
		x.free()
	var n: int = rows[0].size()
	var cols := 2 if hair else 1
	var sheet := Image.create(W * n * cols, H * ceili(rows.size() / float(cols)), false, rows[0][0].get_format())
	for j in rows.size():
		for i in n: sheet.blit_rect(rows[j][i], Rect2i(0, 0, W, H), Vector2i(W * (i + n * (j % cols)), H * (j / cols)))
	sheet.save_png(a[0])
	OS.kill(OS.get_process_id())
