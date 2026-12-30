extends Node
## 3D-to-2D Animated Spritesheet Baker for Kawakib models.
## Renders 4-way or 8-way orthographic/low-FOV directional spritesheet PNGs + atlas.json.
## Usage:
##   godot --display-driver wayland --path . res://tools/bake_sprites.tscn -- <model_id> <out_dir> [dirs=4|8] [size=128]

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		print("Usage: bake_sprites.tscn -- <model_id> <out_dir> [dirs=4|8] [size=128]")
		OS.kill(OS.get_process_id())
		return
	var id := String(args[0])
	var out_dir := String(args[1])
	var dirs := clampi(int(args[2]) if args.size() > 2 else 4, 4, 8)
	if dirs != 4 and dirs != 8:
		dirs = 4
	var sz := clampi(int(args[3]) if args.size() > 3 else 128, 32, 256)
	if not Lib.models.has(id) or Lib.is_set(id):
		print("Invalid or set model id: ", id)
		OS.kill(OS.get_process_id())
		return

	DirAccess.make_dir_recursive_absolute(out_dir)
	var vp := SubViewport.new()
	vp.size = Vector2i(sz, sz)
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)

	var we := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0, 0, 0, 0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#dce4f5")
	env.ambient_light_energy = 0.85
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	we.environment = env
	vp.add_child(we)
	for l: Array in [[-42, 30, 1.6], [-18, -145, 0.7]]:
		var s := DirectionalLight3D.new()
		s.rotation_degrees = Vector3(l[0], l[1], 0)
		s.light_energy = l[2]
		vp.add_child(s)
	var cam := Camera3D.new()
	cam.fov = 22.0
	vp.add_child(cam)
	cam.current = true

	var a := Actor.make(id)
	vp.add_child(a)
	var b := a.box()
	var r := maxf(b.size.length() * 0.54, 0.35)
	var ctr := b.get_center()
	var dist := r / sin(deg_to_rad(11.0))

	var dir_names := ["S", "E", "N", "W"] if dirs == 4 else ["S", "SE", "E", "NE", "N", "NW", "W", "SW"]
	var clips_to_bake: Array[Array] = []
	for pair: Array in [["idle", 4], ["walk", 6], ["run", 6], ["attack", 6], ["death", 5]]:
		if a.ap and a.has(pair[0]):
			clips_to_bake.append(pair)
	if clips_to_bake.is_empty():
		clips_to_bake.append(["static", 1])

	var atlas := {
		"id": id,
		"name_en": Lib.models[id].name_en,
		"frame_w": sz,
		"frame_h": sz,
		"directions": dir_names,
		"clips": {},
	}

	for pair: Array in clips_to_bake:
		var cname: String = pair[0]
		var fcount: int = pair[1]
		var sheet := Image.create(sz * fcount, sz * dirs, false, Image.FORMAT_RGBA8)
		var clen := 0.0
		if cname != "static" and a.ap:
			a.play(cname, 0.0)
			clen = maxf(a.ap.get_animation(cname).length, 0.05)
		for di in dirs:
			var ang := TAU * float(di) / float(dirs)
			var cam_dir := Vector3(sin(ang), 0.38, cos(ang)).normalized()
			cam.look_at_from_position(ctr + cam_dir * dist, ctr)
			for fi in fcount:
				if cname != "static" and a.ap:
					var t := (float(fi) / float(maxi(fcount, 1))) * clen
					a.ap.seek(t, true)
				for _k in 2:
					await RenderingServer.frame_post_draw
				var im := vp.get_texture().get_image()
				im.convert(Image.FORMAT_RGBA8)
				sheet.blit_rect(im, Rect2i(0, 0, sz, sz), Vector2i(fi * sz, di * sz))
		var png_name := "%s_%s.png" % [id, cname]
		sheet.save_png(out_dir.path_join(png_name))
		atlas.clips[cname] = {"file": png_name, "frames": fcount, "rows": dirs, "fps": 10 if cname != "static" else 1}
		print("Baked sprite sheet: ", out_dir.path_join(png_name))

	var af := FileAccess.open(out_dir.path_join("%s_atlas.json" % id), FileAccess.WRITE)
	if af:
		af.store_string(JSON.stringify(atlas, "  "))
		af.close()
	print("Spritesheet bake done: ", id)
	a.free()
	OS.kill(OS.get_process_id())
