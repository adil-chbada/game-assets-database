class_name Planet
extends Node3D
## Builds one planet from its theme file: ground, sky, plants, and every model of its style.

const N := 151
const CELL := 2.0
const SIZE := (N - 1) * CELL
const EDGE := 104.0
const MASK := 256

var theme: Dictionary
var heights := PackedFloat32Array()
var roamers: Array[Roamer] = []
var homes: Dictionary = {}
var env: WorldEnvironment
var sun: DirectionalLight3D
var pad := Vector3(0, 0, 11.5)
var _roads: Array = []
var _shades: Array = []
var _noise := FastNoiseLite.new()
var _rng := RandomNumberGenerator.new()
var _spots: Array = []
var lite := false
var phone := false
var see := 1000.0 # how far away the models are drawn and moved
var place_node: Node3D
var roof_shown := true
var spots_shown := false
var test_foes_on := false
var _spot_markers: Node3D
var _test_foes: Array[Roamer] = []

func build(t: Dictionary, progress: Callable) -> void:
	theme = t
	name = String(t.id).to_pascal_case()
	phone = OS.has_feature("mobile")
	var soft := Lib.is_software()
	lite = OS.has_feature("web") or phone or soft
	if soft:
		get_viewport().msaa_3d = Viewport.MSAA_DISABLED
		see = 42.0
	_noise.seed = int(t.ground.seed)
	_noise.frequency = 0.018
	_noise.fractal_octaves = 3
	_rng.seed = int(t.ground.seed)
	if t.has("place"):
		await _only_place(progress)
		return
	_plan()
	start = Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO)
	await progress.call(0.08)
	_heights()
	await progress.call(0.18)
	await _sky()
	await _models(progress)
	await progress.call(0.6)
	_ground()
	await progress.call(0.7)
	for s: Dictionary in t.scatter:
		_scatter(s)
		await progress.call(0.78)
	_grass(t.grass)
	await progress.call(0.94)
	_extras()
	_paint()
	_ruin()
	_pad()
	_neighbours()
	start.origin = on_ground(Vector3(0, 0, 5.0)) + Vector3.UP * 0.1
	await progress.call(1.0)

## where you land, and which way you look
var start := Transform3D()

func words() -> String:
	if theme.has("place"):
		var d: Dictionary = Lib.models[theme.place]
		return "%s، فيه %d ديال القطع" % [theme.about, int(d.things)]
	if phone:
		return "%s، %d موديل، كيبانو ملي كتقرب" % [theme.about, homes.size()]
	if waiting() > 0:
		return "%s، وصلو %d من %d موديل" % [theme.about, roamers.size(), homes.size()]
	return "%s، %d موديل" % [theme.about, homes.size()]

func _only_place(progress: Callable) -> void:
	heights.resize(N * N)
	heights.fill(-14.0)
	await _sky()
	await progress.call(0.3)
	var p := Lib.spawn(theme.place)
	place_node = p
	add_child(p)
	await progress.call(0.8)
	# far ground so that the place does not hang in the air
	var g := MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = Vector2.ONE * 900.0
	g.mesh = q
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(String(Lib.models[theme.place].get("around", "#6f6a5c")))
	m.roughness = 1.0
	g.material_override = m
	g.position.y = float(Lib.models[theme.place].get("low", 0.0)) - 0.25
	add_child(g)
	heights.fill(g.position.y - 1.0)
	var floor_ := StaticBody3D.new()
	var fs := CollisionShape3D.new()
	fs.shape = WorldBoundaryShape3D.new()
	floor_.add_child(fs)
	floor_.position.y = g.position.y
	add_child(floor_)
	var s: Array = p.spots("start") if p.has_method("spots") else []
	if s.size() > 0:
		start = Transform3D(Basis(Vector3.UP, s[0].rotation.y + PI), s[0].position + Vector3.UP * 0.12)
	await progress.call(1.0)

func toggle_roof() -> bool:
	if place_node and place_node.has_method("show_roof"):
		roof_shown = not roof_shown
		place_node.show_roof(roof_shown)
	return roof_shown

func toggle_spots() -> bool:
	spots_shown = not spots_shown
	if _spot_markers:
		_spot_markers.queue_free()
		_spot_markers = null
	if not spots_shown or place_node == null or not place_node.has_method("spots"):
		return false
	_spot_markers = Node3D.new()
	var colors := {"start": Color("#5fd38a"), "enemy": Color("#ff6454"), "item": Color("#ffd15c")}
	for kind: String in colors:
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color = colors[kind]
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.albedo_color.a = 0.85
		for m: Marker3D in place_node.spots(kind):
			var mi := MeshInstance3D.new()
			var cy := CylinderMesh.new()
			cy.top_radius = 0.18
			cy.bottom_radius = 0.35
			cy.height = 1.9
			mi.mesh = cy
			mi.material_override = mat
			mi.position = m.position + Vector3.UP * 0.95
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_spot_markers.add_child(mi)
	add_child(_spot_markers)
	return true

func toggle_test_foes() -> int:
	test_foes_on = not test_foes_on
	for r in _test_foes:
		if is_instance_valid(r):
			roamers.erase(r)
			r.queue_free()
	_test_foes.clear()
	if not test_foes_on or place_node == null or not place_node.has_method("spots"):
		return 0
	var spots: Array = place_node.spots("enemy")
	if spots.is_empty():
		test_foes_on = false
		return 0
	var style: String = Lib.models[theme.place].style
	var era: String = Lib.models[theme.place].era
	var foe_id := "zombie_man" if style == "realistic" else ("anime_cyber" if style == "anime" else ("alien_cyclops" if era == "future" else ("skeleton_warrior" if era == "past" else "slime")))
	if not Lib.models.has(foe_id):
		foe_id = "zombie_man"
	for i in mini(spots.size(), 6):
		var r := Roamer.new()
		r.name = "test_foe_%d" % i
		add_child(r)
		r.setup(foe_id, spots[i].position + Vector3.UP * 0.05, 3.2, self)
		roamers.append(r)
		_test_foes.append(r)
	return _test_foes.size()

