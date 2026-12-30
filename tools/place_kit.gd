extends RefCounted
## Builds a place out of floors, walls and models of the library. Every measure is in metres.
const LIB := "res://model_library/"
const MatTool := preload("res://tools/make_materials.gd")

var root: Node3D
var id: String
var props: Node3D
var spots_: Node3D
var body: StaticBody3D
var over: Node3D
var paths: Dictionary
var uses := {}
var mats := {}
var rng := RandomNumberGenerator.new()
var _faces := {"Walls": {}, "Ceiling": {}}
var _n := {}

func _init(place: String, index: Dictionary, seed_: int = 1) -> void:
	id = place
	paths = index
	rng.seed = seed_
	root = Node3D.new()
	root.name = place.to_pascal_case()
	root.set_script(load(LIB + "shared/place.gd"))
	props = _node("Props")
	spots_ = _node("Spots")
	body = StaticBody3D.new()
	body.name = "Body"
	_own(root, body)

func _own(parent: Node, n: Node) -> void:
	parent.add_child(n, true)
	n.owner = root

func _node(n: String) -> Node3D:
	var x := Node3D.new()
	x.name = n
	_own(root, x)
	return x

func mat(m: String) -> Material:
	mats[m] = true
	return load(LIB + "materials/%s/%s.tres" % [m, m])

# ---- models

## One model of the library: where, turned how much, how high, how big.
func put(what: String, x: float, z: float, turn: float = 0.0, y: float = 0.0, k: float = 1.0, parent: Node3D = null) -> Node3D:
	uses[what] = uses.get(what, 0) + 1
	var n := (load(LIB + "%s/%s.tscn" % [paths[what], what]) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE) as Node3D
	_n[what] = _n.get(what, 0) + 1
	n.name = "%s_%d" % [what, _n[what]]
	n.position = Vector3(x, y, z)
	n.rotation_degrees.y = turn
	n.scale = Vector3.ONE * k
	_own(parent if parent else props, n)
	return n

## One piece of a kit.
func part(kit: String, piece: String, x: float, z: float, turn: float = 0.0, y: float = 0.0, k: float = 1.0) -> Node3D:
	if not kits.has(kit): kits[kit] = {}
	kits[kit][piece] = kits[kit].get(piece, 0) + 1
	var f := LIB + "kits/%s/pieces/%s.scn" % [kit, piece]
	if not ResourceLoader.exists(f):
		push_error("no piece %s in %s" % [piece, kit]); return Node3D.new()
	var n := (load(f) as PackedScene).instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE) as Node3D
	_n[piece] = _n.get(piece, 0) + 1
	n.name = "%s_%d" % [piece, _n[piece]]
	n.position = Vector3(x, y, z)
	n.rotation_degrees.y = turn
	n.scale = Vector3.ONE * k
	_own(props, n)
	return n

var kits := {}

## A body that nobody sees: over the gaps between boards, or where a model has none.
func solid(at: Vector3, size: Vector3) -> void:
	var c := CollisionShape3D.new()
	c.shape = BoxShape3D.new()
	(c.shape as BoxShape3D).size = size
	c.position = at
	_own(body, c)

## A piece or model that opens when someone comes near; the way to walk goes through it.
func door(n: Node3D, how := "sink", reach := 2.6, hinge := Vector3.ZERO) -> Node3D:
	var d: Node3D = (load(LIB + "shared/door.gd") as GDScript).new()
	_n["Door"] = _n.get("Door", 0) + 1
	d.name = "Door_%d" % _n["Door"]
	d.transform = n.transform
	d.how = how
	d.reach = reach
	d.hinge = hinge
	_own(props, d)
	n.get_parent().remove_child(n)
	n.owner = null
	n.transform = Transform3D()
	_own(d, n)
	doors.append(n)
	return d
var doors: Array[Node3D] = []

## A map drawn with letters: every letter is a piece and its turn. The first line is the back, the middle of the drawing is 0, 0.
func grid(kit: String, cell: float, rows: Array, key: Dictionary, y: float = 0.0) -> void:
	for j in rows.size():
		for i in rows[j].length():
			var c: String = rows[j][i]
			if key.has(c):
				part(kit, key[c][0], (i - (rows[j].length() - 1) * 0.5) * cell, (j - (rows.size() - 1) * 0.5) * cell, key[c][1], y)

