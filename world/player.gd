class_name Player
extends CharacterBody3D
## You: any model of the library, seen from behind or from above.

var actor: Actor
var planet: Planet
var top_view := false
var yaw := PI
var pitch := -0.22
var dist := 4.4
var input_on := true
var stick := Vector2.ZERO
var sprint_touch := false
var cam: Camera3D
var clip := ""
var sound: Sound
var _seen: Node3D
var _was := []
var _free_look := false
var _speed := 0.0
var _air := 0.0
var _land := 0.0
var _cam_at := Vector3.ZERO
var _cam_dist := 4.4
var _cam_pitch := -0.22
var _shape: CollisionShape3D
var driving := false
var car_id := ""
var car_node: Node3D
var _car_speed := 0.0
var _car_turn := 0.0
var _car_heading := 0.0
var _car_base := Vector2(1.3, 0.7)
var _car_paint_i := 0
const CAR_PAINTS := [Color(1, 1, 1), Color("#b92822"), Color("#1b4d8a"), Color("#266b46"), Color("#e0a628"), Color("#1e2024"), Color("#d6d8dc")]
const CAR_PAINT_NAMES := ["الأصلي", "حمر", "زرق", "خضر", "صفر", "كحل", "بيض"]

func setup(id: String, on: Planet) -> void:
	planet = on
	_shape = CollisionShape3D.new()
	_shape.shape = CapsuleShape3D.new()
	add_child(_shape)
	cam = Camera3D.new()
	cam.top_level = true
	cam.far = 1600.0
	cam.fov = 58.0
	cam.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(cam)
	floor_max_angle = deg_to_rad(52)
	floor_snap_length = 0.45
	become(id)

func become(id: String) -> void:
	if driving:
		exit_car()
	var r := 0.0
	if actor:
		r = actor.rotation.y
		actor.queue_free()
	actor = Actor.make(id)
	if Lib.looks.has(id):
		actor.wear(Lib.look(id))
	add_child(actor)
	actor.rotation.y = r
	var h: float = clampf(actor.data.height, 0.5, 2.3)
	var c := _shape.shape as CapsuleShape3D
	c.radius = clampf(h * 0.17, 0.16, 0.5)
	c.height = maxf(h * 0.95, c.radius * 2.0)
	_shape.position.y = c.height * 0.5
	clip = ""

func enter_car(id: String, at: Vector3, heading: float) -> bool:
	var m := Lib.spawn(id)
	if m == null:
		return false
	if driving:
		exit_car()
	for col: CollisionObject3D in m.find_children("*", "CollisionObject3D", true, false):
		col.queue_free()
	car_node = Node3D.new()
	car_node.add_child(m)
	add_child(car_node)
	_car_base = LibraryCar.base(m)
	driving = true
	car_id = id
	_car_speed = 0.0
	_car_turn = 0.0
	_car_heading = heading
	_car_paint_i = 0
	actor.visible = false
	global_position = at + Vector3.UP * 0.15
	car_node.rotation.y = heading
	yaw = heading + PI
	var c := _shape.shape as CapsuleShape3D
	c.radius = 0.85
	c.height = 1.75
	_shape.position.y = 0.88
	reset_physics_interpolation()
	return true

func cycle_car_paint() -> String:
	if not driving or car_node == null:
		return ""
	_car_paint_i = (_car_paint_i + 1) % CAR_PAINTS.size()
	var col: Color = CAR_PAINTS[_car_paint_i]
	if _car_paint_i == 0:
		var p_hex: Variant = Lib.models[car_id].get("paint", "#cccccc")
		col = Color(String(p_hex)) if p_hex is String else Color(0.8, 0.8, 0.8)
	LibraryCar.paint(car_node, col)
	return CAR_PAINT_NAMES[_car_paint_i]

func exit_car() -> void:
	if not driving:
		return
	driving = false
	car_id = ""
	if car_node:
		car_node.queue_free()
		car_node = null
	actor.visible = true
	actor.rotation.y = _car_heading
	var h: float = clampf(actor.data.height, 0.5, 2.3)
	var c := _shape.shape as CapsuleShape3D
	c.radius = clampf(h * 0.17, 0.16, 0.5)
	c.height = maxf(h * 0.95, c.radius * 2.0)
	_shape.position.y = c.height * 0.5
	global_position += Vector3(cos(_car_heading), 0.1, -sin(_car_heading)) * 1.6
	_car_speed = 0.0
	cam.fov = 58.0
	if sound:
		sound.engine(false)

func place(p: Vector3, face: float) -> void:
	global_position = p
	velocity = Vector3.ZERO
	actor.rotation.y = face
	yaw = face + PI
	reset_physics_interpolation()
	_cam_at = p + Vector3.UP * _eye()
	_camera(1.0, true)

