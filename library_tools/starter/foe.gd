extends StarterBody
class_name StarterFoe
## Walks around where it stands, comes after the hero when it sees them, hits when near.

@export var sees := 14.0
@export var damage := 8.0
var hero: CharacterBody3D
var _home := Vector3.ZERO
var _way: NavigationAgent3D
var _next := 0.0
var _awake := false
var _still := 0.0
var _aside := 0.0
var _side := 1.3
var _was := Vector3.INF

func _ready() -> void:
	super()
	add_to_group("foes")
	collision_layer = 2
	collision_mask = 3
	_home = global_position
	body.rotation.y = randf() * TAU
	_way = NavigationAgent3D.new()
	_way.path_desired_distance = 0.35
	_way.target_desired_distance = 0.8
	add_child(_way)

func _physics_process(delta: float) -> void:
	fall(delta)
	_next -= delta
	var v := Vector3.ZERO
	var pace := 0.0
	if alive() and hero:
		var to := hero.global_position - global_position
		var reach := 0.9 + tall * 0.35
		_awake = hero.alive() and (to.length() < sees * (1.6 if _awake else 1.0)) and absf(to.y) < 4.0
		if _awake and to.length() < reach:
			face(to, delta)
			if _busy <= -0.6: _hit(reach)
		elif _awake:
			if _next <= 0.0:
				_next = 0.25
				_way.target_position = hero.global_position
			pace = run_speed * 0.8
		elif _next <= 0.0 and _busy <= 0.0:
			_next = randf_range(3.0, 7.0)
			_way.target_position = _home + Vector3(randf_range(-4, 4), 0, randf_range(-4, 4))
		if not _awake and not _way.is_navigation_finished(): pace = walk_speed
		if pace > 0.0 and _busy <= 0.0:
			v = _way.get_next_path_position() - global_position
			if v.slide(Vector3.UP).length() < 0.05 and _awake: v = to # no way on the map: straight there
			v = v.slide(Vector3.UP).normalized() * pace
			_aside -= delta
			_still = _still + delta if _was.distance_to(global_position) < pace * delta * 0.3 else 0.0
			_was = global_position
			if _still > 0.5: # caught on something: a step to the side
				_still = 0.0
				_aside = 0.45
				_side = 1.3 if randf() < 0.5 else -1.3
			if _aside > 0.0: v = v.rotated(Vector3.UP, _side)
			face(v, delta, 7.0)
	velocity.x = move_toward(velocity.x, v.x, delta * 12.0)
	velocity.z = move_toward(velocity.z, v.z, delta * 12.0)
	climb(delta)
	move_and_slide()
	if alive(): gait(Vector2(velocity.x, velocity.z).length())

func _hit(reach: float) -> void:
	var len_ := once(["attack", "bite", "punch"], 1.1, 0.9)
	await get_tree().create_timer(maxf(len_ * 0.45, 0.25)).timeout
	if alive() and hero and hero.alive() and hero.global_position.distance_to(global_position) < reach + 0.5: hero.hurt(damage, global_position)

func hurt(n: float, from: Vector3) -> void:
	sees = maxf(sees, 30.0)
	super(n, from)