# ---- where things go

func _dir(deg: float) -> Vector3:
	return Vector3(sin(deg_to_rad(deg)), 0, cos(deg_to_rad(deg)))

func _plan() -> void:
	for z: Dictionary in theme.zones:
		var ids: Array = Lib.find({"kind": z.kind}).filter(func(x: String) -> bool: return Lib.lives_on(x, theme))
		if ids.is_empty():
			continue
		if z.has("by"):
			_line_up(z, ids)
			continue
		# as many rows as it takes to keep the gap
		var rows: int = mini(int(z.rows), int(ceil(ids.size() / 3.0)))
		while rows < 9:
			var fit := 0
			for k in rows:
				fit += int(deg_to_rad(z.spread) * (z.from + k * maxf(6.5, z.gap)) / z.gap) + 1
			if fit >= ids.size():
				break
			rows += 1
		var per := int(ceil(ids.size() / float(rows)))
		for i in ids.size():
			var row := i / per
			var count := mini(per, ids.size() - row * per)
			var r: float = z.from + row * maxf(6.5, z.gap)
			var step := rad_to_deg(float(z.gap) / r)
			step = minf(step, float(z.spread) / maxf(1.0, count - 1))
			var a: float = z.angle + (i % per - (count - 1) * 0.5) * step
			homes[ids[i]] = {"at": _dir(a) * r, "wander": z.wander, "face": a + 180.0}
		_roads.append([Vector2.ZERO, _v2(_dir(z.angle) * (float(z.from) + 2.0)), 1.5])
	_roads.append([_v2(_dir(38) * 6.0), _v2(_dir(38) * 30.0), 1.3])
	for i in 24:
		var a := i * 15.0
		_roads.append([_v2(_dir(a) * 38.0), _v2(_dir(a + 15.0) * 38.0), 1.4])

## Pieces and buildings stand in straight rows, kind after kind, with a way down the middle.
func _line_up(z: Dictionary, ids: Array) -> void:
	if not z.get("small_first"):
		ids.sort_custom(func(a: String, b: String) -> bool: return str(Lib.models[a].get(z.by, "")) + a < str(Lib.models[b].get(z.by, "")) + b)
	var x := -float(z.wide)
	var at := float(z.from)
	var deep := 0.0
	for id: String in ids:
		var s: Array = Lib.models[id].get("size", [1.0, 1.0, 1.0])
		var w := maxf(float(s[0]), 0.6) + float(z.gap)
		if x < 0.0 and x + w > -1.6:
			x = 1.6
		if x > 0.0 and x + w > float(z.wide):
			x = -float(z.wide)
			at -= deep + float(z.lane)
			deep = 0.0
		homes[id] = {"at": Vector3(x + w * 0.5, 0, at - float(s[2]) * 0.5), "wander": 0.0, "face": 0.0}
		x += w
		deep = maxf(deep, float(s[2]))
	_roads.append([Vector2(0, 5), Vector2(0, minf(at, -20.0)), 1.6])

func _v2(v: Vector3) -> Vector2:
	return Vector2(v.x, v.z)

func _road(p: Vector2) -> float:
	var d := p.length() - 7.0
	for r: Array in _roads:
		var q := Geometry2D.get_closest_point_to_segment(p, r[0], r[1])
		d = minf(d, p.distance_to(q) - r[2])
	return d

func _raw(x: float, z: float) -> float:
	var r := Vector2(x, z).length()
	var hills: float = theme.ground.hills
	var h := _noise.get_noise_2d(x, z)
	if theme.ground.get("flat"):
		return smoothstep(118.0, 150.0, r) * (9.0 + hills)
	var near := h * 0.5 * smoothstep(10.0, 30.0, r)
	var far := (h + 0.25) * hills * smoothstep(42.0, 96.0, r)
	var rim := smoothstep(98.0, 150.0, r) * (9.0 + hills)
	return near + far + rim

func _heights() -> void:
	heights.resize(N * N)
	for j in N:
		for i in N:
			heights[j * N + i] = _raw((i - (N - 1) * 0.5) * CELL, (j - (N - 1) * 0.5) * CELL)

func height_at(x: float, z: float) -> float:
	var fx := clampf(x / CELL + (N - 1) * 0.5, 0.0, N - 1.001)
	var fz := clampf(z / CELL + (N - 1) * 0.5, 0.0, N - 1.001)
	var i := int(fx)
	var j := int(fz)
	var u := fx - i
	var v := fz - j
	var a := heights[j * N + i]
	var b := heights[j * N + i + 1]
	var c := heights[(j + 1) * N + i]
	var d := heights[(j + 1) * N + i + 1]
	if u + v <= 1.0:
		return a + (b - a) * u + (c - a) * v
	return d + (c - d) * (1.0 - u) + (b - d) * (1.0 - v)

func on_ground(p: Vector3) -> Vector3:
	return Vector3(p.x, height_at(p.x, p.z), p.z)

## Stone or a path under the feet, for the sound of steps.
func is_hard(p: Vector3) -> bool:
	return p.y > height_at(p.x, p.z) + 0.12 or _road(_v2(p)) < -0.1

func _slope(x: float, z: float) -> float:
	var dx := height_at(x + 1.0, z) - height_at(x - 1.0, z)
	var dz := height_at(x, z + 1.0) - height_at(x, z - 1.0)
	return Vector2(dx, dz).length() * 0.5

# ---- ground