## Swings the camera to the front of a person while their look is being changed.
func look_at_one(n: Node3D) -> void:
	if n and _seen == null:
		_was = [yaw, pitch, dist, top_view]
	if n:
		_seen = n
		actor.visible = n == actor
		var h := float(n.data.height)
		yaw = n.global_rotation.y + 0.35
		pitch = -0.08
		_free_look = false
		dist = clampf(h * 1.75, 1.8, 6.0)
		top_view = false
	elif _seen:
		_seen = null
		actor.visible = true
		yaw = _was[0]
		pitch = _was[1]
		dist = _was[2]
		top_view = _was[3]

func _eye() -> float:
	return clampf(float(actor.data.height) * 0.86, 0.5, 2.2)

func turn(v: Vector2) -> void:
	_free_look = true
	yaw = wrapf(yaw - v.x, -PI, PI)
	pitch = clampf(pitch - v.y, -1.25, 0.35)

func zoom(d: float) -> void:
	dist = clampf(dist * (1.0 + d), 1.3, 13.0)

func show_clip(step: int) -> String:
	var all := Lib.moves(actor.id)
	if all.is_empty():
		return ""
	clip = all[(maxi(all.find(clip), 0) + step + all.size()) % all.size()]
	actor.play(clip, 0.2)
	return clip

func _physics_process(delta: float) -> void:
	if driving:
		_drive_physics(delta)
		return
	var v := Vector2.ZERO
	var fast := false
	if input_on:
		v.x = float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT))
		v.y = float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)) - float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP))
		v = v.limit_length(1.0)
		v += stick
		v = v.limit_length(1.0)
		fast = Input.is_physical_key_pressed(KEY_SHIFT) or sprint_touch
	var dir := Vector3(v.x, 0, v.y).rotated(Vector3.UP, yaw)
	var walk := maxf(actor.walk_speed(), 1.0) * 1.25
	var want := 0.0
	if v.length() > 0.05:
		clip = ""
		want = (maxf(actor.top_speed(), walk * 1.8) if fast else walk) * v.length()
	_speed = move_toward(_speed, want, delta * (9.0 if want > _speed else 12.0))
	if dir.length() > 0.05:
		var a := atan2(dir.x, dir.z)
		actor.rotation.y = lerp_angle(actor.rotation.y, a, 1.0 - exp(-9.0 * delta))
	var f := Vector3(sin(actor.rotation.y), 0, cos(actor.rotation.y))
	velocity.x = f.x * _speed
	velocity.z = f.z * _speed
	if is_on_floor():
		if _air > 0.35 and sound:
			sound.play("land")
		if _air > 0.35 and actor.has("jump_land"):
			_land = 0.22
			actor.play("jump_land", 0.08, 2.0)
		_air = 0.0
		if input_on and Input.is_physical_key_pressed(KEY_SPACE):
			jump()
	else:
		_air += delta
		velocity.y -= 19.0 * delta
	climb(delta)
	move_and_slide()
	# the edge of the planet turns you around instead of dropping you
	var flat := Vector2(global_position.x, global_position.z)
	if flat.length() > Planet.EDGE:
		flat = flat.normalized() * Planet.EDGE
		global_position = Vector3(flat.x, global_position.y, flat.y)
	if planet.theme.has("place") and global_position.y < planet.start.origin.y - 2.6:
		place(planet.start.origin, planet.start.basis.get_euler().y)
	if global_position.y < planet.height_at(flat.x, flat.y) - 2.0:
		global_position.y = planet.height_at(flat.x, flat.y) + 0.3
	_land -= delta
	if _air > 0.14:
		if actor.has("jump_air"):
			actor.play("jump_air", 0.15)
	elif _land > 0.0 and _speed < 1.0:
		pass
	elif clip != "":
		if not actor.ap.is_playing():
			actor.ap.play(clip)
	else:
		actor.move(_speed)
		if sound and _air < 0.05 and actor.steps() > 0:
			var surf := "snow" if planet.theme.id == "winter" else ("sand" if planet.theme.id == "sea" else "")
			sound.step(planet.is_hard(global_position), _speed, float(actor.data.height) / 1.75, surf)

## Kerbs and stairs: a low edge in the way is climbed instead of stopping you. Call it just before move_and_slide.
func climb(delta: float, high := 0.4) -> void:
	var way := Vector3(velocity.x, 0, velocity.z) * delta
	if not is_on_floor() or way.length() < 0.002: return
	if not test_move(global_transform, way): return
	var ahead := way.normalized() * maxf(way.length(), 0.08)
	var up := global_transform.translated(Vector3.UP * high)
	if test_move(global_transform, Vector3.UP * high) or test_move(up, ahead): return
	var hit := KinematicCollision3D.new()
	if test_move(up.translated(ahead), Vector3.DOWN * high, hit) and hit.get_normal().y > 0.7:
		var rise := high - hit.get_travel().length()
		if rise > 0.02: global_position += Vector3.UP * (rise + 0.01) + ahead * 0.5

