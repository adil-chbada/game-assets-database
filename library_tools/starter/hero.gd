extends StarterBody
class_name StarterHero
## You. Four ways to look: from behind, from above, through the eyes, from the side.
## Move: WASD, arrows, left stick or the left half of a touch screen. Look: mouse, right stick, right half of the screen.
## Hit or shoot: left button, J, X on a pad, or a tap. Run: Shift. Jump: Space. Esc lets the mouse go.

enum View { THIRD, TOP, FIRST, SIDE }
@export var view: View = View.THIRD
## held in the right hand, aimed with the pistol moves; leave it empty to fight with the hands
@export var gun: PackedScene
## or something to swing: a sword, an axe, a bat
@export var tool: PackedScene
## on the head or on the back: a piece of the kit wear
@export var worn: PackedScene
@export var damage := 34.0
var _using_gun := true
var _gun_node: Node3D
var _tool_node: Node3D

var cam: Camera3D
var yaw := 0.0
var pitch := -0.2
var _speed := 0.0
var _stick := Vector2.ZERO # touch
var _touch := {} # finger -> [where it began, when, left side?]
var _air := 0.0
var _mouse := false # the last thing touched was a mouse, so it aims

const KEYS := {
	"go_left": [KEY_A, KEY_LEFT], "go_right": [KEY_D, KEY_RIGHT], "go_up": [KEY_W, KEY_UP], "go_down": [KEY_S, KEY_DOWN],
	"run": [KEY_SHIFT], "jump": [KEY_SPACE], "hit": [KEY_J, KEY_CTRL],
}
const PAD := {"go_left": [JOY_AXIS_LEFT_X, -1.0], "go_right": [JOY_AXIS_LEFT_X, 1.0], "go_up": [JOY_AXIS_LEFT_Y, -1.0], "go_down": [JOY_AXIS_LEFT_Y, 1.0], "run": [JOY_AXIS_TRIGGER_LEFT, 1.0]}

func _ready() -> void:
	super()
	for a: String in KEYS:
		if InputMap.has_action(a): continue
		InputMap.add_action(a, 0.2)
		for k: Key in KEYS[a]:
			var e := InputEventKey.new()
			e.physical_keycode = k
			InputMap.action_add_event(a, e)
		if PAD.has(a):
			var m := InputEventJoypadMotion.new()
			m.axis = PAD[a][0]
			m.axis_value = PAD[a][1]
			InputMap.action_add_event(a, m)
	for b: Array in [["jump", JOY_BUTTON_A], ["hit", JOY_BUTTON_X]]:
		var e := InputEventJoypadButton.new()
		e.button_index = b[1]
		InputMap.action_add_event(b[0], e)
	cam = Camera3D.new()
	cam.top_level = true
	cam.fov = 60.0 if view != View.FIRST else 72.0
	add_child(cam)
	yaw = rotation.y + PI if view in [View.THIRD, View.FIRST] else 0.0
	body.rotation.y = rotation.y
	rotation = Vector3.ZERO
	if view == View.FIRST:
		body.reparent(cam, false)
		body.rotation = Vector3.ZERO
		cam.near = 0.03
		_shape_of_eyes()
	if gun: _gun_node = LibraryHold.gun(body, gun)
	if tool and view != View.FIRST: _tool_node = LibraryHold.tool(body, tool)
	_using_gun = _gun_node != null
	_sync_weapon()
	if worn and view != View.FIRST: LibraryHold.wear(body, worn)
	cam.make_current()
	if view in [View.THIRD, View.FIRST] and not DisplayServer.is_touchscreen_available(): Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	_look(1.0)

## Turns the hero, and the camera behind them, this way.
func look_to(angle: float) -> void:
	if view != View.FIRST: body.rotation.y = angle
	if view in [View.THIRD, View.FIRST]: yaw = angle + PI

