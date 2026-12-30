class_name KitView
extends Stage
## Interactive 3D browser for every piece inside a modular kit: search, inspect dimensions/bounds, and copy/export individual pieces.

var id: String
var pieces: Array = [] # [{id, size, low, at}, ...]
var filtered: Array = []
var at := 0
var current: Node3D
var filter_text := ""
var composer_on := false
var grid_cell := Vector3i.ZERO
var piece_yaw_steps := 0
var placed_pieces: Array[Dictionary] = [] # [{piece_id, cell, yaw_steps, node}]
var _placed_root: Node3D
var _cursor_mesh: MeshInstance3D

static func open(kit_id: String, theme: Dictionary) -> KitView:
	var k := KitView.new()
	k.id = kit_id
	var kj: Variant = JSON.parse_string(FileAccess.get_file_as_string(Lib.ROOT + "kits/%s/kit.json" % kit_id))
	if kj is Dictionary:
		k.pieces = kj.get("pieces", [])
	k.filtered = k.pieces.duplicate()
	k.prepare(theme, 12.0)
	k.show_piece(0)
	return k

func set_filter(text: String) -> void:
	filter_text = text.strip_edges().to_lower()
	if filter_text == "":
		filtered = pieces.duplicate()
	else:
		filtered = pieces.filter(func(p: Dictionary) -> bool: return filter_text in String(p.id).to_lower())
	show_piece(0)

func step(delta_i: int) -> void:
	if filtered.is_empty():
		return
	show_piece(posmod(at + delta_i, filtered.size()))

func current_piece() -> Dictionary:
	return filtered[at] if at >= 0 and at < filtered.size() else {}

func current_spec() -> String:
	var p := current_piece()
	return "%s/%s" % [id, p.id] if not p.is_empty() else ""

func show_piece(index: int) -> void:
	if current:
		remove_child(current)
		current.free()
		current = null
	if filtered.is_empty():
		at = 0
		return
	at = clampi(index, 0, filtered.size() - 1)
	var p: Dictionary = filtered[at]
	var sp := Lib.ROOT + "kits/%s/pieces/%s.scn" % [id, p.id]
	if not ResourceLoader.exists(sp):
		return
	var inst := (load(sp) as PackedScene).instantiate() as Node3D
	if inst == null:
		return
	current = Node3D.new()
	current.add_child(inst)
	add_child(current)
	var b := _box(current)
	inst.position = Vector3(-b.get_center().x, -b.position.y, -b.get_center().z)
	var h := maxf(b.size.y, 0.25)
	var span := maxf(maxf(b.size.x, b.size.z), h)
	focus = Vector3(0, h * 0.48, 0)
	dist = clampf(span * 2.1 + 0.5, 1.0, 28.0)
	pitch = -0.32
	snap()
	if show_bounds:
		refresh_bounds()
	_sync_cursor()

# ---- Grid-Snap Prefab Composer (build reusable multi-piece .tscn prefabs on a 1 m grid)

func toggle_composer() -> bool:
	composer_on = not composer_on
	if composer_on and _placed_root == null:
		_placed_root = Node3D.new()
		_placed_root.name = "PrefabRoot"
		add_child(_placed_root)
	_sync_cursor()
	return composer_on

func move_cursor(delta_cell: Vector3i) -> void:
	grid_cell += delta_cell
	grid_cell.y = maxi(0, grid_cell.y)
	_sync_cursor()

func rotate_piece() -> void:
	piece_yaw_steps = (piece_yaw_steps + 1) % 4
	_sync_cursor()

func _sync_cursor() -> void:
	if current:
		if composer_on:
			current.position = Vector3(grid_cell.x, grid_cell.y, grid_cell.z)
			current.rotation.y = piece_yaw_steps * PI * 0.5
		else:
			current.position = Vector3.ZERO
			current.rotation.y = 0.0
	if composer_on:
		if _cursor_mesh == null:
			_cursor_mesh = MeshInstance3D.new()
			var bm := BoxMesh.new()
			bm.size = Vector3(1.0, 0.04, 1.0)
			_cursor_mesh.mesh = bm
			var m := StandardMaterial3D.new()
			m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			m.albedo_color = Color(UiKit.accent, 0.55)
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			_cursor_mesh.material_override = m
			add_child(_cursor_mesh)
		_cursor_mesh.visible = true
		_cursor_mesh.position = Vector3(grid_cell.x, grid_cell.y + 0.02, grid_cell.z)
	elif _cursor_mesh:
		_cursor_mesh.visible = false

