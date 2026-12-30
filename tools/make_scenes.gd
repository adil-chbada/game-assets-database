extends SceneTree
## Builds the ready scene of every model: godot --headless --path . -s tools/make_scenes.gd
const ROOT := "res://model_library/"

func _init() -> void:
	var idx: Array = JSON.parse_string(FileAccess.get_file_as_string(ROOT + "index.json"))
	var only := OS.get_cmdline_user_args()
	var n := 0
	for path: String in idx:
		var id := path.get_file()
		if only.size() > 0 and not id in only:
			continue
		if _make(ROOT + path + "/", id):
			n += 1
	print("scenes: ", n)
	quit()

func _make(dir: String, id: String) -> bool:
	var glb: PackedScene = load(dir + id + ".glb")
	if glb == null:
		push_error("missing " + id)
		return false
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "model.json"))
	var root := Node3D.new()
	root.name = id.to_pascal_case()
	var model: Node3D = glb.instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE)
	model.name = "Model"
	root.add_child(model)
	model.owner = root
	root.set_editable_instance(model, true)
	# surfaces shared by many models come from model_library/materials
	preload("res://tools/make_materials.gd").dress(model)
	for mi: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(s) as StandardMaterial3D
			if m == null:
				continue
			if "_hair" in m.resource_name:
				var hm := ShaderMaterial.new()
				hm.shader = load(ROOT + "shared/hair.gdshader")
				hm.set_shader_parameter("albedo_tex", m.albedo_texture)
				var hf := dir + id + "_hair.tres"
				ResourceSaver.save(hm, hf)
				mi.set_surface_override_material(s, load(hf))
			if "_paint" in m.resource_name and ResourceLoader.exists(dir + id + "_paintmask.jpg"):
				var pm := ShaderMaterial.new()
				pm.shader = load(ROOT + "shared/car_paint.gdshader")
				pm.set_shader_parameter("mask_tex", load(dir + id + "_paintmask.jpg"))
				pm.set_shader_parameter("paint", Color(data.paint[0], data.paint[1], data.paint[2]))
				var pf := dir + id + "_paint.tres"
				ResourceSaver.save(pm, pf)
				mi.set_surface_override_material(s, load(pf))
			if data.style == "anime" and data.kind == "people":
				var cut := 0.5 if "_cut" in m.resource_name else 0.0
				var am := ShaderMaterial.new()
				am.shader = load(ROOT + "shared/anime.gdshader")
				var ln := ShaderMaterial.new()
				ln.shader = load(ROOT + "shared/anime_line.gdshader")
				for x: ShaderMaterial in [am, ln]:
					x.set_shader_parameter("albedo_tex", m.albedo_texture)
					x.set_shader_parameter("cutoff", cut)
				am.next_pass = ln
				var af := dir + id + "_drawn%d.tres" % s
				ResourceSaver.save(am, af)
				mi.set_surface_override_material(s, load(af))
			if data.kind == "nature" and "leaves" in m.resource_name:
				var sm := ShaderMaterial.new()
				sm.shader = load(ROOT + "shared/foliage.gdshader")
				sm.set_shader_parameter("albedo_tex", m.albedo_texture)
				if m.normal_enabled and m.normal_texture:
					sm.set_shader_parameter("normal_tex", m.normal_texture)
					sm.set_shader_parameter("use_normal", true)
				var h: float = data.height
				sm.set_shader_parameter("wind", clampf(h * 0.12, 0.12, 0.7))
				if id in ["glow_tree", "glow_fern", "glow_blades"]:
					sm.set_shader_parameter("glow", 0.75 if id == "glow_tree" else 0.4)
				if data.style != "realistic":
					sm.set_shader_parameter("backlight", Color(0.55, 0.30, 0.42) if id.begins_with("sakura") else Color(0.32, 0.36, 0.12))
				var f := dir + id + "_leaves%d.tres" % s
				ResourceSaver.save(sm, f)
				mi.set_surface_override_material(s, load(f))
	for ap: AnimationPlayer in model.find_children("*", "AnimationPlayer", true, false):
		if ap.has_animation("idle"):
			ap.autoplay = "idle"
	if data.kind in ["props", "buildings", "vehicles"]:
		_body(root, model, data)
	root.set_meta("model_id", id)
	# the picture that says where hair is painted, so that it can take another colour
	if FileAccess.file_exists(dir + id + "_hairmask.png"):
		root.set_meta("hair_mask", load(dir + id + "_hairmask.png"))
		root.set_meta("hair_level", float(data.hair_level))
	var ps := PackedScene.new()
	var e := ps.pack(root)
	if e != OK:
		push_error("pack %s %d" % [id, e])
		return false
	ResourceSaver.save(ps, dir + id + ".tscn")
	root.free()
	return true

## What stops the player: a round or boxed shape for small things, the real walls for buildings and things you walk through.
func _body(root: Node3D, model: Node3D, data: Dictionary) -> void:
	var b := StaticBody3D.new()
	b.name = "Body"
	root.add_child(b)
	b.owner = root
	var exact: bool = data.kind == "buildings" or data.id in ["pier", "fire_escape", "ship_large", "ship_medium", "gate_iron"]
	for mi: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var c := CollisionShape3D.new()
		c.name = "Shape"
		var t := mi.transform
		var p := mi.get_parent()
		while p != root and p is Node3D:
			t = (p as Node3D).transform * t
			p = p.get_parent()
		c.transform = t
		c.shape = mi.mesh.create_trimesh_shape() if exact else mi.mesh.create_convex_shape(true, true)
		b.add_child(c, true)
		c.owner = root
