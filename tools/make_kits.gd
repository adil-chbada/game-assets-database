extends SceneTree
## Turns the downloaded kits into ready pieces: godot --headless --path . -s tools/make_kits.gd -- <kits.json> id ...
## One scene per piece in metres with a body to stand on, shared surfaces for the whole kit,
## and grid.meshlib for painting maps with a GridMap.
const ROOT := "res://model_library/kits/"
var kit := {}
var mats := {}
var flat: StandardMaterial3D
var before := 0
var after := 0
var tris := 0

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	for k: Dictionary in JSON.parse_string(FileAccess.get_file_as_string(a[0])):
		if k.id in a.slice(1):
			_kit(k)
	quit()

func _tex(n: Variant) -> Texture2D:
	return load(ROOT + str(kit.id) + "/textures/" + str(n) + ".png") if n else null

func _surfaces() -> void:
	mats = {}
	flat = StandardMaterial3D.new()
	flat.resource_name = str(kit.id) + "_paint"
	flat.vertex_color_use_as_albedo = true
	flat.vertex_color_is_srgb = true
	flat.roughness = 0.85
	flat = _keep(flat, "paint")
	for n: String in kit.mats:
		var m: Dictionary = kit.mats[n]
		var clear: bool = m.alpha == "BLEND" or m.color[3] < 0.98 or n.to_lower().contains("glass")
		var shiny: bool = kit.id == "wear" and (m.metal > 0.5 or m.rough < 0.2)
		if not m.base and not m.normal and not clear and not shiny and (m.emit == null or m.emit.max() < 0.05):
			continue
		var s := StandardMaterial3D.new()
		s.resource_name = n
		s.albedo_color = _col(m)
		s.albedo_texture = _tex(m.base)
		s.metallic = m.metal if m.orm else minf(m.metal, 0.6)
		s.roughness = m.rough
		if shiny: s.metallic = m.metal * 0.85
		if m.base and not m.orm:
			s.roughness = maxf(s.roughness, 0.75)
			s.metallic = 0.0
		if m.orm:
			s.roughness_texture = _tex(m.orm)
			s.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
			if s.metallic > 0.0:
				s.metallic_texture = s.roughness_texture
				s.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE
		if m.normal:
			s.normal_enabled = true
			s.normal_texture = _tex(m.normal)
		if m.emit != null and m.emit.max() > 0.05:
			s.emission_enabled = true
			s.emission = Color(m.emit[0], m.emit[1], m.emit[2]).linear_to_srgb()
			s.emission_texture = _tex(m.emit_tex)
			s.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY if m.emit_tex else BaseMaterial3D.EMISSION_OP_ADD
			s.emission_energy_multiplier = 1.6
		if clear:
			s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			if s.albedo_color.a > 0.9 and not m.base: s.albedo_color.a = 0.35
			s.roughness = 0.1
		elif m.alpha == "MASK":
			s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		if n.contains("Vertex") or n.contains("Alien_Body"):
			s.vertex_color_use_as_albedo = true
		if m.two and (clear or m.alpha == "MASK"):
			s.cull_mode = BaseMaterial3D.CULL_DISABLED
		mats[n] = _keep(s, n.to_snake_case().validate_filename().replace(" ", "_"))

func _col(m: Dictionary) -> Color:
	var c := Color(m.color[0], m.color[1], m.color[2], m.color[3])
	return c if m.get("srgb") else c.linear_to_srgb()

func _keep(m: Material, n: String) -> Material:
	var p: String = ROOT + str(kit.id) + "/materials/%s.tres" % n
	ResourceSaver.save(m, p)
	m.take_over_path(p)
	return m

var piece := "" ## the one being made: some surfaces share a name but not a colour
var number := 0

func _name(m: Material) -> String:
	if m == null: return ""
	if kit.get("look") and m.resource_name == "Texture":
		return kit.look[number % kit.look.size()]
	return piece + "/" + m.resource_name if kit.mats.has(piece + "/" + m.resource_name) else m.resource_name

func _surface(m: Material) -> Material:
	return mats.get(_name(m))