func _ground() -> void:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var ix := PackedInt32Array()
	v.resize(N * N)
	n.resize(N * N)
	var o := (N - 1) * 0.5
	for j in N:
		for i in N:
			var k := j * N + i
			v[k] = Vector3((i - o) * CELL, heights[k], (j - o) * CELL)
			var l := heights[j * N + maxi(i - 1, 0)]
			var r := heights[j * N + mini(i + 1, N - 1)]
			var u := heights[maxi(j - 1, 0) * N + i]
			var d := heights[mini(j + 1, N - 1) * N + i]
			n[k] = Vector3(l - r, CELL * 2.0, u - d).normalized()
	ix.resize((N - 1) * (N - 1) * 6)
	var w := 0
	for j in N - 1:
		for i in N - 1:
			var k := j * N + i
			ix[w] = k; ix[w + 1] = k + 1; ix[w + 2] = k + N
			ix[w + 3] = k + 1; ix[w + 4] = k + N + 1; ix[w + 5] = k + N
			w += 6
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = n
	arr[Mesh.ARRAY_INDEX] = ix
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var g: Dictionary = theme.ground
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/ground_phone.gdshader") if phone else preload("res://shaders/ground.gdshader")
	if phone:
		m.set_shader_parameter("noise_tex", _noise_card())
	m.set_shader_parameter("world_size", SIZE)
	m.set_shader_parameter("painted", g.painted)
	for k: String in ["grass_a", "grass_b", "path_a", "path_b", "rock_a", "grass_tint", "dry_tint", "path_tint"]:
		if g.has(k):
			m.set_shader_parameter(k, Color(String(g[k])))
	if g.has("folder"):
		for k: String in (["grass_c", "path_c", "rock_c"] if phone else ["grass_c", "grass_n", "path_c", "path_n", "rock_c"]):
			m.set_shader_parameter(k, load(g.folder + k + ".jpg"))
	var mi := MeshInstance3D.new()
	mi.name = "Ground"
	mi.mesh = mesh
	mi.material_override = m
	add_child(mi)
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var hs := HeightMapShape3D.new()
	hs.map_width = N
	hs.map_depth = N
	var hd := PackedFloat32Array()
	hd.resize(N * N)
	for k in N * N:
		hd[k] = heights[k] / CELL
	hs.map_data = hd
	cs.shape = hs
	cs.scale = Vector3.ONE * CELL
	body.add_child(cs)
	add_child(body)

## Roads and the shade under trees, kept in one small picture that the ground reads.
func _paint() -> void:
	var img := Image.create_empty(MASK, MASK, false, Image.FORMAT_RGB8)
	var px := SIZE / MASK
	for j in MASK:
		for i in MASK:
			var p := Vector2((i + 0.5) * px - SIZE * 0.5, (j + 0.5) * px - SIZE * 0.5)
			if p.length() < 48.0:
				img.set_pixel(i, j, Color(clampf(0.5 - _road(p) / 2.6, 0.0, 1.0), 0, 0))
	for s: Array in _shades:
		var c := Vector2(s[0].x, s[0].z)
		var r: float = s[1]
		var lo := ((c - Vector2.ONE * r) / px + Vector2.ONE * MASK * 0.5).floor()
		var hi := ((c + Vector2.ONE * r) / px + Vector2.ONE * MASK * 0.5).ceil()
		for j in range(maxi(0, int(lo.y)), mini(MASK, int(hi.y) + 1)):
			for i in range(maxi(0, int(lo.x)), mini(MASK, int(hi.x) + 1)):
				var p := Vector2((i + 0.5) * px - SIZE * 0.5, (j + 0.5) * px - SIZE * 0.5)
				var a := 1.0 - smoothstep(0.2, 1.0, p.distance_to(c) / r)
				var was := img.get_pixel(i, j)
				was.b = minf(1.0, was.b + a * 0.7)
				img.set_pixel(i, j, was)
	((get_node("Ground") as MeshInstance3D).material_override as ShaderMaterial).set_shader_parameter("mask", ImageTexture.create_from_image(img))

# ---- sky and light