## Pieces thrown about by chance inside a frame, away from the points in `keep` (each x, z, distance).
func strew(kit: String, from: Array, count: int, x0: float, z0: float, x1: float, z1: float, keep: Array = [], k0: float = 0.85, k1: float = 1.2, y: float = 0.0) -> void:
	var done := []
	var tries := 0
	while done.size() < count and tries < count * 30:
		tries += 1
		var p := Vector2(rng.randf_range(x0, x1), rng.randf_range(z0, z1))
		var ok := true
		for a: Array in keep:
			if a.size() == 3: ok = ok and p.distance_to(Vector2(a[0], a[1])) > a[2]
			else: ok = ok and not Rect2(a[0], a[1], a[2] - a[0], a[3] - a[1]).has_point(p)
		for q: Vector2 in done:
			ok = ok and p.distance_to(q) > 1.2
		if ok:
			done.append(p)
			part(kit, from[rng.randi() % from.size()], p.x, p.y, rng.randf() * 360.0, y, rng.randf_range(k0, k1))

func hang(what: String, x: float, y: float, z: float, turn: float = 0.0, k: float = 1.0) -> Node3D:
	if over == null:
		over = _node("OnCeiling")
	return put(what, x, z, turn, y, k, over)

## Many copies of a small thing in a heap, drawn as one.
func heap(what: String, count: int, at: Vector3, w: float, d: float, up: float = 0.5) -> void:
	uses[what] = uses.get(what, 0) + count
	var src := (load(LIB + "%s/%s.tscn" % [paths[what], what]) as PackedScene).instantiate()
	var mi: MeshInstance3D = src.find_children("*", "MeshInstance3D", true, false)[0]
	var s := mi.mesh.get_aabb().size.length() * 0.52
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mi.mesh
	mm.instance_count = count
	var per := maxi(1, int(w / s)) * maxi(1, int(d / s))
	for i in count:
		var layer := i / per
		var j := i % per
		var nx := maxi(1, int(w / s))
		var shrink := 1.0 - 0.14 * layer
		var p := Vector3(((j % nx) + 0.5) / nx - 0.5, 0, (floorf(j / float(nx)) + 0.5) / (per / nx) - 0.5) * Vector3(w, 0, d) * shrink
		p += Vector3(rng.randf_range(-0.2, 0.2) * s, layer * s * up + rng.randf_range(0, 0.1) * s, rng.randf_range(-0.2, 0.2) * s)
		mm.set_instance_transform(i, Transform3D(Basis.from_euler(Vector3(rng.randf() * TAU, rng.randf() * TAU, rng.randf() * TAU)), at + p))
	var n := MultiMeshInstance3D.new()
	n.name = "Heap_" + what
	n.multimesh = mm
	n.visibility_range_end = 22.0
	_own(props, n)
	src.free()

func light(x: float, y: float, z: float, color: String, energy: float, reach: float, shadow := false, in_roof := false) -> void:
	var l := OmniLight3D.new()
	l.name = "Light"
	l.position = Vector3(x, y, z)
	l.light_color = Color(color)
	l.light_energy = energy
	l.omni_range = reach
	l.omni_attenuation = 1.2
	l.shadow_enabled = shadow
	l.distance_fade_enabled = true
	l.distance_fade_begin = 45.0
	l.distance_fade_length = 12.0
	if not has_lights:
		has_lights = _node("Lights")
	_own(has_lights, l)

var has_lights: Node3D

func spot(kind: String, x: float, z: float, turn: float = 0.0, y: float = 0.0) -> void:
	if _high.is_valid(): y += y_at(x, z)
	var m := Marker3D.new()
	_n[kind] = _n.get(kind, 0) + 1
	m.name = "%s_%d" % [kind, _n[kind]]
	m.position = Vector3(x, y, z)
	m.rotation_degrees.y = turn
	_own(spots_, m)

# ---- floors and walls, with pictures that keep their real size

func _quad(group: String, m: String, a: Vector3, b: Vector3, c: Vector3, d: Vector3, ua: Vector2, ub: Vector2, uc: Vector2, ud: Vector2) -> void:
	var g: Dictionary = _faces[group]
	if not g.has(m):
		g[m] = SurfaceTool.new()
		(g[m] as SurfaceTool).begin(Mesh.PRIMITIVE_TRIANGLES)
	var st: SurfaceTool = g[m]
	var n := (c - a).cross(b - a).normalized()
	for v: Array in [[a, ua], [b, ub], [c, uc], [a, ua], [c, uc], [d, ud]]:
		st.set_normal(n)
		st.set_uv(v[1])
		st.add_vertex(v[0])