## one mesh: surfaces with the same material become one, plain colours go into the corners
func _mesh(src: Mesh, by: Transform3D) -> ArrayMesh:
	var tools := {}
	for i in src.get_surface_count():
		if src.surface_get_primitive_type(i) != Mesh.PRIMITIVE_TRIANGLES:
			continue
		var was: Material = src.surface_get_material(i)
		var m := _surface(was)
		before += 1
		if src.surface_get_array_len(i) < 3 or src.surface_get_array_index_len(i) == 0 and src.surface_get_array_len(i) % 3 != 0:
			continue
		var one := ArrayMesh.new()
		var arr := src.surface_get_arrays(i)
		arr[Mesh.ARRAY_BONES] = null
		arr[Mesh.ARRAY_WEIGHTS] = null
		arr[Mesh.ARRAY_TEX_UV2] = null
		arr[Mesh.ARRAY_TANGENT] = null
		if m == null:
			m = flat
			var c := Color.WHITE
			if was is BaseMaterial3D:
				c = _col(kit.mats[_name(was)]) if kit.mats.has(_name(was)) else was.albedo_color
			var cs := PackedColorArray()
			cs.resize(arr[Mesh.ARRAY_VERTEX].size())
			cs.fill(c)
			arr[Mesh.ARRAY_COLOR] = cs
			arr[Mesh.ARRAY_TEX_UV] = null
		elif not (m as BaseMaterial3D).vertex_color_use_as_albedo:
			arr[Mesh.ARRAY_COLOR] = null
		if arr[Mesh.ARRAY_NORMAL] == null or arr[Mesh.ARRAY_VERTEX].is_empty(): continue
		one.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		if not tools.has(m):
			tools[m] = SurfaceTool.new()
			tools[m].begin(Mesh.PRIMITIVE_TRIANGLES)
		tools[m].append_from(one, 0, by)
	var im := ImporterMesh.new()
	for m: Material in tools:
		var st: SurfaceTool = tools[m]
		st.index()
		if m is BaseMaterial3D and m.normal_enabled:
			st.generate_tangents()
		st.optimize_indices_for_cache()
		im.add_surface(Mesh.PRIMITIVE_TRIANGLES, st.commit_to_arrays(), [], {}, m)
		after += 1
	if im.get_surface_count() == 0:
		return ArrayMesh.new()
	im.generate_lods(60.0, -1.0, [])
	var out := im.get_mesh()
	for i in out.get_surface_count():
		tris += (out.surface_get_array_index_len(i) if out.surface_get_array_index_len(i) > 0 else out.surface_get_array_len(i)) / 3
	return out

func _load(p: String) -> Node:
	var doc: GLTFDocument = FBXDocument.new() if p.to_lower().ends_with(".fbx") else GLTFDocument.new()
	var st: GLTFState = FBXState.new() if p.to_lower().ends_with(".fbx") else GLTFState.new()
	st.set_handle_binary_image_mode(GLTFState.HANDLE_BINARY_IMAGE_MODE_DISCARD_TEXTURES)
	if doc.append_from_file(p, st) != OK:
		return null
	return doc.generate_scene(st)

func _world(n: Node3D, top: Node) -> Transform3D:
	var t := Transform3D()
	var q: Node = n
	while q != top and q is Node3D:
		t = q.transform * t
		q = q.get_parent()
	return (top as Node3D).transform * t if top is Node3D else t

func _size(src: Node) -> float:
	var b := AABB()
	for m: MeshInstance3D in src.find_children("*", "MeshInstance3D", true, false):
		var o := _world(m, src) * m.mesh.get_aabb()
		b = o if b.size == Vector3.ZERO else b.merge(o)
	return b.get_longest_axis_size()