func _sky() -> void:
	var s: Dictionary = theme.sky
	var e := Environment.new()
	var sky := Sky.new()
	if s.type == "hdri":
		var pm := PanoramaSkyMaterial.new()
		pm.panorama = load(s.file)
		pm.energy_multiplier = s.energy
		sky.sky_material = pm
		e.sky_rotation = Vector3(0, deg_to_rad(s.turn), 0)
		sky.radiance_size = Sky.RADIANCE_SIZE_256
	else:
		var sm := ShaderMaterial.new()
		sm.shader = preload("res://shaders/toon_sky.gdshader")
		for k: String in ["top", "middle", "low", "cloud", "cloud_shade"]:
			if s.has(k):
				sm.set_shader_parameter(k, Color(String(s[k])))
		sm.set_shader_parameter("cloudiness", s.cloudiness)
		sm.set_shader_parameter("stars", s.get("stars", 0.0))
		sky.sky_material = await _paint_sky(sm) if phone else sm
		sky.radiance_size = Sky.RADIANCE_SIZE_64
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	var a: Dictionary = theme.ambient
	if a.has("color"):
		e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		e.ambient_light_color = Color(String(a.color))
	else:
		e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = a.energy
	var t: Dictionary = theme.tonemap
	e.tonemap_mode = {"agx": Environment.TONE_MAPPER_AGX, "filmic": Environment.TONE_MAPPER_FILMIC, "aces": Environment.TONE_MAPPER_ACES}[t.mode]
	e.tonemap_exposure = t.exposure
	e.tonemap_white = t.white
	e.adjustment_enabled = true
	e.adjustment_saturation = t.saturation
	e.adjustment_contrast = t.contrast
	var f: Dictionary = theme.fog
	e.fog_enabled = true
	e.fog_light_color = Color(String(f.color))
	e.fog_density = f.density
	e.fog_aerial_perspective = f.aerial
	e.fog_sky_affect = 0.0
	e.ssao_enabled = not lite
	e.ssao_radius = 0.7
	e.ssao_intensity = 1.6
	e.glow_enabled = not lite
	e.glow_intensity = 0.35
	e.glow_bloom = 0.03
	env = WorldEnvironment.new()
	env.environment = e
	add_child(env)
	var l: Dictionary = theme.sun
	sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(l.pitch, l.yaw, 0)
	sun.light_color = Color(String(l.color))
	sun.light_energy = l.energy
	sun.light_angular_distance = 0.5
	# the simple renderer of browsers reads the sky darker and the sun stronger, so both are set again here
	if RenderingServer.get_current_rendering_method() == "gl_compatibility":
		var w: Dictionary = theme.get("simple", {})
		sun.light_energy *= w.get("sun", 1.0)
		if w.has("ambient"):
			e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
			e.ambient_light_color = Color(String(w.ambient))
		e.ambient_light_energy *= w.get("ambient_energy", 1.0)
		# a browser keeps no light above full white, so nothing may be brighter than that before the last step
		if OS.has_feature("web"):
			e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
			e.tonemap_exposure = 1.0
			sun.light_energy *= w.get("web", 0.8)
			e.ambient_light_energy *= w.get("web", 0.8)
		if sky.sky_material is PanoramaSkyMaterial:
			sky.sky_material.energy_multiplier *= w.get("sky", 1.0) * (w.get("web_sky", 1.0) if OS.has_feature("web") else 1.0)
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if lite else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 60.0 if lite else 85.0
	sun.directional_shadow_split_1 = 0.12
	sun.directional_shadow_split_2 = 0.28
	sun.directional_shadow_split_3 = 0.55
	sun.shadow_blur = 1.2
	if RenderingServer.get_current_rendering_method() == "gl_compatibility":
		# wider shadow dots here, so they need more room or the ground shows fine waves
		sun.shadow_bias = 0.16
		sun.shadow_normal_bias = 3.0
	if lite:
		RenderingServer.directional_shadow_atlas_set_size(2048, true)
	add_child(sun)

# ---- models that live here

func _models(progress: Callable) -> void:
	for id: String in homes:
		_spots.append([_v2(homes[id].at), 2.6])
	_later = Lib.groups(theme.id).duplicate()
	if not _later.is_empty(): # in a browser the rest arrives while you walk
		return
	var i := 0
	for id: String in homes:
		_settle(id)
		i += 1
		await progress.call(0.2 + 0.4 * i / homes.size())

func _settle(id: String) -> void:
	var h: Dictionary = homes[id]
	var r := Roamer.new()
	r.name = id
	add_child(r)
	r.setup(id, on_ground(h.at), h.wander, self)
	if h.wander <= 0.0:
		r.rotation.y = deg_to_rad(h.face)
	roamers.append(r)

var _later: Array = []

func waiting() -> int:
	return _later.reduce(func(n: int, g: Array) -> int: return n + g.size(), 0)

## Fetches the group nearest to where you stand (or the one with this model) and puts its models in their places.
func fetch_more(from: Vector3, id: String, tell: Callable) -> bool:
	if _later.is_empty():
		return false
	var best := -1
	var far := INF
	for i in _later.size():
		var d := INF
		for m: String in _later[i]:
			if homes.has(m):
				d = minf(d, 0.0 if m == id else (homes[m].at as Vector3).distance_to(Vector3(from.x, 0, from.z)) + 0.01)
		if d < far or best < 0:
			far = d
			best = i
	var g: Array = _later[best]
	var n: int = Lib.groups(theme.id).find(g)
	if phone and far > see + 12.0:
		return true # nobody near needs them yet
	if not await Lib.bring("%s:%d" % [theme.id, n], tell):
		return false
	if phone:
		await Lib.warm(g)
	_later.erase(g)
	for m: String in g:
		if not is_inside_tree():
			return false
		if homes.has(m):
			_settle(m)
			await get_tree().process_frame
			if phone:
				_sleep_far()
				await get_tree().process_frame
	return true

# ---- plants

func _parts(id: String, fade: Array, snow: float = 0.0) -> Array:
	var n: Node3D = null
	if "/" in id:
		var kp := Lib.ROOT + "kits/%s/pieces/%s.scn" % [id.get_slice("/", 0), id.get_slice("/", 1)]
		if ResourceLoader.exists(kp):
			n = (load(kp) as PackedScene).instantiate()
	else:
		n = Lib.spawn(id)
	if n == null:
		return []
	var out := []
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		var mesh: ArrayMesh = mi.mesh.duplicate()
		for s in mesh.get_surface_count():
			var m := mi.get_surface_override_material(s)
			if m == null:
				m = mi.mesh.surface_get_material(s)
			if m is ShaderMaterial and fade.size() == 2:
				m = m.duplicate()
				m.set_shader_parameter("fade_from", fade[0])
				m.set_shader_parameter("fade_to", fade[1])
			if m is ShaderMaterial and snow > 0.0:
				m = m.duplicate()
				m.set_shader_parameter("snow", snow)
			elif m is StandardMaterial3D and snow > 0.0:
				m = m.duplicate()
				m.albedo_color = Color(1.25, 1.32, 1.45)
			mesh.surface_set_material(s, m)
		var t := mi.transform
		var p := mi.get_parent()
		while p != n and p is Node3D:
			t = (p as Node3D).transform * t
			p = p.get_parent()
		out.append([mesh, t])
	n.free()
	return out

func _free(p: Vector2, r: float) -> bool:
	if _road(p) < 0.6 + r * 0.4:
		return false
	for s: Array in _spots:
		if p.distance_to(s[0]) < s[1] + r:
			return false
	return p.distance_to(_v2(_dir(38) * 33.0)) > 9.5 + r

