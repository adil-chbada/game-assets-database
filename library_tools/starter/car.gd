extends CharacterBody3D
class_name StarterCar
## You, at the wheel of any car of the library. Up or W: go, down or S: brake, then back. Left and right: steer. Space: hand brake.
## Touch: hold the right half to go, slide on the left half to steer. Foes in the way are hit by the car.

signal died(who: Node)

@export var model: PackedScene
## white keeps the colour the car came with
@export var paint := Color(1, 1, 1)
@export var top_speed := 24.0
@export var power := 7.5
@export var health := 100.0

const FOE_AT := 3.5 # metres per second at which a hit hurts
var view := -1
var hp := 0.0
var tall := 1.5
var body: Node3D
var cam: Camera3D
var speed := 0.0
var _turn := 0.0
var _heading := 0.0
var _size := Vector3(1.7, 1.4, 4.4)
var _base := Vector2(1.3, 0.7)
var _stick := Vector2.ZERO
var _go := false
var _at := Vector3.INF

func _ready() -> void:
	hp = health
	body = Node3D.new()
	add_child(body)
	var m: Node3D = model.instantiate()
	for b: CollisionObject3D in m.find_children("*", "CollisionObject3D", true, false): b.queue_free()
	body.add_child(m)
	if paint != Color(1, 1, 1): LibraryCar.paint(m, paint)
	_base = LibraryCar.base(m)
	var box := AABB()
	for i: MeshInstance3D in m.find_children("Body*", "MeshInstance3D", true, false): box = box.merge(i.get_aabb())
	_size = box.size
	tall = _size.y
	# round below, so that kerbs and bumps pass under
	for z: float in [-1.0, 0.0, 1.0]:
		var c := CollisionShape3D.new()
		var s := SphereShape3D.new()
		s.radius = _size.x * 0.46
		c.shape = s
		c.position = Vector3(0, s.radius + 0.02, z * (_size.z * 0.5 - s.radius))
		add_child(c)
	floor_max_angle = deg_to_rad(40)
	floor_snap_length = 0.5
	collision_mask = 1
	cam = Camera3D.new()
	cam.top_level = true
	cam.fov = 66.0
	add_child(cam)
	cam.make_current()
	look_to(rotation.y)

func alive() -> bool: return hp > 0.0

func look_to(angle: float) -> void:
	_heading = angle
	rotation.y = angle
	_at = Vector3.INF

func show_effect(what: String, at: Vector3, size := 1.0) -> void:
	if ResourceLoader.exists(LibraryEffect.ROOT + what + ".scn"): LibraryEffect.at(get_tree().current_scene, what, at, size)

func hurt(n: float, _from: Vector3) -> void:
	if not alive(): return
	hp -= n * 0.4
	if hp <= 0.0:
		show_effect("smoke_black", global_position + global_basis.z * _size.z * 0.35 + Vector3.UP * 0.9)
		died.emit(self)

func _unhandled_input(e: InputEvent) -> void:
	if not (e is InputEventScreenTouch or e is InputEventScreenDrag): return
	var left: bool = e.position.x < get_viewport().get_visible_rect().size.x * 0.5
	if e is InputEventScreenTouch and not left: _go = e.pressed
	elif e is InputEventScreenTouch and not e.pressed: _stick = Vector2.ZERO
	elif e is InputEventScreenDrag and left: _stick.x = clampf(_stick.x + e.relative.x / 90.0, -1.0, 1.0)

func _axis(minus: Array, plus: Array) -> float:
	var v := 0.0
	for k: Key in plus: v = maxf(v, float(Input.is_physical_key_pressed(k)))
	for k: Key in minus: v -= float(Input.is_physical_key_pressed(k) and v > -1.0)
	return clampf(v, -1.0, 1.0)