func _shape_of_eyes() -> void: # hands have no height of their own
	tall = 1.75
	walk_speed = 2.0
	run_speed = 4.5
	for c in get_children():
		if c is CollisionShape3D:
			c.shape.radius = 0.28
			c.shape.height = tall
			c.position.y = tall * 0.5

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion: _mouse = true
	elif e is InputEventScreenTouch or e is InputEventJoypadMotion or e is InputEventJoypadButton: _mouse = false
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: turn(e.relative * 0.0028)
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and not DisplayServer.is_touchscreen_available():
		if view in [View.THIRD, View.FIRST] and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		else: hit()
	elif e.is_action_pressed("hit"): hit()
	elif e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_Q, KEY_TAB]: switch_weapon()
	elif e.is_action_pressed("ui_cancel"): Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif e is InputEventScreenTouch:
		if e.pressed: _touch[e.index] = [e.position, Time.get_ticks_msec(), e.position.x < get_viewport().get_visible_rect().size.x * 0.45]
		elif _touch.has(e.index):
			if _touch[e.index][2]: _stick = Vector2.ZERO
			elif Time.get_ticks_msec() - _touch[e.index][1] < 220 and e.position.distance_to(_touch[e.index][0]) < 24.0: hit()
			_touch.erase(e.index)
	elif e is InputEventScreenDrag and _touch.has(e.index):
		if _touch[e.index][2]: _stick = ((e.position - _touch[e.index][0]) / 90.0).limit_length(1.0)
		else: turn(e.relative * 0.005)

func turn(v: Vector2) -> void:
	if view in [View.THIRD, View.FIRST]:
		yaw = wrapf(yaw - v.x, -PI, PI)
		pitch = clampf(pitch - v.y, -1.2, 1.2 if view == View.FIRST else 0.5)

func _physics_process(delta: float) -> void:
	fall(delta)
	var v := (Input.get_vector("go_left", "go_right", "go_up", "go_down") + _stick).limit_length(1.0)
	if view == View.SIDE: v.y = 0.0
	if not alive(): v = Vector2.ZERO
	var dir := Vector3(v.x, 0, v.y).rotated(Vector3.UP, yaw)
	var want := v.length() * (run_speed if Input.is_action_pressed("run") or _stick.length() > 0.95 else walk_speed * 1.3)
	if _busy > 0.0 and is_on_floor() and view != View.FIRST: want *= 0.25
	_speed = move_toward(_speed, want, delta * 14.0)
	var flat := dir.normalized() * _speed if dir.length() > 0.05 else Vector3(velocity.x, 0, velocity.z).limit_length(_speed)
	velocity.x = lerpf(velocity.x, flat.x, 1.0 - exp(-14.0 * delta))
	velocity.z = lerpf(velocity.z, flat.z, 1.0 - exp(-14.0 * delta))
	if alive() and is_on_floor() and Input.is_action_just_pressed("jump"):
		velocity.y = 7.6 if view == View.SIDE else 6.6
		_busy = 0.0
	if view != View.FIRST: face(dir, delta)
	climb(delta)
	move_and_slide()
	if view == View.SIDE: global_position.z = move_toward(global_position.z, 0.0, delta)
	_air = 0.0 if is_on_floor() else _air + delta
	if view == View.FIRST:
		if _busy <= 0.0: play("pistol_idle" if gun else "idle")
	elif _air > 0.12 and _busy <= 0.0: play(one_of(["jump_air", "jump", "idle"]), 0.12)
	elif gun and _speed < 0.2 and _busy <= 0.0: play("pistol_idle")
	else: gait(Vector2(velocity.x, velocity.z).length())
	turn(Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y)) * 0.05 if absf(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X)) + absf(Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y)) > 0.25 else Vector2.ZERO)

func _sync_weapon() -> void:
	if _gun_node: _gun_node.visible = _using_gun
	if _tool_node: _tool_node.visible = not _using_gun

func switch_weapon() -> void:
	if _gun_node and _tool_node:
		_using_gun = not _using_gun
		_sync_weapon()