func _scatter(s: Dictionary) -> void:
	if "/" in s.id:
		var kp := Lib.ROOT + "kits/%s/pieces/%s.scn" % [s.id.get_slice("/", 0), s.id.get_slice("/", 1)]
		if not ResourceLoader.exists(kp):
			return
	elif not Lib.models.has(s.id):
		return
	var count: int = int(s.count * (0.45 if phone else 0.6 if lite else 1.0))
	var solid: float = s.get("solid", 0.0)
	var room := maxf(solid * 2.0, 0.3)
	var at: Array[Transform3D] = []
	var tries := 0
	while at.size() < count and tries < count * 8:
		tries += 1
		var a := _rng.randf() * TAU
		var r := sqrt(lerpf(pow(s.from, 2), pow(s.to, 2), _rng.randf()))
		var p := Vector2(sin(a), cos(a)) * r
		# clumps: more where the noise is high, clearings where it is low
		if _noise.get_noise_2d(p.x * 2.2 + 400.0, p.y * 2.2) < _rng.randf_range(-0.35, 0.12):
			continue
		if not _free(p, room) or _slope(p.x, p.y) > 0.75:
			continue
		var k := _rng.randf_range(s.scale[0], s.scale[1])
		var b := Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3.ONE * k)
		var o := Vector3(p.x, height_at(p.x, p.y) - 0.04 * k, p.y)
		at.append(Transform3D(b, o))
		if solid > 0.0:
			_spots.append([p, solid * k * 1.6])
			if r < EDGE + 4.0:
				_solid(o, solid * k)
		if s.has("shade"):
			_shades.append([o, s.shade * k])
	_batch(s.id, at, 48.0, [], Callable(), (solid > 0.3 or s.get("shade", 0.0) > 0.0) and not phone, s.get("snow", 0.0), phone and solid < 0.3)

func _solid(o: Vector3, r: float) -> void:
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	var y := CylinderShape3D.new()
	y.radius = r
	y.height = 3.0
	c.shape = y
	c.position.y = 1.2
	b.add_child(c)
	b.position = o
	add_child(b)

func _grass(g: Dictionary) -> void:
	if not Lib.models.has(g.id):
		return
	var at: Array[Transform3D] = []
	var tint: Array[Color] = []
	var count: int = int(g.count * (0.35 if lite else 1.0))
	var ca := Color(String(g.tint_a))
	var cb := Color(String(g.tint_b))
	for i in count:
		var a := _rng.randf() * TAU
		var r: float = sqrt(_rng.randf()) * g.radius
		var p := Vector2(sin(a), cos(a)) * r
		var road := _road(p)
		if road < 0.35 + _rng.randf() * 0.7 or _slope(p.x, p.y) > 0.8:
			continue
		if p.distance_to(_v2(_dir(38) * 33.0)) < 7.5:
			continue
		var d := _noise.get_noise_2d(p.x * 3.0, p.y * 3.0 + 90.0)
		var k := _rng.randf_range(g.scale[0], g.scale[1]) * clampf(0.85 + d * 0.7, 0.45, 1.3) * clampf(0.55 + road * 0.25, 0.5, 1.0)
		at.append(Transform3D(Basis(Vector3.UP, _rng.randf() * TAU).scaled(Vector3(k, k * _rng.randf_range(0.8, 1.2), k)), Vector3(p.x, height_at(p.x, p.y) - 0.02, p.y)))
		tint.append(ca.lerp(cb, clampf(0.5 + _noise.get_noise_2d(p.x, p.y) * 1.2 + _rng.randf_range(-0.2, 0.2), 0.0, 1.0)))
	_batch(g.id, at, 16.0, g.fade, func(i: int) -> Color: return tint[i], false)

## Copies are drawn in square blocks, so blocks behind the camera cost nothing.
func _batch(id: String, at: Array[Transform3D], block: float, fade: Array, color: Callable, shadow: bool, snow: float = 0.0, small := false) -> void:
	var blocks := {}
	for i in at.size():
		var k := Vector2i(floori(at[i].origin.x / block), floori(at[i].origin.z / block))
		if not blocks.has(k):
			blocks[k] = []
		blocks[k].append(i)
	for part: Array in _parts(id, fade, snow):
		for k: Vector2i in blocks:
			var list: Array = blocks[k]
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = color.is_valid()
			mm.mesh = part[0]
			mm.instance_count = list.size()
			var mid := Vector3((k.x + 0.5) * block, 0, (k.y + 0.5) * block)
			mid.y = height_at(mid.x, mid.z)
			for j in list.size():
				var t: Transform3D = at[list[j]]
				t.origin -= mid
				mm.set_instance_transform(j, t * (part[1] as Transform3D))
				if color.is_valid():
					mm.set_instance_color(j, color.call(list[j]))
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.position = mid
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if fade.size() == 2:
				_thin.append(mm)
				mi.visibility_range_end = fade[1] + block * 0.75
			elif small:
				mi.visibility_range_end = 58.0
			add_child(mi)

# ---- how much the machine is asked to do

var _thin: Array = []
const QUALITY := ["خفيفة", "متوسطة", "عالية"]

func quality(q: int) -> void:
	var v := get_viewport()
	var e := env.environment
	if phone:
		# drawn at the size of the screen, and a little smaller only on a phone that turns out slow (see _keep_up)
		_lines = [720.0, 1080.0, 1440.0][q]
		_ease = 1.0
		_fit_screen()
		if not get_window().size_changed.is_connected(_fit_screen):
			get_window().size_changed.connect(_fit_screen)
		v.msaa_3d = Viewport.MSAA_4X if q == 2 else Viewport.MSAA_2X
		v.mesh_lod_threshold = [3.0, 1.5, 1.0][q]
		see = [30.0, 46.0, 70.0][q]
		sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if q == 2 else DirectionalLight3D.SHADOW_ORTHOGONAL
		sun.directional_shadow_max_distance = [16.0, 28.0, 50.0][q]
		RenderingServer.directional_shadow_atlas_set_size([2048, 2048, 4096][q], true)
		for m: MultiMesh in _thin:
			m.visible_instance_count = int(m.instance_count * [0.3, 0.6, 1.0][q])
		_sleep_far()
		return
	v.scaling_3d_scale = [0.72, SMOOTH, SMOOTH][q] if lite else [0.72, 1.0, 1.0][q]
	v.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][q] if not lite else Viewport.MSAA_2X
	e.ssao_enabled = q == 2 and not lite
	e.glow_enabled = q > 0 and not lite
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if q == 2 and not lite else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = [38.0, 60.0, 85.0][q]
	for m: MultiMesh in _thin:
		m.visible_instance_count = int(m.instance_count * [0.4, 0.7, 1.0][q])