func jump() -> void:
	if not driving and is_on_floor():
		clip = ""
		velocity.y = 6.4
		_air = 0.15

func _drive_physics(delta: float) -> void:
	var gas := 0.0
	var steer := 0.0
	var hand := false
	if input_on:
		gas = float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP)) - float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)) - stick.y
		steer = float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT)) - float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) - stick.x
		hand = Input.is_physical_key_pressed(KEY_SPACE)
	gas = clampf(gas, -1.0, 1.0)
	var top := 22.0
	if gas > 0.0 and _car_speed >= -0.1:
		_car_speed = move_toward(_car_speed, top * gas, 9.0 * (1.15 - _car_speed / top) * delta)
	elif gas < 0.0 and _car_speed > 0.3:
		_car_speed = move_toward(_car_speed, 0.0, 18.0 * delta)
	elif gas < 0.0:
		_car_speed = move_toward(_car_speed, -7.0, 5.0 * delta)
	elif gas > 0.0:
		_car_speed = move_toward(_car_speed, 0.0, 18.0 * delta)
	else:
		_car_speed = move_toward(_car_speed, 0.0, (2.2 + absf(_car_speed) * 0.1) * delta)
	if hand:
		_car_speed = move_toward(_car_speed, 0.0, 14.0 * delta)
	_car_turn = move_toward(_car_turn, clampf(steer, -1.0, 1.0) * lerpf(0.55, 0.14, clampf(absf(_car_speed) / top, 0.0, 1.0)), 2.8 * delta)
	_car_heading += _car_speed / maxf(_car_base.x * 2.0, 1.0) * tan(_car_turn) * delta * (1.5 if hand else 1.0)
	var f := Vector3(sin(_car_heading), 0, cos(_car_heading))
	velocity.x = f.x * _car_speed
	velocity.z = f.z * _car_speed
	velocity.y = velocity.y - 19.0 * delta if not is_on_floor() else -0.5
	move_and_slide()
	var flat := Vector2(global_position.x, global_position.z)
	if flat.length() > Planet.EDGE:
		flat = flat.normalized() * Planet.EDGE
		global_position = Vector3(flat.x, global_position.y, flat.y)
		_car_speed *= 0.4
	if global_position.y < planet.height_at(flat.x, flat.y) - 2.0:
		global_position.y = planet.height_at(flat.x, flat.y) + 0.3
	if car_node:
		car_node.rotation.y = _car_heading
		LibraryCar.roll(car_node, _car_speed * delta)
		LibraryCar.steer(car_node, _car_turn)
	if sound:
		sound.engine(true, _car_speed)
	yaw = lerp_angle(yaw, _car_heading + PI, 1.0 - exp(-4.5 * delta))
	cam.fov = lerpf(cam.fov, 60.0 + absf(_car_speed) * 0.45, 1.0 - exp(-6.0 * delta))

func _process(delta: float) -> void:
	_camera(delta, false)
	var petals := planet.get_node_or_null("Petals")
	if petals:
		petals.position = Vector3(global_position.x, global_position.y + 8.0, global_position.z)

func _camera(delta: float, snap: bool) -> void:
	var k := 1.0 if snap else 1.0 - exp(-14.0 * delta)
	var body := get_global_transform_interpolated().origin if not snap else global_position
	var up := _eye() if not top_view else 0.6
	if is_instance_valid(_seen):
		body = _seen.global_position
		up = float(_seen.data.height) * 0.55
		k = minf(k, 1.0 - exp(-7.0 * delta)) if not snap else 1.0
		if not _free_look:
			yaw = lerp_angle(yaw, _seen.global_rotation.y + 0.35, 1.0 - exp(-5.0 * delta))
	_cam_at = _cam_at.lerp(body + Vector3.UP * up, k)
	var want_dist := 12.5 if top_view else (maxf(dist, 6.4) if driving else dist)
	_cam_dist = lerpf(_cam_dist, want_dist, 1.0 if snap else 1.0 - exp(-6.0 * delta))
	_cam_pitch = lerpf(_cam_pitch, -1.02 if top_view else pitch, 1.0 if snap else 1.0 - exp(-(6.0 if top_view else 20.0) * delta))
	var b := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, _cam_pitch)
	var side := b.x * _cam_dist * 0.2 if is_instance_valid(_seen) else Vector3.ZERO if top_view else b.x * 0.28 * minf(_cam_dist / 3.0, 1.0)
	var at := _cam_at + side
	var to := at + b.z * _cam_dist
	if planet and not top_view:
		var q := PhysicsRayQueryParameters3D.create(at, to, 1, [get_rid()])
		var hit := get_world_3d().direct_space_state.intersect_ray(q) if is_inside_tree() else {}
		if hit:
			to = at.lerp(hit.position, 0.92)
		to.y = maxf(to.y, planet.height_at(to.x, to.z) + 0.25)
	cam.global_transform = Transform3D(b, to)
