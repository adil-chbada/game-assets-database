class_name Stage
extends Node3D
## A plain place apart from the planet. Holds the camera you turn around a subject, for comparing and for the crowd test.

const LIGHTS := ["ستوديو", "نهار", "غروب", "ليل"]

var cam: Camera3D
var yaw := 0.35
var pitch := -0.18
var dist := 5.0
var focus := Vector3(0, 0.9, 0)
var meter: Meter
var light_mode := 0
var wireframe := false
var show_bounds := false
var draw_highlight := false
var uv_check := false
var show_skeleton := false
var _env: WorldEnvironment
var _sun: DirectionalLight3D
var _floor_mat: ShaderMaterial
var _bounds_node: MeshInstance3D
var _skel_node: MeshInstance3D
var _uv_mat: StandardMaterial3D
var _fy := 0.35
var _fd := 5.0
var _fp := -0.18

func _init() -> void:
	name = "Stage"

func _exit_tree() -> void:
	if is_inside_tree():
		get_viewport().debug_draw = Viewport.DEBUG_DRAW_DISABLED

func prepare(theme: Dictionary, radius: float, sun_from: Vector3 = Vector3(-46, 150, 0)) -> void:
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("#2b3342")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("#c3cfe2")
	e.ambient_light_energy = 0.75
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	e.tonemap_white = 3.0
	e.fog_enabled = true
	e.fog_mode = Environment.FOG_MODE_DEPTH
	e.fog_light_color = Color("#2b3342")
	e.fog_depth_begin = radius * 1.6 + 8.0
	e.fog_depth_end = radius * 4.5 + 26.0
	_env = WorldEnvironment.new()
	_env.environment = e
	add_child(_env)
	_sun = DirectionalLight3D.new()
	_sun.rotation_degrees = sun_from
	_sun.light_energy = 1.7
	_sun.light_color = Color("#fff4e2")
	_sun.shadow_enabled = true
	_sun.directional_shadow_max_distance = maxf(26.0, radius * 1.5)
	add_child(_sun)
	var floor_mesh := MeshInstance3D.new()
	var p := PlaneMesh.new()
	p.size = Vector2.ONE * 900.0
	floor_mesh.mesh = p
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/stage_floor.gdshader")
	_floor_mat = m
	floor_mesh.material_override = m
	add_child(floor_mesh)
	cam = Camera3D.new()
	cam.far = 900.0
	cam.fov = 42.0
	cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(cam)
	cam.make_current()
	meter = Meter.new()
	add_child(meter)

func set_light(mode: int) -> void:
	light_mode = posmod(mode, LIGHTS.size())
	if _env == null or _sun == null:
		return
	var e := _env.environment
	match light_mode:
		0: # Studio
			e.background_color = Color("#2b3342")
			e.fog_light_color = Color("#2b3342")
			e.ambient_light_color = Color("#c3cfe2")
			e.ambient_light_energy = 0.75
			_sun.rotation_degrees = Vector3(-46, 150, 0)
			_sun.light_color = Color("#fff4e2")
			_sun.light_energy = 1.7
		1: # Noon
			e.background_color = Color("#6fa6d8")
			e.fog_light_color = Color("#9bc2e6")
			e.ambient_light_color = Color("#dcebff")
			e.ambient_light_energy = 0.95
			_sun.rotation_degrees = Vector3(-72, 130, 0)
			_sun.light_color = Color("#fffdf5")
			_sun.light_energy = 2.1
		2: # Sunset
			e.background_color = Color("#3b2638")
			e.fog_light_color = Color("#5a3342")
			e.ambient_light_color = Color("#e3a38c")
			e.ambient_light_energy = 0.55
			_sun.rotation_degrees = Vector3(-14, 108, 0)
			_sun.light_color = Color("#ff9852")
			_sun.light_energy = 2.3
		3: # Night
			e.background_color = Color("#090d18")
			e.fog_light_color = Color("#0b101e")
			e.ambient_light_color = Color("#3c5580")
			e.ambient_light_energy = 0.3
			_sun.rotation_degrees = Vector3(-38, -140, 0)
			_sun.light_color = Color("#9cbcff")
			_sun.light_energy = 0.75

func set_wireframe(on: bool) -> void:
	wireframe = on
	if is_inside_tree():
		get_viewport().debug_draw = Viewport.DEBUG_DRAW_WIREFRAME if on else Viewport.DEBUG_DRAW_DISABLED

func set_floor_scroll(z: float) -> void:
	if _floor_mat:
		_floor_mat.set_shader_parameter("scroll_z", z)