# ---- for phones

var _look := 0.0
var _lines := 1080.0
var _ease := 1.0
var _times := PackedFloat32Array()
var _calm := INF # nothing is judged before the landing is over, main sets this
var _first := 0.0
var _steps := 0
signal too_slow
## In the simple renderer the edges are only smoothed when the world is drawn on a picture of its own, and at exactly 1.0 it is not.
const SMOOTH := 0.99

## How many lines the world is drawn with, counted on the short side: a phone may still say it stands upright when it starts.
func _fit_screen() -> void:
	if is_inside_tree():
		var w := DisplayServer.window_get_size()
		get_viewport().scaling_3d_scale = clampf(_lines * _ease / maxf(1.0, minf(w.x, w.y)), 0.25, SMOOTH)

## Looks at the middle one of the last frames. When it is slow the picture gets a little smaller, step by step, never under 660 lines.
func _keep_up(delta: float) -> void:
	_calm -= delta
	if _calm > 0.0:
		return
	_times.append(delta)
	if _times.size() < 75:
		return
	var l := _times.duplicate()
	l.sort()
	_times.clear()
	var mid := l[l.size() / 2]
	if mid < 1.0 / 42.0:
		return
	if _steps == 0:
		_first = mid
	elif _steps == 2 and mid > _first * 0.92: # a smaller picture does not help, so something else sets the pace: keep it sharp
		_ease = 1.0
		_fit_screen()
		_calm = INF
		return
	_steps += 1
	var w := DisplayServer.window_get_size()
	if minf(_lines * _ease, minf(w.x, w.y)) > 760.0:
		_ease = maxf(660.0, minf(_lines * _ease, minf(w.x, w.y)) * 0.87) / _lines
		_fit_screen()
		_calm = 1.0
	elif mid > 1.0 / 30.0:
		_calm = 4.0
		too_slow.emit()

func _process(delta: float) -> void:
	_look += delta
	if phone:
		_keep_up(delta)
	if phone and _look > 0.35:
		_look = 0.0
		_sleep_far()

## Models far from you are neither drawn nor moved.
func _sleep_far() -> void:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	if cam == null:
		return
	for r in roamers:
		var big: float = clampf(float(r.actor.data.height), 1.0, 4.0)
		var on := cam.global_position.distance_to(r.global_position) < see * (0.75 + 0.25 * big) + (0.0 if r.visible else -2.0)
		if r.visible != on:
			r.visible = on
			r.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED

static var _card: ImageTexture
## Soft random spots in a small picture that repeats: 64 by 64 spots, four dots each.
static func _noise_card() -> ImageTexture:
	if _card:
		return _card
	var r := RandomNumberGenerator.new()
	r.seed = 7
	var b := PackedByteArray()
	for i in 64 * 64:
		b.append(r.randi() % 256)
	var big := Image.create_empty(256, 256, false, Image.FORMAT_L8)
	# its own first rows again at the end, so that the edges meet when it repeats
	var im := Image.create_empty(66, 66, false, Image.FORMAT_L8)
	for y in 66:
		for x in 66:
			var v := b[(y + 63) % 64 * 64 + (x + 63) % 64] / 255.0
			im.set_pixel(x, y, Color(v, v, v))
	im.resize(264, 264, Image.INTERPOLATE_BILINEAR)
	big.blit_rect(im, Rect2i(4, 4, 256, 256), Vector2i.ZERO)
	big.generate_mipmaps()
	_card = ImageTexture.create_from_image(big)
	return _card

## The drawn sky is full of sums, so a phone paints it once on a picture and shows that.
func _paint_sky(sm: ShaderMaterial) -> Material:
	var v := SubViewport.new()
	v.size = Vector2i(2048, 1024)
	v.disable_3d = true
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var c := ColorRect.new()
	c.size = v.size
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/toon_sky_card.gdshader")
	for k: String in ["top", "middle", "low", "cloud", "cloud_shade", "cloudiness", "stars"]:
		if sm.get_shader_parameter(k) != null:
			m.set_shader_parameter(k, sm.get_shader_parameter(k))
	var l: Dictionary = theme.sun
	m.set_shader_parameter("sun_dir", Basis.from_euler(Vector3(deg_to_rad(l.pitch), deg_to_rad(l.yaw), 0)).z)
	c.material = m
	v.add_child(c)
	add_child(v)
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var im := v.get_texture().get_image()
	v.queue_free()
	im.convert(Image.FORMAT_RGB8)
	var pm := PanoramaSkyMaterial.new()
	pm.panorama = ImageTexture.create_from_image(im)
	return pm

# ---- what only some planets have: falling petals, old pillars, lamps

