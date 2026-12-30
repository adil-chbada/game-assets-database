extends SceneTree
## The pieces of the drawn street and school as a kit: godot --headless --path . -s tools/make_anime_kit.gd
const Kit := preload("res://tools/place_kit.gd")
const Town := preload("res://tools/places_anime.gd")
const D := "res://model_library/kits/anime_town"
var t: Object = Town.new()
var mats := {}

func _mat(n: String) -> Material:
	if not mats.has(n):
		var p := D + "/materials/%s.tres" % n
		var m: Material = load("res://model_library/materials/%s/%s.tres" % [n, n]).duplicate()
		m.resource_name = n
		ResourceSaver.save(m, p)
		m.take_over_path(p)
		mats[n] = m
	return mats[n]

func _initialize() -> void:
	for d: String in ["pieces", "meshes", "materials"]:
		DirAccess.make_dir_recursive_absolute(D + "/" + d)
		for f in DirAccess.get_files_at(D + "/" + d): DirAccess.remove_absolute(D + "/" + d + "/" + f)
	var O := Vector3.ZERO
	var b := func(k: Object, m: String, at: Vector3, s: Vector3) -> void: k.box(m, at, s)
	var road := func(k: Object, line: String) -> void:
		k.floor_("ink_road", -2, -3, 2, 3, 0.0, 0.1)
		if line == "line": k.box("ink_line", Vector3(0, 0.012, 0), Vector3(2.0, 0.012, 0.12), 0.0, false, "Y")
		if line == "zebra": for i in 7: k.box("ink_line", Vector3(0, 0.014, -2.55 + i * 0.85), Vector3(2.6, 0.012, 0.45), 0.0, false, "Y")
		for s: float in [-1.0, 1.0]: k.box("ink_line", Vector3(0, 0.012, s * 2.8), Vector3(4, 0.012, 0.1), 0.0, false, "Y")
	var list := {
		"house_cream": func(k: Object) -> void: t._house(k, 0, 0, 0, "ink_wall_cream", "ink_roof_blue"),
		"house_blue": func(k: Object) -> void: t._house(k, 0, 0, 0, "ink_wall_blue", "ink_roof_grey"),
		"house_rose": func(k: Object) -> void: t._house(k, 0, 0, 0, "ink_wall_rose", "ink_roof_red", 6.6, 6.0, true),
		"house_wide": func(k: Object) -> void: t._house(k, 0, 0, 0, "ink_wall_cream", "ink_roof_grey", 9.0, 6.5, true),
		"shop": func(k: Object) -> void:
			k.box("ink_wall_white", Vector3(0, 3.4, 0), Vector3(9.4, 6.8, 7.0))
			k.box("ink_kerb", Vector3(0, 6.9, 0), Vector3(9.8, 0.25, 7.4))
			k.box("ink_blue", Vector3(0, 3.25, 3.6), Vector3(9.4, 0.85, 0.16))
			for i in 5: k.box("ink_frame", Vector3(-2.4 + i * 1.2, 3.25, 3.7), Vector3([0.7, 0.5, 0.8, 0.45, 0.7][i], [0.5, 0.42, 0.46, 0.5, 0.4][i], 0.04))
			t._window(k, Vector3(0, 0, 3.5), 0, -1.9, 1.45, 0.0, 4.6, 2.2, true, 3)
			t._window(k, Vector3(0, 0, 3.5), 0, 2.6, 1.25, 0.0, 2.2, 2.4, true, 1)
			for x: float in [-3.0, 0.0, 3.0]: t._window(k, Vector3(0, 0, 3.5), 0, x, 5.1, 0.0, 1.7, 1.3)
			k.box("ink_awning", Vector3(0, 2.72, 4.15), Vector3(9.4, 0.06, 1.3))
			k.box("ink_awning", Vector3(0, 2.6, 4.8), Vector3(9.4, 0.24, 0.04)),
		"school_part": func(k: Object) -> void: _school(k, 9.9),
		"school_end": func(k: Object) -> void:
			_school(k, 9.9)
			for f in 3: t._window(k, Vector3(4.95, 0, 0), 90, 0.0, 2.05 + f * 3.3, 0.0, 2.4, 1.7),
		"school_door": func(k: Object) -> void:
			_school(k, 6.6, true)
			k.box("ink_dark", Vector3(0, 10.9, 4.54), Vector3(1.7, 1.7, 0.06))
			k.box("ink_frame", Vector3(0, 10.9, 4.58), Vector3(1.5, 1.5, 0.06))
			k.box("ink_dark", Vector3(0, 11.15, 4.62), Vector3(0.08, 0.55, 0.03))
			k.box("ink_dark", Vector3(0.18, 10.9, 4.62), Vector3(0.42, 0.08, 0.03)),
		"block_wall": func(k: Object) -> void: t._fence(k, -2, 0, 2, 0),
		"block_wall_short": func(k: Object) -> void: t._fence(k, -1, 0, 1, 0),
		"block_wall_corner": func(k: Object) -> void: t._fence(k, -2, 0, 0, 0); t._fence(k, 0, 0, 0, 2); b.call(k, "ink_block", Vector3(0, 0.75, 0), Vector3(0.3, 1.5, 0.3)),
		"block_wall_gate": func(k: Object) -> void: t._fence(k, -2, 0, 2, 0, [1.2, 2.8]),
		"gate_school": func(k: Object) -> void:
			for s: float in [-1.0, 1.0]:
				k.box("ink_wall_cream", Vector3(s * 3.4, 1.25, 0), Vector3(0.9, 2.5, 0.9))
				k.box("ink_kerb", Vector3(s * 3.4, 2.56, 0), Vector3(1.1, 0.14, 1.1))
			k.box("ink_dark", Vector3(-3.4, 1.5, 0.47), Vector3(0.45, 1.3, 0.03)),
		"gate_bars": func(k: Object) -> void:
			for i in 9: k.box("ink_dark", Vector3(-1.28 + i * 0.32, 0.85, 0), Vector3(0.05, 1.5, 0.05))
			for y: float in [0.15, 1.6]: k.box("ink_dark", Vector3(0, y, 0), Vector3(2.9, 0.08, 0.08)),
		"hedge": func(k: Object) -> void: b.call(k, "ink_hedge", Vector3(0, 0.6, 0), Vector3(2.0, 1.2, 0.8)),
		"pole": func(k: Object) -> void: t._pole(k, 0, 0),
		"pole_lamp": func(k: Object) -> void: t._pole(k, 0, 0, 1.0),
		"wires_12m": func(k: Object) -> void:
			for w: Array in [[7.4, -0.9], [7.4, 0.9], [7.4, 0.0], [6.7, -0.9], [6.7, 0.9]]: t._wire(k, Vector3(-6, w[0], w[1]), Vector3(6, w[0], w[1]), 0.55),
		"vending_red": func(k: Object) -> void: t._vending(k, 0, 0, 0, "ink_red"),
		"vending_white": func(k: Object) -> void: t._vending(k, 0, 0, 0, "ink_frame"),
		"vending_blue": func(k: Object) -> void: t._vending(k, 0, 0, 0, "ink_blue"),
		"bench": func(k: Object) -> void:
			for j in 3: k.box("ink_wood", Vector3(0, 0.45, -0.16 + j * 0.16), Vector3(1.7, 0.05, 0.13))
			for s: float in [-0.7, 0.7]: k.box("ink_metal", Vector3(s, 0.21, 0), Vector3(0.07, 0.42, 0.42)),
		"mirror": func(k: Object) -> void:
			k.box("ink_yellow", Vector3(0, 1.5, 0), Vector3(0.09, 3.0, 0.09))
			k.box("ink_yellow", Vector3(0, 2.9, 0.08), Vector3(0.78, 0.78, 0.08))
			k.box("ink_glass", Vector3(0, 2.9, 0.13), Vector3(0.62, 0.62, 0.03)),
		"sign_stop": func(k: Object) -> void:
			k.box("ink_metal", Vector3(0, 1.3, 0), Vector3(0.07, 2.6, 0.07))
			k.box("ink_red", Vector3(0, 2.5, 0.06), Vector3(0.66, 0.6, 0.04))
			k.box("ink_frame", Vector3(0, 2.5, 0.09), Vector3(0.42, 0.12, 0.02)),
		"sign_bus": func(k: Object) -> void:
			k.box("ink_metal", Vector3(0, 1.2, 0), Vector3(0.07, 2.4, 0.07))
			k.box("ink_kerb", Vector3(0, 0.08, 0), Vector3(0.5, 0.16, 0.5))
			k.box("ink_blue", Vector3(0, 2.35, 0.0), Vector3(0.6, 0.6, 0.08))
			k.box("ink_frame", Vector3(0, 1.45, 0.0), Vector3(0.45, 0.7, 0.09)),
		"post_box": func(k: Object) -> void:
			k.box("ink_red", Vector3(0, 0.75, 0), Vector3(0.5, 1.3, 0.45))
			k.box("ink_metal", Vector3(0, 0.05, 0), Vector3(0.4, 0.1, 0.35))
			k.box("ink_dark", Vector3(0, 1.15, 0.24), Vector3(0.32, 0.06, 0.02)),
		"fruit_crate": func(k: Object) -> void:
			k.box("ink_wood", Vector3(0, 0.33, 0), Vector3(0.75, 0.65, 0.55))
			for j in 9: k.box("ink_red", Vector3(-0.22 + (j % 3) * 0.22, 0.70, -0.18 + (j / 3) * 0.18), Vector3(0.15, 0.13, 0.14), j * 23.0),
		"rail": func(k: Object) -> void:
			for x: float in [-1.98, 0.0, 1.98]: k.box("ink_metal", Vector3(x, 0.55, 0), Vector3(0.08, 1.1, 0.08))
			for y: float in [0.4, 0.75, 1.08]: k.box("ink_metal", Vector3(0, y, 0), Vector3(4, 0.05, 0.05)),
		"road": func(k: Object) -> void: road.call(k, "line"),
		"road_zebra": func(k: Object) -> void: road.call(k, "zebra"),
		"road_cross": func(k: Object) -> void:
			k.floor_("ink_road", -3, -3, 3, 3, 0.0, 0.1)
			for x: float in [-1.0, 1.0]:
				for z: float in [-1.0, 1.0]: k.box("ink_line", Vector3(x * 2.85, 0.012, z * 2.85), Vector3(0.3, 0.012, 0.3), 0.0, false, "Y"),
		"pavement": func(k: Object) -> void:
			k.floor_("ink_pave", -2, -1, 2, 1, 0.12, 0.2)
			k.box("ink_kerb", Vector3(0, 0.03, 1.06), Vector3(4, 0.2, 0.14)),
		"ground_grass": func(k: Object) -> void: k.floor_("ink_grass", -2, -2, 2, 2, 0.0, 0.2),
		"ground_yard": func(k: Object) -> void: k.floor_("ink_yard", -2, -2, 2, 2, 0.0, 0.2),
		"river": func(k: Object) -> void:
			k.floor_("ink_water", -2, -2.5, 2, 2.5, -0.8, 0.1)
			for s: float in [-1.0, 1.0]: k.box("ink_block", Vector3(0, -0.4, s * 2.65), Vector3(4, 1.0, 0.3)),
		"petals": func(k: Object) -> void: k.disc("ink_petals", Vector3(0, 0.03, 0), 1.4, 1.1, 0.02, 3),
		"goal": func(k: Object) -> void:
			for x: float in [-1.4, 1.4]: k.box("ink_frame", Vector3(x, 1.0, 0), Vector3(0.09, 2.0, 0.09))
			k.box("ink_frame", Vector3(0, 2.0, 0), Vector3(2.9, 0.09, 0.09)),
		"lockers": func(k: Object) -> void:
			k.box("ink_wood", Vector3(0, 0.8, 0), Vector3(3.6, 1.6, 0.5))
			for j in 4:
				for i in 7: k.box("ink_dark", Vector3(-1.56 + i * 0.52, 0.26 + j * 0.38, 0), Vector3(0.4, 0.27, 0.52)),
		"desk": func(k: Object) -> void:
			k.box("ink_floor", Vector3(0, 0.72, 0), Vector3(0.65, 0.04, 0.45))
			k.box("ink_metal", Vector3(0, 0.62, 0), Vector3(0.56, 0.12, 0.36))
			for x: float in [-0.28, 0.28]:
				for z: float in [-0.18, 0.18]: k.box("ink_metal", Vector3(x, 0.35, z), Vector3(0.03, 0.7, 0.03)),
		"chair": func(k: Object) -> void:
			k.box("ink_floor", Vector3(0, 0.43, 0), Vector3(0.38, 0.03, 0.38))
			k.box("ink_floor", Vector3(0, 0.74, -0.18), Vector3(0.38, 0.2, 0.03))
			for x: float in [-0.17, 0.17]:
				k.box("ink_metal", Vector3(x, 0.42, -0.18), Vector3(0.03, 0.84, 0.03))
				k.box("ink_metal", Vector3(x, 0.21, 0.17), Vector3(0.03, 0.42, 0.03)),
		"blackboard": func(k: Object) -> void:
			k.box("ink_board", Vector3(0, 1.55, 0.03), Vector3(3.6, 1.2, 0.04))
			for y: float in [0.93, 2.17]: k.box("ink_wood", Vector3(0, y, 0.04), Vector3(3.72, 0.07, 0.08))
			for x: float in [-1.83, 1.83]: k.box("ink_wood", Vector3(x, 1.55, 0.04), Vector3(0.07, 1.3, 0.08)),
		"class_wall": func(k: Object) -> void: k.wall("ink_wall_cream", -2, 0, 2, 0, 3.0, [], 0.16),
		"class_window": func(k: Object) -> void:
			k.wall("ink_wall_cream", -2, 0, 2, 0, 3.0, [[0.6, 3.4, 0.9, 2.5]], 0.16)
			t._window(k, O, 0, 0, 1.7, -0.02, 2.8, 1.6, false, 2),
		"class_door": func(k: Object) -> void: k.wall("ink_wall_cream", -2, 0, 2, 0, 3.0, [[1.1, 2.9, 0, 2.2]], 0.16),
		"class_floor": func(k: Object) -> void: k.floor_("ink_floor", -2, -2, 2, 2, 0.0, 0.2),
	}
	var lib := MeshLibrary.new()
	var pieces := []
	var tris := 0
	var surf := 0
	for id: String in list:
		var k: Object = Kit.new("anime_town", {}, 3)
		(list[id] as Callable).call(k)
		var im := ImporterMesh.new()
		var all := {}
		for g: String in k._faces:
			for m: String in k._faces[g]:
				var st: SurfaceTool = k._faces[g][m]
				if not all.has(m): all[m] = SurfaceTool.new(); all[m].begin(Mesh.PRIMITIVE_TRIANGLES)
				all[m].append_from(st.commit(), 0, Transform3D())
		for m: String in all:
			all[m].index()
			im.add_surface(Mesh.PRIMITIVE_TRIANGLES, all[m].commit_to_arrays(), [], {}, _mat(m))
			surf += 1
		var mesh := im.get_mesh()
		var mp := D + "/meshes/%s.res" % id
		ResourceSaver.save(mesh, mp, ResourceSaver.FLAG_COMPRESS)
		mesh.take_over_path(mp)
		for i in mesh.get_surface_count(): tris += mesh.surface_get_array_index_len(i) / 3
		var root := Node3D.new()
		root.name = id.to_pascal_case()
		var mi := MeshInstance3D.new()
		mi.name = "Mesh"
		mi.mesh = mesh
		root.add_child(mi)
		mi.owner = root
		var box := mesh.get_aabb()
		var body := StaticBody3D.new()
		body.name = "Body"
		root.add_child(body)
		body.owner = root
		var shapes := []
		if true:
			var sh: Shape3D = mesh.create_convex_shape(true, true) if box.get_longest_axis_size() < 1.3 else mesh.create_trimesh_shape()
			var c := CollisionShape3D.new()
			c.name = "Shape0"
			c.shape = sh
			body.add_child(c)
			c.owner = root
			shapes = [sh, Transform3D()]
		var ps := PackedScene.new()
		ps.pack(root)
		ResourceSaver.save(ps, D + "/pieces/%s.scn" % id, ResourceSaver.FLAG_COMPRESS)
		var n := lib.get_last_unused_item_id()
		lib.create_item(n)
		lib.set_item_name(n, id)
		lib.set_item_mesh(n, mesh)
		lib.set_item_shapes(n, shapes)
		pieces.append({"id": id, "size": [snappedf(box.size.x, 0.01), snappedf(box.size.y, 0.01), snappedf(box.size.z, 0.01)], "low": snappedf(box.position.y, 0.01), "at": [snappedf(box.get_center().x, 0.01), snappedf(box.get_center().z, 0.01)]})
		root.free()
		k.root.free()
	ResourceSaver.save(lib, D + "/grid.meshlib", ResourceSaver.FLAG_COMPRESS)
	FileAccess.open(D + "/kit.json", FileAccess.WRITE).store_string(JSON.stringify({"pieces": pieces, "surfaces_before": surf, "surfaces_now": surf, "tris": tris, "materials": mats.size(), "scale": 1.0, "repo": "m", "folder": "anime_town"}, "\t"))
	print("anime_town: %d pieces, %d materials, %d triangles" % [pieces.size(), mats.size(), tris])
	quit()