## Highlights every draw-call surface with a distinct flat color to inspect batching, or restores originals.
func set_draw_highlight(on: bool, actors: Array) -> void:
	if on and uv_check:
		set_uv_check(false, actors)
	draw_highlight = on
	var palette := [Color("#ff6b6b"), Color("#4ecdc4"), Color("#ffe66d"), Color("#a29bfe"), Color("#55efc4"), Color("#fd79a8"), Color("#74b9ff"), Color("#fab1a0")]
	var ci := 0
	for a: Variant in actors:
		if a == null or not is_instance_valid(a):
			continue
		var root_n: Node = a.body if a is Actor else a
		for mi: MeshInstance3D in root_n.find_children("*", "MeshInstance3D", true, false):
			if mi.mesh == null:
				continue
			for s in mi.mesh.get_surface_count():
				var key := "_stage_orig_mat_%d" % s
				if on:
					if not mi.has_meta(key):
						mi.set_meta(key, mi.get_surface_override_material(s))
					var dm := StandardMaterial3D.new()
					dm.albedo_color = palette[ci % palette.size()]
					dm.roughness = 0.65
					mi.set_surface_override_material(s, dm)
					ci += 1
				elif mi.has_meta(key):
					mi.set_surface_override_material(s, mi.get_meta(key))
					mi.remove_meta(key)

## Returns surface summary for the Material & Draw-Call Inspector.
func inspect_surfaces(actors: Array) -> Array:
	var out := []
	for a: Variant in actors:
		if a == null or not is_instance_valid(a):
			continue
		var root_n: Node = a.body if a is Actor else a
		for mi: MeshInstance3D in root_n.find_children("*", "MeshInstance3D", true, false):
			if mi.mesh == null:
				continue
			for s in mi.mesh.get_surface_count():
				var mat := mi.get_active_material(s)
				var mtype := "Shader" if mat is ShaderMaterial else ("PBR" if mat is StandardMaterial3D else "None")
				var r := 0.0
				var met := 0.0
				if mat is StandardMaterial3D:
					r = (mat as StandardMaterial3D).roughness
					met = (mat as StandardMaterial3D).metallic
				out.append({"mesh": String(mi.name), "surface": s, "type": mtype, "roughness": r, "metallic": met})
	return out

## Applies a procedural 8x8 color-coded UV checkerboard across all surfaces to inspect UV stretching, or restores originals.
func set_uv_check(on: bool, actors: Array) -> void:
	if on and draw_highlight:
		set_draw_highlight(false, actors)
	uv_check = on
	if on and _uv_mat == null:
		var img := Image.create(256, 256, false, Image.FORMAT_RGB8)
		for y in 256:
			for x in 256:
				var gx := x / 32
				var gy := y / 32
				var alt := ((gx + gy) % 2) == 0
				var edge := (x % 32 == 0 or y % 32 == 0)
				var col := Color("#162033") if edge else (Color("#f0f4fa") if alt else Color.from_hsv(float((gx * 3 + gy) % 8) / 8.0, 0.55, 0.72))
				img.set_pixel(x, y, col)
		_uv_mat = StandardMaterial3D.new()
		_uv_mat.albedo_texture = ImageTexture.create_from_image(img)
		_uv_mat.roughness = 0.75
	for a: Variant in actors:
		if a == null or not is_instance_valid(a):
			continue
		var root_n: Node = a.body if a is Actor else a
		for mi: MeshInstance3D in root_n.find_children("*", "MeshInstance3D", true, false):
			if mi.mesh == null:
				continue
			for s in mi.mesh.get_surface_count():
				var key := "_stage_orig_mat_%d" % s
				if on:
					if not mi.has_meta(key):
						mi.set_meta(key, mi.get_surface_override_material(s))
					mi.set_surface_override_material(s, _uv_mat)
				elif mi.has_meta(key):
					mi.set_surface_override_material(s, mi.get_meta(key))
					mi.remove_meta(key)

## Live 3D Skeleton X-Ray visualizer (draws bone hierarchy & joints through mesh).
func set_skeleton_xray(on: bool, actors: Array) -> void:
	show_skeleton = on
	if not on:
		if _skel_node:
			_skel_node.queue_free()
			_skel_node = null
		return
	refresh_skeleton_xray(actors)

func refresh_skeleton_xray(actors: Array) -> void:
	if not show_skeleton:
		return
	if _skel_node == null:
		_skel_node = MeshInstance3D.new()
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.no_depth_test = true
		mat.albedo_color = Color("#48f5ff")
		_skel_node.material_override = mat
		_skel_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_skel_node)
	var im := ImmediateMesh.new()
	var segs := 0
	for a: Variant in actors:
		if a == null or not is_instance_valid(a):
			continue
		var root_n: Node = a.body if a is Actor else a
		for sk: Skeleton3D in root_n.find_children("*", "Skeleton3D", true, false):
			var xf := sk.global_transform
			for bi in sk.get_bone_count():
				var p := xf * sk.get_bone_global_pose(bi).origin
				var par := sk.get_bone_parent(bi)
				if par >= 0:
					if segs == 0:
						im.surface_begin(Mesh.PRIMITIVE_LINES)
					im.surface_add_vertex(xf * sk.get_bone_global_pose(par).origin)
					im.surface_add_vertex(p)
					segs += 1
	if segs > 0:
		im.surface_end()
	_skel_node.mesh = im

