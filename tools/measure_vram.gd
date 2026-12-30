extends SceneTree
## Writes into model.json what each version keeps in video memory: textures and shapes apart.
## Counted from the data that is uploaded, so it is the same on every desktop card.
## godot --headless --path . -s tools/measure_vram.gd
const ROOT := "res://model_library/"

func _init() -> void:
	for path: String in JSON.parse_string(FileAccess.get_file_as_string(ROOT + "index.json")):
		var id := path.get_file()
		var f := ROOT + path + "/model.json"
		if path.begins_with("kits/"):
			_kit(path, f)
			continue
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f))
		for i in d.versions.size():
			var v: Dictionary = d.versions[i]
			var p: String = ROOT + path + ("/" + v.file if i < d.versions.size() - 1 else "/%s.tscn" % id)
			if i > 0 and i < d.versions.size() - 1 and v.has("vram"):
				continue # an older version of ours keeps the figures it had when it was the current one
			if ResourceLoader.exists(p):
				v["vram"] = _count(load(p))
				if not path.begins_with("places/"): _figures(load(p), v, d if i == d.versions.size() - 1 else {})
		var out := FileAccess.open(f, FileAccess.WRITE)
		out.store_string(JSON.stringify(d, " ", false))
		out.close()
		var a: Dictionary = d.versions[0].get("vram", {})
		var b: Dictionary = d.versions[-1].get("vram", {})
		print("%s  %.1f -> %.1f MB" % [id, a.get("total", 0) / 1048576.0, b.get("total", 0) / 1048576.0])
	quit()

## Triangles, draws, bones and height as Godot sees them, so the card never says something else than the file.
func _figures(ps: PackedScene, v: Dictionary, d: Dictionary) -> void:
	var n := ps.instantiate()
	get_root().add_child(n)
	var t := 0
	var s := 0
	var b := 0
	var h := 0.0
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for k in mi.mesh.get_surface_count():
			t += (mi.mesh as ArrayMesh).surface_get_array_index_len(k) / 3
			s += 1
		h = maxf(h, (mi.global_transform * mi.get_aabb()).end.y)
	for sk: Skeleton3D in n.find_children("*", "Skeleton3D", true, false):
		b += sk.get_bone_count()
	v["tris"] = t
	v["surfaces"] = s
	v["bones"] = b
	if not d.is_empty():
		d["height"] = snappedf(h, 0.001)
	n.free()

## A kit counts as all its pieces together.
func _kit(path: String, f: String) -> void:
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f))
	var all := Node3D.new()
	for p in DirAccess.get_files_at(ROOT + path + "/pieces"):
		all.add_child(load(ROOT + path + "/pieces/" + p).instantiate())
	d.versions[-1]["vram"] = _count_in(all)
	FileAccess.open(f, FileAccess.WRITE).store_string(JSON.stringify(d, " ", false))
	print("%s  %.1f MB" % [d.id, d.versions[-1].vram.total / 1048576.0])

func _count(ps: PackedScene) -> Dictionary:
	return _count_in(ps.instantiate())

func _count_in(n: Node) -> Dictionary:
	var tex := {}
	var meshes := {}
	var lods := 0
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			var m := mi.get_surface_override_material(s)
			if m == null:
				m = mi.mesh.surface_get_material(s)
			for t in _textures(m):
				tex[t.resource_path if t.resource_path != "" else str(t.get_rid())] = t.get_image().get_data_size()
		if meshes.has(mi.mesh):
			continue
		var b := 0
		for s in mi.mesh.get_surface_count():
			var sf: Dictionary = RenderingServer.mesh_get_surface(mi.mesh.get_rid(), s)
			if sf.is_empty() or not sf.has("vertex_data"):
				b += _by_hand(mi.mesh, s)
				continue
			for k in ["vertex_data", "attribute_data", "skin_data", "index_data", "blend_shape_data"]:
				if sf.has(k):
					b += (sf[k] as PackedByteArray).size()
			for l: Dictionary in sf.get("lods", []):
				b += (l.index_data as PackedByteArray).size()
				lods = maxi(lods, sf.lods.size())
		meshes[mi.mesh] = b
	n.free()
	var ts := 0
	for k in tex: ts += tex[k]
	var ms := 0
	for k in meshes: ms += meshes[k]
	return {"textures": ts, "meshes": ms, "total": ts + ms, "texture_count": tex.size(), "lods": lods}

func _by_hand(mesh: Mesh, s: int) -> int:
	var am := mesh as ArrayMesh
	var fmt := am.surface_get_format(s)
	var n := am.surface_get_array_len(s)
	var b := n * 12
	if fmt & Mesh.ARRAY_FORMAT_NORMAL: b += n * 4
	if fmt & Mesh.ARRAY_FORMAT_TANGENT: b += n * 4
	if fmt & Mesh.ARRAY_FORMAT_COLOR: b += n * 4
	if fmt & Mesh.ARRAY_FORMAT_TEX_UV: b += n * 8
	if fmt & Mesh.ARRAY_FORMAT_TEX_UV2: b += n * 8
	if fmt & Mesh.ARRAY_FORMAT_BONES: b += n * 16
	b += am.surface_get_array_index_len(s) * (2 if n <= 65535 else 4)
	return b

func _textures(m: Material) -> Array:
	var out := []
	if m is BaseMaterial3D:
		for i in BaseMaterial3D.TEXTURE_MAX:
			var t := (m as BaseMaterial3D).get_texture(i)
			if t: out.append(t)
	elif m is ShaderMaterial:
		for u in m.shader.get_shader_uniform_list():
			var v: Variant = m.get_shader_parameter(u.name)
			if v is Texture2D: out.append(v)
	return out
