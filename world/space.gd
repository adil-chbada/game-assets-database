class_name Space
extends Node3D
## The way between planets: choose one, fly to it, land.

signal chosen(id: String)

var cam: Camera3D
var at := 0
var flying := false
var _balls: Array[MeshInstance3D] = []
var _names: Array[Label3D] = []
var _look := Vector3.ZERO

func _init() -> void:
	name = "Space"

func setup(from: String) -> void:
	var e := Environment.new()
	var s := Sky.new()
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/space_sky.gdshader")
	s.sky_material = m
	s.radiance_size = Sky.RADIANCE_SIZE_32
	s.process_mode = Sky.PROCESS_MODE_QUALITY
	e.sky = s
	e.background_mode = Environment.BG_SKY
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("#5a6a90")
	e.ambient_light_energy = 0.22
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new()
	we.environment = e
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-18, 52, 0)
	sun.light_energy = 2.1
	sun.light_color = Color("#fff1da")
	add_child(sun)
	var n := Lib.planet_order.size()
	for i in n:
		var t: Dictionary = Lib.planets[Lib.planet_order[i]]
		var b := Planet.ball(t)
		b.position = _spot(i)
		b.scale = Vector3.ONE * 2.0
		add_child(b)
		_balls.append(b)
		var l := Label3D.new()
		l.text = t.name_ar
		l.font = UiKit.bold()
		l.font_size = 64
		l.outline_size = 0
		l.pixel_size = 0.0085
		l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		l.position = b.position + Vector3(0, -2.85, 0)
		add_child(l)
		_names.append(l)
	at = maxi(0, Lib.planet_order.find(from))
	cam = Camera3D.new()
	cam.fov = 45
	cam.far = 500
	cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(cam)
	cam.position = _view(at)
	_look = _spot(at)
	cam.look_at_from_position(cam.position, _look)
	cam.make_current()

func _spot(i: int) -> Vector3:
	# planets go right to left, like the writing
	return Vector3(-i * 7.4, sin(i * 1.9) * 1.1, -absf(sin(i * 1.1)) * 3.0)

func _view(i: int) -> Vector3:
	return _spot(i) + Vector3(-1.2, 0.9, 13.0)

func step(n: int) -> void:
	if not flying:
		at = wrapi(at + n, 0, _balls.size())

func pick_at(screen: Vector2) -> int:
	for i in _balls.size():
		var p := cam.unproject_position(_balls[i].global_position)
		var edge := cam.unproject_position(_balls[i].global_position + cam.global_basis.x * 2.0)
		if not cam.is_position_behind(_balls[i].global_position) and p.distance_to(screen) < p.distance_to(edge):
			return i
	return -1

func land() -> void:
	if flying:
		return
	flying = true
	var t := create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	t.tween_property(cam, "position", _spot(at) + Vector3(0.3, 0.4, 2.35), 1.1)
	await t.finished
	chosen.emit(Lib.planet_order[at])

func _process(delta: float) -> void:
	for i in _balls.size():
		_balls[i].rotation.y += delta * (0.10 if i == at else 0.04)
		var k := 1.0 - exp(-6.0 * delta)
		_balls[i].scale = _balls[i].scale.lerp(Vector3.ONE * (2.15 if i == at else 1.6), k)
		_names[i].modulate = _names[i].modulate.lerp(Color.WHITE if i == at else Color(1, 1, 1, 0.45), k)
	if not flying:
		var k := 1.0 - exp(-4.0 * delta)
		cam.position = cam.position.lerp(_view(at), k)
		_look = _look.lerp(_spot(at) + Vector3(-1.2, -0.35, 0), k)
	else:
		_look = _look.lerp(_spot(at), 1.0 - exp(-4.0 * delta))
	cam.look_at(_look)