## Captures an 8-angle 360-degree horizontal PNG turntable strip into user://photos/.
func capture_turntable(tag: String, frames: int = 8) -> String:
	var dir := OS.get_user_data_dir().path_join("photos")
	DirAccess.make_dir_recursive_absolute(dir)
	var old_yaw := yaw
	var imgs: Array[Image] = []
	for i in frames:
		yaw = old_yaw + TAU * float(i) / float(frames)
		snap()
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		if im:
			im.convert(Image.FORMAT_RGBA8)
			im.resize(320, 180, Image.INTERPOLATE_BILINEAR)
			imgs.append(im)
	yaw = old_yaw
	snap()
	if imgs.is_empty():
		return ""
	var strip := Image.create(320 * imgs.size(), 180, false, Image.FORMAT_RGBA8)
	for i in imgs.size():
		strip.blit_rect(imgs[i], Rect2i(0, 0, 320, 180), Vector2i(i * 320, 0))
	var stamp := Time.get_datetime_string_from_system().replace(":", "").replace("T", "-")
	var path := dir.path_join("%s_turntable_%s.png" % [tag, stamp])
	if strip.save_png(path) == OK:
		return path
	return ""

## Captures a clean PNG photo of the current viewport into user://photos/.
func capture_photo(tag: String) -> String:
	var dir := OS.get_user_data_dir().path_join("photos")
	DirAccess.make_dir_recursive_absolute(dir)
	var stamp := Time.get_datetime_string_from_system().replace(":", "").replace("T", "-")
	var path := dir.path_join("%s_%s.png" % [tag, stamp])
	var img := get_viewport().get_texture().get_image()
	if img and img.save_png(path) == OK:
		return path
	return ""

func set_bounds(on: bool, actors: Array) -> void:
	show_bounds = on
	if _bounds_node:
		_bounds_node.queue_free()
		_bounds_node = null
	if not on:
		return
	var im := ImmediateMesh.new()
	im.surface_begin(Mesh.PRIMITIVE_LINES)
	for a: Actor in actors:
		if a == null:
			continue
		var b := a.box()
		b.position += a.position
		var p0 := b.position
		var p1 := b.end
		var c := [
			Vector3(p0.x, p0.y, p0.z), Vector3(p1.x, p0.y, p0.z), Vector3(p1.x, p0.y, p1.z), Vector3(p0.x, p0.y, p1.z),
			Vector3(p0.x, p1.y, p0.z), Vector3(p1.x, p1.y, p0.z), Vector3(p1.x, p1.y, p1.z), Vector3(p0.x, p1.y, p1.z),
		]
		for e: Array in [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7]]:
			im.surface_add_vertex(c[e[0]])
			im.surface_add_vertex(c[e[1]])
		# metre ruler beside the box (+X side)
		var rx := p1.x + 0.18
		var rz := (p0.z + p1.z) * 0.5
		var top_m := ceilf(maxf(p1.y, 1.0))
		im.surface_add_vertex(Vector3(rx, 0.0, rz))
		im.surface_add_vertex(Vector3(rx, top_m, rz))
		for m_tick in range(0, int(top_m * 2.0) + 1):
			var y := m_tick * 0.5
			var tw := 0.12 if m_tick % 2 == 0 else 0.06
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

func turn(v: Vector2) -> void:
	yaw -= v.x * 1.4
	pitch = clampf(pitch - v.y, -1.45, 0.05)

func zoom(d: float) -> void:
	dist = clampf(dist * (1.0 + d), 0.7, 260.0)

func snap() -> void:
	_fy = yaw
	_fd = dist
	_fp = pitch

func _process(delta: float) -> void:
	var k := 1.0 - exp(-10.0 * delta)
	_fy = lerpf(_fy, yaw, k)
	_fd = lerpf(_fd, dist, k)
	_fp = lerpf(_fp, pitch, k)
	if cam:
		var b := Basis(Vector3.UP, _fy) * Basis(Vector3.RIGHT, _fp)
		var o := focus + b.z * _fd
		o.y = maxf(o.y, 0.12)
		cam.global_transform = Transform3D(b, o)
		# the panel sits on the right, so the subject is centred in what is left of the picture
		cam.h_offset = _fd * tan(deg_to_rad(cam.fov * 0.5)) * (400.0 / maxf(get_window().get_visible_rect().size.y, 1.0))