var _high: Callable

## Natural ground, one corner a metre: high(x, z) gives the height, mark(x, z) a colour (R path, B shade). Steep sides turn to rock.
func terrain(m: String, x0: int, z0: int, x1: int, z1: int, high: Callable, mark: Callable) -> void:
	_high = high
	var w := x1 - x0 + 1
	var d := z1 - z0 + 1
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var uv := PackedVector2Array()
	var c := PackedColorArray()
	var hs := PackedFloat32Array()
	for j in d:
		for i in w:
			var x := float(x0 + i)
			var z := float(z0 + j)
			var y: float = high.call(x, z)
			hs.append(y)
			v.append(Vector3(x, y, z))
			var nn := Vector3(high.call(x - 0.5, z) - high.call(x + 0.5, z), 1.0, high.call(x, z - 0.5) - high.call(x, z + 0.5)).normalized()
			n.append(nn)
			uv.append(Vector2(x, z))
			var q: Color = mark.call(x, z)
			q.g = maxf(q.g, smoothstep(0.24, 0.42, 1.0 - nn.y))
			c.append(q)
	var ix := PackedInt32Array()
	for j in d - 1:
		for i in w - 1:
			var k := j * w + i
			ix.append_array([k, k + 1, k + w, k + 1, k + w + 1, k + w])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = n
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_COLOR] = c
	arr[Mesh.ARRAY_INDEX] = ix
	var st := SurfaceTool.new()
	st.create_from_arrays(arr)
	st.generate_tangents()
	var im := ImporterMesh.new()
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, st.commit_to_arrays(), [], {}, mat(m))
	im.generate_lods(60.0, -1.0, [])
	DirAccess.make_dir_recursive_absolute(LIB + "places/%s/" % id)
	var f := LIB + "places/%s/%s_ground.res" % [id, id]
	ResourceSaver.save(im.get_mesh(), f, ResourceSaver.FLAG_COMPRESS)
	var mi := MeshInstance3D.new()
	mi.name = "Ground"
	mi.mesh = load(f)
	_own(root, mi)
	var cs := CollisionShape3D.new()
	var sh := HeightMapShape3D.new()
	sh.map_width = w
	sh.map_depth = d
	sh.map_data = hs
	cs.shape = sh
	cs.position = Vector3((x0 + x1) * 0.5, 0, (z0 + z1) * 0.5)
	cs.name = "GroundShape"
	_own(body, cs)

func y_at(x: float, z: float) -> float:
	return _high.call(x, z) if _high.is_valid() else 0.0

## One model standing on the terrain, a little sunk so that no side hangs.
func on(what: String, x: float, z: float, turn: float = 0.0, k: float = 1.0, sink: float = 0.0) -> Node3D:
	return put(what, x, z, turn, y_at(x, z) - sink, k)

## Models of the library thrown about by chance. ok(x, z) says where they may stand.
func throw(from: Array, count: int, x0: float, z0: float, x1: float, z1: float, apart: float, ok: Callable, k0: float = 0.85, k1: float = 1.25, sink: float = 0.0) -> void:
	var done := []
	var tries := 0
	while done.size() < count and tries < count * 40:
		tries += 1
		var p := Vector2(rng.randf_range(x0, x1), rng.randf_range(z0, z1))
		if not ok.call(p.x, p.y) or done.any(func(q: Vector2) -> bool: return p.distance_to(q) < apart):
			continue
		done.append(p)
		on(from[rng.randi() % from.size()], p.x, p.y, rng.randf() * 360.0, rng.randf_range(k0, k1), sink)

## The same with the pieces of a kit.
func throw_parts(kit: String, from: Array, count: int, x0: float, z0: float, x1: float, z1: float, apart: float, ok: Callable, k0: float = 0.85, k1: float = 1.25) -> void:
	var done := []
	var tries := 0
	while done.size() < count and tries < count * 40:
		tries += 1
		var p := Vector2(rng.randf_range(x0, x1), rng.randf_range(z0, z1))
		if not ok.call(p.x, p.y) or done.any(func(q: Vector2) -> bool: return p.distance_to(q) < apart):
			continue
		done.append(p)
		part(kit, from[rng.randi() % from.size()], p.x, p.y, rng.randf() * 360.0, y_at(p.x, p.y) - 0.04, rng.randf_range(k0, k1))