func hit() -> void:
	if not alive() or _busy > 0.12: return
	if gun and _using_gun:
		_shoot()
		return
	if view == View.TOP: _aim_at_mouse()
	play_sfx("sword_swing", -7.0, randf_range(0.92, 1.1))
	var len_ := once(["attack", "punch", "bite"], 1.4, 0.7)
	await get_tree().create_timer(minf(len_ * 0.45, 0.4)).timeout
	if not alive(): return
	var f := _front()
	for x in get_tree().get_nodes_in_group("foes"):
		var to: Vector3 = x.global_position - global_position
		if to.length() < 1.4 + tall * 0.5 + (0.5 if tool else 0.0) and (to.length() < 0.8 or to.normalized().dot(f) > 0.35): x.hurt(damage * (1.6 if tool else 1.0), global_position)

func _shoot() -> void:
	if view == View.TOP: _aim_at_mouse()
	elif view == View.THIRD: body.rotation.y = yaw + PI
	play_sfx("gun_shot", -4.0, randf_range(0.94, 1.06))
	once(["pistol_shoot", "attack"], 1.6, 0.8)
	var from := cam.global_position if view in [View.FIRST, View.THIRD] else global_position + Vector3.UP * tall * 0.7
	var d := -cam.global_basis.z if view in [View.FIRST, View.THIRD] else _front()
	var q := PhysicsRayQueryParameters3D.create(from, from + d * 80.0, 3, [get_rid()])
	var got := get_world_3d().direct_space_state.intersect_ray(q)
	var tip := LibraryHold.tip(body)
	show_effect("muzzle_flash", tip, 0.6)
	if got:
		if got.collider is StarterBody: got.collider.hurt(damage, global_position)
		else: show_effect("sparks", got.position, 0.5)

func _front() -> Vector3:
	return -cam.global_basis.z.slide(Vector3.UP).normalized() if view == View.FIRST else Vector3(sin(body.rotation.y), 0, cos(body.rotation.y))

func _aim_at_mouse() -> void:
	if not _mouse: # a pad or a finger: towards the nearest foe
		var near: Node3D
		for x: Node3D in get_tree().get_nodes_in_group("foes"):
			if near == null or x.global_position.distance_to(global_position) < near.global_position.distance_to(global_position): near = x
		if near and near.global_position.distance_to(global_position) < 9.0: body.rotation.y = atan2(near.global_position.x - global_position.x, near.global_position.z - global_position.z)
		return
	var m := get_viewport().get_mouse_position()
	var p: Variant = Plane(Vector3.UP, global_position.y + 0.9).intersects_ray(cam.project_ray_origin(m), cam.project_ray_normal(m))
	if p: body.rotation.y = atan2(p.x - global_position.x, p.z - global_position.z)

func _process(delta: float) -> void:
	_look(1.0 - exp(-12.0 * delta))

var _at := Vector3.INF
func _look(k: float) -> void:
	var up: float = {View.THIRD: tall * 0.88, View.TOP: 0.8, View.FIRST: tall * 0.94, View.SIDE: 1.2}[view]
	var to := global_position + Vector3.UP * up
	_at = to if _at == Vector3.INF or view == View.FIRST or _at.distance_to(to) > 6.0 else _at.lerp(to, k)
	match view:
		View.FIRST: cam.global_transform = Transform3D(Basis.from_euler(Vector3(pitch, yaw, 0)), _at)
		View.TOP: cam.global_transform = Transform3D(Basis.from_euler(Vector3(-1.02, yaw, 0)), _at + Basis.from_euler(Vector3(-1.02, yaw, 0)).z * 11.0)
		View.SIDE: cam.global_transform = Transform3D(Basis.from_euler(Vector3(-0.12, 0, 0)), _at + Vector3(0, 1.0, 9.0))
		View.THIRD:
			var b := Basis.from_euler(Vector3(pitch, yaw, 0))
			var far := _at + b.x * tall * 0.2 + b.z * tall * 2.0
			var got := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(_at, far, 1, [get_rid()]))
			cam.global_transform = Transform3D(b, _at.lerp(got.position, 0.9) if got else far)
