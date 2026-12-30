extends Node
## Pictures of many still models at once, the first version beside ours: godot --path . res://tools/shelf.tscn -- <out.png> <folder of folders> <id> ...
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var S := 150
	var vp := SubViewport.new()
	vp.size = Vector2i(S, S)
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
	e.ambient_light_energy = 0.7
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var sky := Sky.new()
	sky.sky_material = ProceduralSkyMaterial.new()
	e.sky = sky
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	we.environment = e
	vp.add_child(we)
	var s := DirectionalLight3D.new()
	s.rotation_degrees = Vector3(-42, 40, 0)
	s.light_energy = 1.5
	vp.add_child(s)
	var cam := Camera3D.new()
	cam.fov = 24
	cam.near = 0.01
	vp.add_child(cam)
	cam.current = true
	var pics: Array[Image] = []
	for id: String in a.slice(2):
		for f: String in (["v0.glb", "v1.glb"] if FileAccess.file_exists(a[1] + "/" + id + "/v0.glb") else ["v1.glb"]):
			var doc := GLTFDocument.new()
			var st := GLTFState.new()
			var p := a[1] + "/" + id + "/" + f
			if not FileAccess.file_exists(p) or doc.append_from_file(p, st) != OK:
				pics.append(Image.create(S, S, false, Image.FORMAT_RGB8))
				continue
			var n := doc.generate_scene(st) as Node3D
			vp.add_child(n)
			preload("res://tools/make_materials.gd").dress(n)
			var b := AABB()
			var first := true
			for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
				var x := mi.global_transform * mi.get_aabb()
				b = x if first else b.merge(x)
				first = false
			var c := b.get_center()
			var r := b.size.length() * 0.5
			var d := Vector3(sin(0.55), 0.38, cos(0.55)).normalized()
			cam.far = r * 20.0 + 10.0
			cam.look_at_from_position(c + d * r / sin(deg_to_rad(12.0)) * 0.92, c)
			for i in 2: await RenderingServer.frame_post_draw
			var im := vp.get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			pics.append(im)
			n.free()
	var w := 12
	var sheet := Image.create(S * w, S * ceili(pics.size() / float(w)), false, Image.FORMAT_RGB8)
	for i in pics.size(): sheet.blit_rect(pics[i], Rect2i(0, 0, S, S), Vector2i(S * (i % w), S * (i / w)))
	sheet.save_jpg(a[0], 0.88)
	OS.kill(OS.get_process_id())