## Small plants by the thousand, drawn in blocks of 14 m.
func sow(what: String, count: int, x0: float, z0: float, x1: float, z1: float, ok: Callable, k0: float, k1: float, reach := 34.0, tint := Color.WHITE, tint2 := Color.WHITE) -> void:
	uses[what] = uses.get(what, 0) + count
	var src := (load(LIB + "%s/%s.tscn" % [paths[what], what]) as PackedScene).instantiate()
	var mi: MeshInstance3D = src.find_children("*", "MeshInstance3D", true, false)[0]
	var blocks := {}
	for i in count:
		var p := Vector2(rng.randf_range(x0, x1), rng.randf_range(z0, z1))
		if not ok.call(p.x, p.y): continue
		var b := Vector2i(floori(p.x / 14.0), floori(p.y / 14.0))
		if not blocks.has(b): blocks[b] = []
		blocks[b].append(p)
	for b: Vector2i in blocks:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = mi.mesh
		mm.instance_count = blocks[b].size()
		var o := Vector3((b.x + 0.5) * 14.0, 0, (b.y + 0.5) * 14.0)
		o.y = y_at(o.x, o.z)
		for i in blocks[b].size():
			var p: Vector2 = blocks[b][i]
			var k := rng.randf_range(k0, k1)
			mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * k), Vector3(p.x, y_at(p.x, p.y) - 0.02, p.y) - o))
			mm.set_instance_color(i, tint.lerp(tint2, rng.randf()))
		var n := MultiMeshInstance3D.new()
		n.name = "%s_%d_%d" % [what, b.x, b.y]
		n.multimesh = mm
		n.position = o
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.visibility_range_end = reach
		_own(props, n)
	src.free()

## Ground with an uneven round edge: an island. `at` is the middle of its top.
func disc(m: String, at: Vector3, a: float, b: float, thick: float, seed_: int) -> void:
	var n := 30
	var pts := []
	for i in n:
		var t := TAU * i / n
		var r := 1.0 + 0.07 * sin(t * 2.0 + seed_) + 0.05 * sin(t * 3.0 + seed_ * 1.7) + 0.03 * sin(t * 5.0 + seed_ * 0.6)
		pts.append(Vector3(cos(t) * a * r, 0, sin(t) * b * r))
	var solid := PackedVector3Array()
	for i in n:
		var p: Vector3 = at + pts[i]
		var q: Vector3 = at + pts[(i + 1) % n]
		var p2: Vector3 = at + pts[i] * 1.08 - Vector3.UP * thick
		var q2: Vector3 = at + pts[(i + 1) % n] * 1.08 - Vector3.UP * thick
		_quad("Walls", m, at, p, q, at, Vector2(at.x, at.z), Vector2(p.x, p.z), Vector2(q.x, q.z), Vector2(at.x, at.z))
		_quad("Walls", m, q, p, p2, q2, Vector2(q.x, q.z), Vector2(p.x, p.z), Vector2(p2.x, p2.z), Vector2(q2.x, q2.z))
		solid.append_array([p, p2])
	mat(m)
	var c := CollisionShape3D.new()
	var sh := ConvexPolygonShape3D.new()
	sh.points = solid
	c.shape = sh
	_own(body, c)

