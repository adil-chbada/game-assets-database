extends Node
## Takes a small picture of every model for the library list: godot --path . res://tools/thumbs.tscn -- [ids]
func _ready() -> void:
	var vp := SubViewport.new()
	vp.size = Vector2i(224, 224)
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
	var only := OS.get_cmdline_user_args()
	for id in Lib.order:
		if only.size() > 0 and not id in only and not Lib.models[id].kind in only:
			continue
		if Lib.is_set(id):
			continue
		var a := Actor.make(id)
		vp.add_child(a)
		if a.ap:
			a.ap.seek(0.4, true)
		var b := a.box()
		var r := b.size.length() * 0.5
		if Lib.models[id].kind == "people":
			r = b.size.y * 0.54
			b.position.x = -b.size.x * 0.5
		var c := b.get_center()
		var dir := Vector3(0.55, 0.22, 1.0).normalized()
		cam.look_at_from_position(c + dir * r / sin(deg_to_rad(13.0)), c)
		for i in 3:
			await RenderingServer.frame_post_draw
		vp.get_texture().get_image().save_webp(ProjectSettings.globalize_path("res://ui/thumbs/%s.webp" % id), true, 0.85)
		a.free()
	print("thumbs done")
	OS.kill(OS.get_process_id())