func _physics_process(delta: float) -> void:
	var gas := _axis([KEY_S, KEY_DOWN], [KEY_W, KEY_UP]) + float(_go) + _stick.y + Input.get_joy_axis(0, JOY_AXIS_TRIGGER_RIGHT) - Input.get_joy_axis(0, JOY_AXIS_TRIGGER_LEFT)
	var side := _axis([KEY_D, KEY_RIGHT], [KEY_A, KEY_LEFT]) - _stick.x - (Input.get_joy_axis(0, JOY_AXIS_LEFT_X) if absf(Input.get_joy_axis(0, JOY_AXIS_LEFT_X)) > 0.15 else 0.0)
	var hand := Input.is_physical_key_pressed(KEY_SPACE)
	if not alive(): gas = 0.0
	gas = clampf(gas, -1.0, 1.0)
	if gas > 0.0 and speed >= -0.1: speed = move_toward(speed, top_speed * gas, power * (1.15 - speed / top_speed) * delta)
	elif gas < 0.0 and speed > 0.3: speed = move_toward(speed, 0.0, 16.0 * delta)
	elif gas < 0.0: speed = move_toward(speed, -6.0, 4.0 * delta)
	elif gas > 0.0: speed = move_toward(speed, 0.0, 16.0 * delta)
	else: speed = move_toward(speed, 0.0, (1.8 + absf(speed) * 0.08) * delta)
	if hand: speed = move_toward(speed, 0.0, 11.0 * delta)
	# the faster, the less the wheels turn
	_turn = move_toward(_turn, clampf(side, -1.0, 1.0) * lerpf(0.58, 0.13, clampf(absf(speed) / top_speed, 0.0, 1.0)), 2.4 * delta)
	_heading += speed / maxf(_base.x * 2.0, 1.0) * tan(_turn) * delta * (1.5 if hand else 1.0)
	rotation.y = _heading
	var f := Vector3(sin(_heading), 0, cos(_heading))
	velocity.x = f.x * speed
	velocity.z = f.z * speed
	velocity.y = velocity.y - 19.0 * delta if not is_on_floor() else -0.5
	var was := global_position
	move_and_slide()
	# what we ran into takes the speed away
	var real := (global_position - was).slide(Vector3.UP).dot(f) / delta
	if absf(real) < absf(speed) * 0.6 and absf(speed) > 1.0:
		if absf(speed) > 8.0: show_effect("sparks", global_position + f * _size.z * 0.5 + Vector3.UP * 0.5, 0.8)
		speed = lerpf(speed, real, 0.35)
	for x: Node3D in get_tree().get_nodes_in_group("foes"):
		var to := to_local(x.global_position)
		if absf(to.x) < _size.x * 0.5 + 0.35 and absf(to.z) < _size.z * 0.5 + 0.35 and absf(to.y) < 1.6:
			if absf(speed) > FOE_AT and x.alive():
				x.hurt(absf(speed) * 9.0, global_position)
				x.velocity += f * speed * 0.7 + Vector3.UP * 2.0
				speed *= 0.86
	LibraryCar.roll(body, speed * delta)
	LibraryCar.steer(body, _turn)
	# the body leans with the ground, and a little in the bends
	var n := get_floor_normal() if is_on_floor() else Vector3.UP
	var a := _ground(f * _base.x)
	var b := _ground(-f * _base.x)
	if a != INF and b != INF: n = (Vector3.UP * _base.x * 2.0 - f * (a - b)).normalized()
	var ln := global_basis.inverse() * n
	body.rotation.x = lerp_angle(body.rotation.x, atan2(ln.z, ln.y), 1.0 - exp(-10.0 * delta))
	body.rotation.z = lerp_angle(body.rotation.z, _turn * speed * 0.006, 1.0 - exp(-6.0 * delta))

func _ground(off: Vector3) -> float:
	var p := global_position + off
	var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.8, p - Vector3.UP * 0.9, 1, [get_rid()]))
	return hit.position.y if hit else INF

func _process(delta: float) -> void:
	var up := maxf(_size.y * 0.75, 1.0)
	var to := global_position + Vector3.UP * up
	_at = to if _at == Vector3.INF else _at.lerp(to, 1.0 - exp(-16.0 * delta))
	var back := Basis(Vector3.UP, lerp_angle(cam.rotation.y, _heading + PI, 1.0 - exp(-5.0 * delta)) if cam.global_position != Vector3.ZERO else _heading + PI) * Basis(Vector3.RIGHT, -0.24)
	var far := _at + back.z * (_size.z * 1.05 + 2.0 + absf(speed) * 0.06)
	var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(_at, far, 1, [get_rid()]))
	cam.global_transform = Transform3D(back, _at.lerp(hit.position, 0.92) if hit else far)
	cam.fov = 64.0 + absf(speed) * 0.45