## A box from its middle and size, seen on the sides asked for ("x X y Y z Z"), turned round its middle.
func box(m: String, at: Vector3, size: Vector3, turn: float = 0.0, solid := true, sides := "xXyYzZ", group := "Walls", top := "") -> void:
	var h := size * 0.5
	var b := Basis(Vector3.UP, deg_to_rad(turn))
	var p := func(x: float, y: float, z: float) -> Vector3: return at + b * (Vector3(x, y, z) * h)
	var ox := at.x if turn == 0.0 else 0.0
	var oz := at.z if turn == 0.0 else 0.0
	var y0 := at.y - h.y
	var y1 := at.y + h.y
	if "Y" in sides:
		_quad(group, top if top != "" else m, p.call(-1, 1, -1), p.call(1, 1, -1), p.call(1, 1, 1), p.call(-1, 1, 1), Vector2(ox - h.x, oz - h.z), Vector2(ox + h.x, oz - h.z), Vector2(ox + h.x, oz + h.z), Vector2(ox - h.x, oz + h.z))
	if "y" in sides:
		_quad(group, m, p.call(-1, -1, 1), p.call(1, -1, 1), p.call(1, -1, -1), p.call(-1, -1, -1), Vector2(ox - h.x, oz + h.z), Vector2(ox + h.x, oz + h.z), Vector2(ox + h.x, oz - h.z), Vector2(ox - h.x, oz - h.z))
	if "Z" in sides:
		_quad(group, m, p.call(-1, 1, 1), p.call(1, 1, 1), p.call(1, -1, 1), p.call(-1, -1, 1), Vector2(ox - h.x, -y1), Vector2(ox + h.x, -y1), Vector2(ox + h.x, -y0), Vector2(ox - h.x, -y0))
	if "z" in sides:
		_quad(group, m, p.call(1, 1, -1), p.call(-1, 1, -1), p.call(-1, -1, -1), p.call(1, -1, -1), Vector2(-ox - h.x, -y1), Vector2(-ox + h.x, -y1), Vector2(-ox + h.x, -y0), Vector2(-ox - h.x, -y0))
	if "X" in sides:
		_quad(group, m, p.call(1, 1, 1), p.call(1, 1, -1), p.call(1, -1, -1), p.call(1, -1, 1), Vector2(-oz - h.z, -y1), Vector2(-oz + h.z, -y1), Vector2(-oz + h.z, -y0), Vector2(-oz - h.z, -y0))
	if "x" in sides:
		_quad(group, m, p.call(-1, 1, -1), p.call(-1, 1, 1), p.call(-1, -1, 1), p.call(-1, -1, -1), Vector2(oz - h.z, -y1), Vector2(oz + h.z, -y1), Vector2(oz + h.z, -y0), Vector2(oz - h.z, -y0))
	mat(m)
	if top != "":
		mat(top)
	if solid:
		var c := CollisionShape3D.new()
		c.name = "Shape"
		var s := BoxShape3D.new()
		s.size = size
		c.shape = s
		c.position = at
		c.rotation_degrees.y = turn
		if group == "Ceiling":
			if not roof_body:
				roof_body = StaticBody3D.new()
				roof_body.name = "CeilingBody"
				_own(root, roof_body)
			_own(roof_body, c)
		else:
			_own(body, c)

var roof_body: StaticBody3D

func floor_(m: String, x0: float, z0: float, x1: float, z1: float, y: float = 0.0, thick: float = 0.3) -> void:
	box(m, Vector3((x0 + x1) * 0.5, y - thick * 0.5, (z0 + z1) * 0.5), Vector3(absf(x1 - x0), thick, absf(z1 - z0)))

func ceiling(m: String, x0: float, z0: float, x1: float, z1: float, y: float, thick: float = 0.2) -> void:
	box(m, Vector3((x0 + x1) * 0.5, y + thick * 0.5, (z0 + z1) * 0.5), Vector3(absf(x1 - x0), thick, absf(z1 - z0)), 0.0, true, "xXyYzZ", "Ceiling")

## A straight wall along x or z. Holes are [from, to, bottom, top] measured along the wall from its start.
func wall(m: String, x0: float, z0: float, x1: float, z1: float, high: float, holes: Array = [], thick: float = 0.2, y: float = 0.0, inside := "") -> void:
	var along := Vector3(x1 - x0, 0, z1 - z0)
	var long := along.length()
	var dir := along / long
	var turn := rad_to_deg(atan2(-dir.z, dir.x))
	var piece := func(a: float, b: float, lo: float, hi: float) -> void:
		if b - a < 0.01 or hi - lo < 0.01:
			return
		var c := Vector3(x0, y, z0) + dir * (a + b) * 0.5 + Vector3.UP * (lo + hi) * 0.5
		# straight walls keep their picture in line with the world, so pieces meet without a seam
		if absf(dir.z) < 0.01:
			box(m, c, Vector3(b - a, hi - lo, thick))
		elif absf(dir.x) < 0.01:
			box(m, c, Vector3(thick, hi - lo, b - a))
		else:
			box(m, c, Vector3(b - a, hi - lo, thick), turn)
	var at := 0.0
	var list := holes.duplicate()
	list.sort_custom(func(p: Array, q: Array) -> bool: return p[0] < q[0])
	for h: Array in list:
		piece.call(at, h[0], 0.0, high)
		piece.call(h[0], h[1], 0.0, h[2])
		piece.call(h[0], h[1], h[3], high)
		at = h[1]
	piece.call(at, long, 0.0, high)

