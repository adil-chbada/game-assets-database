class_name Board
extends RefCounted
## Kits and places are too big to stand in a row: a board with their picture stands for them, a few pieces in front.

static func make(id: String) -> Node3D:
	var d: Dictionary = Lib.models[id]
	var root := Node3D.new()
	root.name = id.to_pascal_case()
	var tex: Texture2D = load(str(Lib.ROOT, d.path, "/card.jpg"))
	var w := 3.2
	var h := w * tex.get_height() / tex.get_width()
	if h > 2.5:
		w *= 2.5 / h
		h = 2.5
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color("#4a3a2c")
	wood.roughness = 0.8
	_box(root, Vector3(w + 0.16, h + 0.16, 0.07), Vector3(0, 0.75 + h * 0.5, 0), wood)
	for s: float in [-1.0, 1.0]:
		_box(root, Vector3(0.09, h + 0.9, 0.09), Vector3(s * w * 0.42, (h + 0.9) * 0.5, -0.07), wood)
	var pic := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(w, h)
	pic.mesh = q
	pic.position = Vector3(0, 0.75 + h * 0.5, 0.04)
	var m := StandardMaterial3D.new()
	m.albedo_texture = tex
	m.albedo_color = Color(0.86, 0.86, 0.86)
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	pic.material_override = m
	pic.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(pic)
	var body := StaticBody3D.new()
	var c := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(w, h + 0.9, 0.25)
	c.shape = b
	c.position.y = (h + 0.9) * 0.5
	body.add_child(c)
	root.add_child(body)
	var show: Array = d.get("show", [])
	for i in show.size():
		var p: String = Lib.ROOT + d.path + "/pieces/%s.scn" % show[i].id
		if not ResourceLoader.exists(p):
			continue
		var n: Node3D = (load(p) as PackedScene).instantiate()
		var z: Array = show[i].size
		var k: float = minf(1.0, 0.62 / maxf(0.05, maxf(maxf(z[0], z[2]), z[1] * 0.8)))
		n.scale = Vector3.ONE * k
		n.position = Vector3((i - (show.size() - 1) * 0.5) * 0.72 - show[i].at[0] * k, -show[i].low * k, 0.75 - show[i].at[1] * k)
		root.add_child(n)
	return root

static func _box(to: Node3D, size: Vector3, at: Vector3, m: Material) -> void:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = m
	mi.position = at
	to.add_child(mi)