func _school(k: Object, w: float, door := false) -> void:
	k.box("ink_wall_white", Vector3(0, 5.2 if not door else 5.9, 0), Vector3(w, 10.4 if not door else 11.8, 9))
	k.box("ink_kerb" if not door else "ink_roof_blue", Vector3(0, 10.55 if not door else 11.95, 0), Vector3(w + (0.3 if door else 0.0), 0.3, 9.3))
	for f in 3:
		k.box("ink_kerb", Vector3(0, 0.55 + f * 3.3 if f else 0.3, 4.54), Vector3(w, 0.12 if f else 0.6, 0.12))
		if door and f == 0: continue
		var n := int(round(w / 3.3))
		for i in n: t._window(k, Vector3(0, 0, 4.5), 0, (i - (n - 1) * 0.5) * 3.3, 2.05 + f * 3.3, 0.0, 2.5, 1.7, (i + f) % 4 == 2, 2)
	if door:
		k.box("ink_glass", Vector3(0, 1.35, 4.56), Vector3(3.6, 2.5, 0.06))
		for x: float in [-1.8, -0.9, 0.0, 0.9, 1.8]: k.box("ink_frame", Vector3(x, 1.35, 4.6), Vector3(0.08, 2.6, 0.06))
		k.box("ink_kerb", Vector3(0, 3.1, 5.4), Vector3(5.6, 0.2, 2.0))
		for s: float in [-1.0, 1.0]: k.box("ink_kerb", Vector3(s * 2.6, 1.5, 6.2), Vector3(0.28, 3.0, 0.28))
	else:
		for i in int(w / 2.0): k.box("ink_metal", Vector3(-w * 0.5 + 1 + i * 2, 11.2, 4.3), Vector3(0.06, 1.2, 0.06))
		for y: float in [11.25, 11.75]: k.box("ink_metal", Vector3(0, y, 4.3), Vector3(w, 0.05, 0.05))