func stamp_piece() -> bool:
	var p := current_piece()
	if p.is_empty():
		return false
	if not composer_on:
		toggle_composer()
	var pid := String(p.id)
	var sp := Lib.ROOT + "kits/%s/pieces/%s.scn" % [id, pid]
	if not ResourceLoader.exists(sp):
		return false
	var inst := (load(sp) as PackedScene).instantiate() as Node3D
	if inst == null:
		return false
	inst.position = Vector3(grid_cell.x, grid_cell.y, grid_cell.z)
	inst.rotation.y = piece_yaw_steps * PI * 0.5
	_placed_root.add_child(inst)
	placed_pieces.append({"piece_id": pid, "cell": grid_cell, "yaw_steps": piece_yaw_steps, "node": inst})
	return true

func undo_stamp() -> bool:
	if placed_pieces.is_empty():
		return false
	var last: Dictionary = placed_pieces.pop_back()
	if is_instance_valid(last.node):
		(last.node as Node).queue_free()
	return true

func clear_prefab() -> void:
	while undo_stamp():
		pass

func export_prefab_tscn() -> String:
	if placed_pieces.is_empty():
		return ""
	var dir_path := ProjectSettings.globalize_path("user://prefabs")
	DirAccess.make_dir_recursive_absolute(dir_path)
	var out_path := dir_path.path_join("%s_prefab_%d.tscn" % [id, int(Time.get_unix_time_from_system())])
	var ext_lines := PackedStringArray()
	var node_lines := PackedStringArray(['[node name="%sPrefab" type="Node3D"]' % id.to_pascal_case()])
	var ext_map := {}
	var next_id := 1
	for i in placed_pieces.size():
		var it: Dictionary = placed_pieces[i]
		var pid := String(it.piece_id)
		var res_p := "res://model_library/kits/%s/pieces/%s.scn" % [id, pid]
		if not ext_map.has(res_p):
			ext_map[res_p] = str(next_id)
			ext_lines.append('[ext_resource type="PackedScene" path="%s" id="%d"]' % [res_p, next_id])
			next_id += 1
		var c: Vector3i = it.cell
		var b := Basis(Vector3.UP, float(it.yaw_steps) * PI * 0.5)
		node_lines.append('[node name="%s_%d" parent="." instance=ExtResource("%s")]' % [pid, i + 1, ext_map[res_p]])
		node_lines.append("transform = Transform3D(%.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %.2f, %.2f, %.2f)" % [
			b.x.x, b.y.x, b.z.x, b.x.y, b.y.y, b.z.y, b.x.z, b.y.z, b.z.z, float(c.x), float(c.y), float(c.z)
		])
	var txt := "[gd_scene format=3]\n\n" + "\n".join(ext_lines) + "\n\n" + "\n".join(node_lines) + "\n"
	var f := FileAccess.open(out_path, FileAccess.WRITE)
	if f == null:
		return ""
	f.store_string(txt)
	f.close()
	return out_path

func refresh_bounds() -> void:
	if _bounds_node:
		_bounds_node.queue_free()
		_bounds_node = null
	if not show_bounds or current == null:
		return
	var b := _box(current)
	var im := ImmediateMesh.new()
	im.surface_begin(Mesh.PRIMITIVE_LINES)
	var p0 := b.position
	var p1 := b.end
	var c := [
		Vector3(p0.x, p0.y, p0.z), Vector3(p1.x, p0.y, p0.z), Vector3(p1.x, p0.y, p1.z), Vector3(p0.x, p0.y, p1.z),
		Vector3(p0.x, p1.y, p0.z), Vector3(p1.x, p1.y, p0.z), Vector3(p1.x, p1.y, p1.z), Vector3(p0.x, p1.y, p1.z),
	]
	for e: Array in [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7]]:
		im.surface_add_vertex(c[e[0]])
		im.surface_add_vertex(c[e[1]])
	var rx := p1.x + 0.16
	var rz := (p0.z + p1.z) * 0.5
	var top_m := ceilf(maxf(p1.y, 1.0))
	im.surface_add_vertex(Vector3(rx, 0.0, rz))
	im.surface_add_vertex(Vector3(rx, top_m, rz))
	for m_tick in range(0, int(top_m * 2.0) + 1):
		var y := m_tick * 0.5
		var tw := 0.10 if m_tick % 2 == 0 else 0.05
		im.surface_add_vertex(Vector3(rx - tw, y, rz))
		im.surface_add_vertex(Vector3(rx + tw, y, rz))
	im.surface_end()
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = UiKit.accent
	_bounds_node = MeshInstance3D.new()
	_bounds_node.mesh = im
	_bounds_node.material_override = mat
	_bounds_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_bounds_node)

func _box(n: Node3D) -> AABB:
	var b := AABB()
	var first := true
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var t := mi.transform
		var p := mi.get_parent()
		while p != n and p is Node3D:
			t = (p as Node3D).transform * t
			p = p.get_parent()
		var x := t * mi.get_aabb()
		b = x if first else b.merge(x)
		first = false
	return b