func _kit(k: Dictionary) -> void:
	kit = k
	before = 0; after = 0; tris = 0
	var dir := ROOT + str(k.id)
	for d: String in ["pieces", "meshes", "materials"]:
		if DirAccess.dir_exists_absolute(dir + "/" + d):
			for f in DirAccess.get_files_at(dir + "/" + d): DirAccess.remove_absolute(dir + "/" + d + "/" + f)
		DirAccess.make_dir_recursive_absolute(dir + "/" + d)
	_surfaces()
	var lib := MeshLibrary.new()
	var pieces := []
	var s: float = k.scale
	for f: Array in k.files:
		piece = f[0]
		number += 1
		var src := _load(f[1])
		if src == null:
			print("  not read: ", f[0]); continue
		var root := Node3D.new()
		root.name = String(f[0]).to_pascal_case()
		var ap: AnimationPlayer = null
		var skel := src.find_children("*", "Skeleton3D", true, false)
		for x in src.find_children("*", "AnimationPlayer", true, false):
			ap = x
		s = k.scale
		if k.fit.has(piece):
			s = k.fit[piece] / _size(src)
		var ms := src.find_children("*", "MeshInstance3D", true, false)
		if src is MeshInstance3D: ms.push_front(src)
		for x in src.find_children("*", "ImporterMeshInstance3D", true, false): print("  importer mesh left in ", f[0])
		# two of the older kits were saved where they stood in their maker's scene: bring the pieces home
		if k.id in ["racing", "space"] and src is Node3D:
			var o := AABB()
			for mi: MeshInstance3D in ms:
				var q := _world(mi, src) * mi.mesh.get_aabb()
				o = q if o.size == Vector3.ZERO else o.merge(q)
			var c := o.get_center() if k.id == "racing" else Vector3(2.0, 0, 1.5)
			src.position -= Vector3(c.x, 0, c.z)
		var box := AABB()
		var got := 0
		if skel.size() > 0 or (ap != null and ap.get_animation_list().size() > 0):
			# moving pieces keep their parts; the whole thing gets the scale
			src.name = "Model"
			if src is Node3D: src.scale *= s
			root.add_child(src)
			for mi: MeshInstance3D in ms:
				var am := mi.mesh as ArrayMesh
				if am == null: continue
				for i in am.get_surface_count():
					var m := _surface(am.surface_get_material(i))
					if m: am.surface_set_material(i, m)
				before += am.get_surface_count(); after += am.get_surface_count()
				for i in am.get_surface_count(): tris += am.surface_get_array_index_len(i) / 3
				var bb := _world(mi, root) * am.get_aabb()
				box = bb if got == 0 else box.merge(bb)
				got += 1
		else:
			for mi: MeshInstance3D in ms:
				if mi.mesh == null: continue
				var t := _world(mi, src)
				var one := ms.size() == 1
				# the mesh takes turn and size, the node keeps the place so that wheels and doors can move
				var by := Transform3D(t.basis.scaled(Vector3.ONE * s), t.origin * s if one else Vector3.ZERO)
				var am := _mesh(mi.mesh, by)
				if am.get_surface_count() == 0: continue
				var part := String(mi.name).to_snake_case().validate_node_name()
				var mp: String = dir + "/meshes/%s.res" % (f[0] if one else f[0] + "__" + part)
				ResourceSaver.save(am, mp, ResourceSaver.FLAG_COMPRESS)
				am.take_over_path(mp)
				var n := MeshInstance3D.new()
				n.name = "Mesh" if one else mi.name
				n.mesh = am
				if not one: n.position = t.origin * s
				root.add_child(n)
				var bb := n.transform * am.get_aabb()
				box = bb if got == 0 else box.merge(bb)
				got += 1
			src.free()
		if got == 0:
			print("  empty: ", f[0]); root.free(); continue
		# a body: exact for what one stands in or on, simple for things to pick up and push
		var shapes := []
		var body := StaticBody3D.new()
		body.name = "Body"
		root.add_child(body)
		var small := box.get_longest_axis_size() < 1.3
		for mi in root.find_children("*", "MeshInstance3D", true, false):
			var sh: Shape3D
			if small: sh = mi.mesh.create_convex_shape(true, true)
			else: sh = mi.mesh.create_trimesh_shape()
			if sh == null: continue
			var c := CollisionShape3D.new()
			c.shape = sh
			c.name = "Shape%d" % (shapes.size() / 2)
			c.transform = _world(mi, root)
			if sh is ConcavePolygonShape3D and not c.transform.basis.is_equal_approx(Basis()):
				var fs := (sh as ConcavePolygonShape3D).get_faces()
				for i in fs.size(): fs[i] = c.transform * fs[i]
				(sh as ConcavePolygonShape3D).set_faces(fs)
				c.transform = Transform3D()
			body.add_child(c)
			shapes.append_array([sh, c.transform])
		for n in root.find_children("*", "", true, false): n.owner = root
		var ps := PackedScene.new()
		ps.pack(root)
		var anims: Array = Array(ap.get_animation_list()) if ap and is_instance_valid(ap) else []
		ResourceSaver.save(ps, dir + "/pieces/%s.scn" % f[0], ResourceSaver.FLAG_COMPRESS)
		if ms.size() == 1 and skel.is_empty() and anims.is_empty():
			var i := lib.get_last_unused_item_id()
			lib.create_item(i)
			lib.set_item_name(i, f[0])
			lib.set_item_mesh(i, (root.get_node("Mesh") as MeshInstance3D).mesh)
			lib.set_item_shapes(i, shapes)
		var z := box.size
		var row := {"id": f[0], "size": [snappedf(z.x, 0.01), snappedf(z.y, 0.01), snappedf(z.z, 0.01)], "low": snappedf(box.position.y, 0.01), "at": [snappedf(box.get_center().x, 0.01), snappedf(box.get_center().z, 0.01)]}
		if ms.size() > 1: row.parts = ms.size()
		if anims.size() > 0: row.clips = anims
		pieces.append(row)
		root.free()
	ResourceSaver.save(lib, dir + "/grid.meshlib", ResourceSaver.FLAG_COMPRESS)
	var info := {"pieces": pieces, "surfaces_before": before, "surfaces_now": after, "tris": tris, "materials": DirAccess.get_files_at(dir + "/materials").size(), "scale": s, "repo": k.repo, "folder": k.folder}
	var w := FileAccess.open(dir + "/kit.json", FileAccess.WRITE)
	w.store_string(JSON.stringify(info, "\t"))
	print("%s: %d pieces, %d surfaces -> %d, %d triangles" % [k.id, pieces.size(), before, after, tris])