func _extras() -> void:
	if theme.has("petals"):
		var p := CPUParticles3D.new()
		p.amount = int(theme.petals.count * (0.5 if lite else 1.0))
		p.lifetime = 9.0
		p.preprocess = 9.0
		p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		p.emission_box_extents = Vector3(26, 1, 26)
		p.direction = Vector3(1, -0.4, 0.3)
		p.spread = 25.0
		p.gravity = Vector3(0.05, -0.28, 0.0)
		p.initial_velocity_min = 0.4
		p.initial_velocity_max = 1.0
		p.angular_velocity_min = -160.0
		p.angular_velocity_max = 160.0
		p.angle_max = 360.0
		p.scale_amount_min = 0.6
		p.scale_amount_max = 1.2
		var q := QuadMesh.new()
		q.size = Vector2(0.07, 0.045) if theme.id != "winter" else Vector2(0.045, 0.045)
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(String(theme.petals.color))
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		# one that drifts right past the camera would cover the view
		m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER
		m.distance_fade_min_distance = 1.2
		m.distance_fade_max_distance = 2.4
		if theme.petals.get("up"): # bubbles
			p.gravity = Vector3(0, 0.25, 0)
			p.direction = Vector3.UP
			q.size = Vector2(0.05, 0.05)
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.albedo_color.a = 0.55
			p.emission_box_extents.y = 6.0
		q.material = m
		p.mesh = q
		p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		p.name = "Petals"
		p.position.y = 8.0
		add_child(p)
	for i in int(theme.get("pillars", 0)):
		var a := _rng.randf() * TAU
		var r := _rng.randf_range(27.0, 62.0)
		var p := Vector2(sin(a), cos(a)) * r
		if not _free(p, 1.0):
			continue
		var h := _rng.randf_range(0.7, 4.2)
		var o := Vector3(p.x, height_at(p.x, p.y), p.y)
		var n := Node3D.new()
		n.position = o
		n.rotation_degrees = Vector3(_rng.randf_range(-5, 5), _rng.randf() * 90.0, _rng.randf_range(-5, 5))
		add_child(n)
		var m := _stone()
		_block(Vector3(1.05, 0.5, 1.05), Vector3(0, 0.1, 0), Vector3.ZERO, m, n)
		_block(Vector3(0.7, h, 0.7), Vector3(0, 0.3 + h * 0.5, 0), Vector3.ZERO, m, n)
		if h > 2.6:
			_block(Vector3(1.0, 0.3, 1.0), Vector3(0, 0.4 + h, 0), Vector3.ZERO, m, n)
		_spots.append([p, 1.2])
	var lamp := StandardMaterial3D.new()
	lamp.albedo_color = Color(String(theme.accent))
	lamp.emission_enabled = true
	lamp.emission = Color(String(theme.accent))
	lamp.emission_energy_multiplier = 2.2
	for i in int(theme.get("lamps", 0)):
		var d := _dir(i * 360.0 / float(theme.lamps) + 13.0)
		var at := on_ground(d * (8.6 if i % 2 == 0 else 35.6))
		var n := Node3D.new()
		n.position = at
		add_child(n)
		var post := _stone()
		_block(Vector3(0.14, 2.2, 0.14), Vector3(0, 1.1, 0), Vector3.ZERO, post, n)
		_block(Vector3(0.26, 0.5, 0.26), Vector3(0, 2.4, 0), Vector3.ZERO, lamp, n, false)
		if i % 2 == 0 or not lite:
			var l := OmniLight3D.new()
			l.position.y = 2.4
			l.light_color = lamp.albedo_color
			l.light_energy = 1.6
			l.omni_range = 8.5
			l.distance_fade_enabled = true
			l.distance_fade_begin = 38.0
			l.distance_fade_length = 10.0
			n.add_child(l)

# ---- things to climb, and the pad that takes you to the other planets

func _block(size: Vector3, at: Vector3, rot: Vector3, mat: Material, parent: Node3D, solid := true) -> void:
	var b := StaticBody3D.new()
	b.position = at
	b.rotation_degrees = rot
	var mi := MeshInstance3D.new()
	var m := BoxMesh.new()
	m.size = size
	mi.mesh = m
	mi.material_override = mat
	b.add_child(mi)
	if solid:
		var c := CollisionShape3D.new()
		var s := BoxShape3D.new()
		s.size = size
		c.shape = s
		b.add_child(c)
	parent.add_child(b)

func _stone() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	if theme.ground.painted:
		m.albedo_color = Color(String(theme.ground.rock_a)).lerp(Color("#cdbfae"), 0.65)
		m.roughness = 0.9
	else:
		m.albedo_texture = load(theme.ground.folder + "rock_c.jpg")
		m.normal_enabled = true
		m.normal_texture = load(theme.ground.folder + "rock_n.jpg")
		m.uv1_triplanar = true
		m.uv1_scale = Vector3.ONE * 0.45
		m.albedo_color = Color(1.0, 0.95, 0.86)
		m.roughness = 0.9
	return m

func _ruin() -> void:
	var o := Node3D.new()
	var c := _dir(38) * 33.0
	o.position = on_ground(c) + Vector3(0, 0.02, 0)
	o.rotation_degrees.y = 38
	add_child(o)
	var m := _stone()
	var top := 1.62
	_block(Vector3(6.4, top + 1.0, 4.2), Vector3(0, (top - 1.0) * 0.5, 0), Vector3.ZERO, m, o)
	for i in 12:
		var h := top - 0.18 * (i + 1)
		_block(Vector3(3.1, h + 1.0, 0.34), Vector3(-1.6, (h - 1.0) * 0.5, -2.1 - 0.34 * (i + 0.5)), Vector3.ZERO, m, o, false)
	var run := 0.34 * 9
	var ang := rad_to_deg(atan2(top, run))
	var s := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(3.1, 0.2, sqrt(run * run + top * top) * 1.5)
	cs.shape = bs
	s.add_child(cs)
	s.position = Vector3(-1.6, top * 0.25 - 0.1 / cos(deg_to_rad(ang)) + 0.04, -2.1 - run * 0.75)
	s.rotation_degrees.x = -ang
	o.add_child(s)
	var len := 6.2
	_block(Vector3(3.1, 0.3, sqrt(len * len + top * top) * 1.3), Vector3(1.6, top * 0.35 - 0.155, -2.1 - len * 0.65), Vector3(-rad_to_deg(atan2(top, len)), 0, 0), m, o)
	for p: Array in [[-2.8, 1.7, 2.6], [2.8, 1.7, 1.5], [0.0, 1.75, 0.55]]:
		_block(Vector3(0.62, p[2], 0.62), Vector3(p[0], top + p[2] * 0.5, p[1]), Vector3(0, 8 * p[0], 0), m, o)

