class_name Roamer
extends Node3D
## A model living near its home on a planet: it wanders, stops, looks around, and waits when you come close.

const SHOW := ["wave", "look_around", "talk", "cheer", "dance", "graze", "clap", "pick_up", "attack"]

var actor: Actor
var id: String
var home: Vector3
var wander := 3.0
var planet: Node3D
var busy := false
var shown := ""
var _goal: Vector3
var _wait := 0.0
var _speed := 0.0
var _target_speed := 0.0
var _label: Label3D
var _ring: MeshInstance3D
var rng := RandomNumberGenerator.new()

func setup(model_id: String, at: Vector3, radius: float, on: Node3D) -> void:
	id = model_id
	planet = on
	home = at
	wander = radius
	rng.seed = hash(model_id)
	actor = Actor.make(model_id)
	actor.wear(Lib.look(model_id)) if Lib.looks.has(model_id) else null
	add_child(actor)
	if actor.ap:
		actor.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	position = at
	rotation.y = rng.randf() * TAU
	_goal = at
	_wait = rng.randf_range(0.5, 5.0)
	var d: Dictionary = actor.data
	_label = Label3D.new()
	_label.text = d.name_ar
	_label.font = UiKit.bold()
	_label.font_size = 44
	_label.outline_size = 10
	_label.outline_modulate = Color(0.03, 0.05, 0.1, 0.75)
	_label.pixel_size = 0.0042
	_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_label.position.y = minf(float(d.height), 4.2) + 0.38
	_label.visibility_range_end = 17.0
	_label.visibility_range_end_margin = 3.0
	_label.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	if d.kind == "nature":
		_label.position.y = minf(float(d.height) + 0.35, 2.5)
		_label.no_depth_test = true
	add_child(_label)
	_ring = MeshInstance3D.new()
	var q := PlaneMesh.new()
	var b := actor.box()
	var r := clampf(maxf(b.size.x, b.size.z) * 0.5, 0.5, 2.2) if d.kind != "people" else 0.62
	q.size = Vector2.ONE * r * 2.6
	_ring.mesh = q
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/ring.gdshader")
	_ring.material_override = m
	_ring.position.y = 0.07
	_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_ring.visible = false
	add_child(_ring)

func mark(near: bool, picked: bool) -> void:
	_ring.visible = near or picked
	(_ring.material_override as ShaderMaterial).set_shader_parameter("color", Color("#5fd38a") if picked else Color(1, 1, 1, 0.9))
	_label.modulate = Color("#8ff0b0") if picked else Color.WHITE

func named(on: bool) -> void:
	_label.visible = on

func radius() -> float:
	return (_ring.mesh as PlaneMesh).size.x * 0.4

## Someone is close: stop and turn to them.
func attend(to: Vector3, delta: float) -> void:
	busy = true
	_target_speed = 0.0
	if wander > 0.0 and shown == "":
		var d := to - global_position
		rotation.y = lerp_angle(rotation.y, atan2(d.x, d.z), 1.0 - exp(-4.0 * delta))

func show_clip(step: int) -> String:
	var all := Lib.moves(id)
	if all.is_empty() or actor.ap == null:
		return ""
	var i := all.find(shown if shown != "" else "idle")
	shown = all[(i + step + all.size()) % all.size()]
	actor.play(shown, 0.2)
	return shown

## Bones move every frame near you, and less often far away or behind you.
func _bones(delta: float) -> void:
	_due += delta
	var cam := get_viewport().get_camera_3d()
	var d := cam.global_position.distance_to(global_position) if cam else 0.0
	var gap := 0.0 if d < 22.0 else (0.045 if d < 45.0 else 0.1)
	if cam and d > 6.0 and cam.global_basis.z.dot(global_position - cam.global_position) > 0.0:
		gap = 0.25
	if planet.phone:
		gap = 0.03 if d < 12.0 else (0.066 if d < 22.0 else 0.14)
		if cam and d > 5.0 and cam.global_basis.z.dot(global_position - cam.global_position) > 0.0:
			gap = 1.0
	if _due >= gap:
		actor.ap.advance(_due)
		_due = 0.0

var _due := 0.0

func _process(delta: float) -> void:
	if actor.ap:
		_bones(delta)
	if wander <= 0.0 or actor.ap == null:
		return
	if busy:
		busy = false
		if shown != "":
			if not actor.ap.is_playing():
				actor.ap.play(shown)
			return
		_speed = move_toward(_speed, 0.0, delta * 5.0)
		actor.move(_speed)
		return
	shown = ""
	_wait -= delta
	var to := _goal - position
	to.y = 0.0
	if to.length() < 0.35 or _wait > 0.0:
		_target_speed = 0.0
		if _wait <= -0.2 or (_wait <= 0.0 and to.length() < 0.35):
			if rng.randf() < 0.45:
				_wait = rng.randf_range(2.5, 6.0)
				var opts := SHOW.filter(func(c: String) -> bool: return actor.has(c))
				if opts.size() > 0 and _speed < 0.05:
					actor.play(opts[rng.randi() % opts.size()], 0.3)
			else:
				var a := rng.randf() * TAU
				_goal = home + Vector3(sin(a), 0, cos(a)) * wander * sqrt(rng.randf())
				_wait = 0.0
		elif _speed > 0.0:
			_speed = move_toward(_speed, 0.0, delta * 2.5)
			actor.move(_speed)
		elif not actor.ap.is_playing():
			actor.play("idle", 0.3)
		return
	_target_speed = actor.walk_speed()
	var want := atan2(to.x, to.z)
	rotation.y = rotate_toward(rotation.y, want, delta * 2.6)
	var facing := cos(angle_difference(rotation.y, want))
	_speed = move_toward(_speed, _target_speed * clampf(facing, 0.25, 1.0), delta * 2.0)
	actor.move(maxf(_speed, 0.15))
	position += Vector3(sin(rotation.y), 0, cos(rotation.y)) * _speed * delta
	position.y = planet.height_at(position.x, position.z)
	if _wait < -14.0:
		_goal = position