## Cloth over a stall: hangs between its two long sides.
func cloth(m: String, at: Vector3, w: float, d: float, drop: float, tilt: float = 0.0, turn: float = 0.0) -> void:
	mat(m)
	var b := Basis(Vector3.UP, deg_to_rad(turn))
	var n := 6
	for i in n:
		for j in 4:
			var q: Array[Vector3] = []
			var u: Array[Vector2] = []
			for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
				var x := (i + c.x) / n
				var z := (j + c.y) / 4.0
				q.append(at + b * Vector3((x - 0.5) * w, -drop * sin(x * PI) * (0.6 + 0.4 * sin(z * PI)) - tilt * z, (z - 0.5) * d))
				u.append(Vector2(x * w, z * d))
			_quad("Walls", m, q[0], q[1], q[2], q[3], u[0], u[1], u[2], u[3])

# ---- done: one mesh for each group, a way for enemies to walk, and the file

func save(walk := true) -> Dictionary:
	var dir := LIB + "places/%s/" % id
	DirAccess.make_dir_recursive_absolute(dir)
	for g: String in _faces:
		if _faces[g].is_empty():
			continue
		var mesh := ArrayMesh.new()
		for m: String in _faces[g]:
			var st: SurfaceTool = _faces[g][m]
			st.index()
			st.generate_tangents()
			st.set_material(mat(m))
			st.commit(mesh)
		var f := dir + "%s_%s.res" % [id, g.to_lower()]
		ResourceSaver.save(mesh, f, ResourceSaver.FLAG_COMPRESS)
		var mi := MeshInstance3D.new()
		mi.name = g
		mi.mesh = load(f)
		_own(root, mi)
	if walk:
		var nav := NavigationRegion3D.new()
		nav.name = "Walk"
		var nm := NavigationMesh.new()
		nm.agent_radius = 0.4
		nm.edge_max_error = 0.8
		nm.agent_height = 1.75
		nm.agent_max_climb = 0.3
		nm.cell_size = 0.1
		nm.cell_height = 0.1
		nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
		nm.geometry_source_geometry_mode = NavigationMesh.SOURCE_GEOMETRY_ROOT_NODE_CHILDREN
		var src := NavigationMeshSourceGeometryData3D.new()
		var way: Window = (Engine.get_main_loop() as SceneTree).root
		root.reach = 0.0
		way.add_child(root)
		nm.geometry_collision_mask = 1
		var bodies := []
		for d in doors: bodies += d.find_children("*", "CollisionObject3D", true, false) + ([d] if d is CollisionObject3D else [])
		for b: CollisionObject3D in bodies: b.collision_layer = 0
		NavigationServer3D.parse_source_geometry_data(nm, src, root)
		for b: CollisionObject3D in bodies: b.collision_layer = 1
		way.remove_child(root)
		root.reach = 42.0
		NavigationServer3D.bake_from_source_geometry_data(nm, src)
		var f := dir + id + "_walk.res"
		ResourceSaver.save(nm, f, ResourceSaver.FLAG_COMPRESS)
		nav.navigation_mesh = load(f)
		_own(root, nav)
	root.set_meta("model_id", id)
	var low := 0.0
	for mi: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var t := mi.transform
		var q := mi.get_parent()
		while q != root and q is Node3D:
			t = q.transform * t
			q = q.get_parent()
		low = minf(low, (t * mi.get_aabb()).position.y)
	root.set_meta("low", low) # how deep the place goes, for the ground around it
	var ps := PackedScene.new()
	var e := ps.pack(root)
	if e != OK:
		push_error("pack %s %d" % [id, e])
	ResourceSaver.save(ps, dir + id + ".tscn")
	var tris := 0
	var draws := 0
	for mi: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			tris += (mi.mesh as ArrayMesh).surface_get_array_index_len(s) / 3
			draws += 1
	var used: Array = uses.keys()
	used.sort()
	var m2: Array = mats.keys()
	m2.sort()
	var out := {"id": id, "uses": used, "counts": uses, "kits": kits, "low": low, "materials": m2, "tris": tris, "draws": draws, "things": props.get_child_count() + (over.get_child_count() if over else 0), "spots": spots_.get_child_count(), "walk": (root.get_node("Walk") as NavigationRegion3D).navigation_mesh.get_polygon_count() if walk else 0}
	FileAccess.open(dir + "place.json", FileAccess.WRITE).store_string(JSON.stringify(out, " "))
	root.free()
	return out