func _pad() -> void:
	var o := Node3D.new()
	o.position = on_ground(pad)
	add_child(o)
	var m := _stone()
	var disc := MeshInstance3D.new()
	var cy := CylinderMesh.new()
	cy.top_radius = 1.7
	cy.bottom_radius = 1.95
	cy.height = 0.32
	cy.radial_segments = 48
	disc.mesh = cy
	disc.position.y = 0.05
	disc.material_override = m
	o.add_child(disc)
	var lm := StandardMaterial3D.new()
	lm.albedo_color = Color(String(theme.accent))
	lm.emission_enabled = true
	lm.emission = Color(String(theme.accent))
	lm.emission_energy_multiplier = 1.6
	for r: float in [1.45, 0.85]:
		var t := MeshInstance3D.new()
		var tm := TorusMesh.new()
		tm.inner_radius = r - 0.03
		tm.outer_radius = r + 0.03
		tm.rings = 48
		t.mesh = tm
		t.material_override = lm
		t.position.y = 0.22
		t.scale.y = 0.4
		o.add_child(t)
	var l := Label3D.new()
	l.text = "السفر للكواكب"
	l.font = UiKit.bold()
	l.font_size = 48
	l.outline_size = 10
	l.outline_modulate = Color(0.03, 0.05, 0.1, 0.75)
	l.pixel_size = 0.005
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.position.y = 2.3
	l.visibility_range_end = 26.0
	o.add_child(l)

static func ball(t: Dictionary) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 1.0
	s.height = 2.0
	s.radial_segments = 64
	s.rings = 32
	mi.mesh = s
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/planet_ball.gdshader")
	var b: Dictionary = t.ball
	for k: String in ["land_a", "land_b", "sea", "air", "cloud"]:
		m.set_shader_parameter(k, Color(String(b[k])))
	m.set_shader_parameter("hard", b.hard)
	m.set_shader_parameter("seed", b.seed)
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi

func _neighbours() -> void:
	var i := 0
	for id: String in Lib.planet_order:
		if id == theme.id:
			continue
		var b := ball(Lib.planets[id])
		b.position = _dir(150.0 + i * 40.0) * 900.0 + Vector3(0, 150.0 + sin(i * 1.4) * 110.0 + 70.0, 0)
		b.scale = Vector3.ONE * maxf(26.0, 86.0 - i * 6.5)
		add_child(b)
		i += 1

# ---- in-app Place Sandbox Mode (place picked models live & save as reusable .tscn)

var sandbox_items: Array[Dictionary] = [] # [{id, pos, yaw, node}]

func sandbox_place(model_id: String, at: Vector3, yaw: float) -> bool:
	if not Lib.models.has(model_id) or Lib.is_set(model_id):
		return false
	var a := Actor.make(model_id)
	if a == null:
		return false
	a.position = on_ground(at)
	a.rotation.y = yaw
	add_child(a)
	sandbox_items.append({"id": model_id, "pos": a.position, "yaw": yaw, "node": a})
	return true

func sandbox_undo() -> bool:
	if sandbox_items.is_empty():
		return false
	var last: Dictionary = sandbox_items.pop_back()
	if is_instance_valid(last.node):
		(last.node as Node).queue_free()
	return true

func sandbox_export_tscn() -> String:
	var dir_path := ProjectSettings.globalize_path("user://sandbox")
	DirAccess.make_dir_recursive_absolute(dir_path)
	var place_id := String(theme.get("place", theme.id))
	var out_path := dir_path.path_join("%s_custom_%d.tscn" % [place_id, int(Time.get_unix_time_from_system())])
	var ext_lines := PackedStringArray()
	var node_lines := PackedStringArray()
	var ext_map := {}
	var next_ext := 1
	var add_ext := func(res_p: String) -> String:
		if not ext_map.has(res_p):
			ext_map[res_p] = str(next_ext)
			ext_lines.append('[ext_resource type="PackedScene" path="%s" id="%d"]' % [res_p, next_ext])
			next_ext += 1
		return ext_map[res_p]
	var place_res := Lib.scene_path(place_id)
	var pid_ext: String = add_ext.call(place_res)
	node_lines.append('[node name="CustomPlace" type="Node3D"]')
	node_lines.append('[node name="BasePlace" parent="." instance=ExtResource("%s")]' % pid_ext)
	for i in sandbox_items.size():
		var it: Dictionary = sandbox_items[i]
		var eid: String = add_ext.call(Lib.scene_path(String(it.id)))
		var b := Basis(Vector3.UP, float(it.yaw))
		var p: Vector3 = it.pos
		node_lines.append('[node name="%s_%d" parent="." instance=ExtResource("%s")]' % [String(it.id), i + 1, eid])
		node_lines.append("transform = Transform3D(%.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %.4f, %.4f)" % [
			b.x.x, b.y.x, b.z.x, b.x.y, b.y.y, b.z.y, b.x.z, b.y.z, b.z.z, p.x, p.y, p.z
		])
	var txt := "[gd_scene format=3]\n\n" + "\n".join(ext_lines) + "\n\n" + "\n".join(node_lines) + "\n"
	var f := FileAccess.open(out_path, FileAccess.WRITE)
	if f == null:
		return ""
	f.store_string(txt)
	f.close()
	return out_path
