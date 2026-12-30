extends CharacterBody3D
class_name StarterBody
## What the hero and the foes share: a model of the library, its moves at the right speed, health, hits and falling.
## Free to change: this folder belongs to your game now.

signal died(who: StarterBody)

## any scene of model_library with moves
@export var model: PackedScene
@export var health := 100.0

const GAITS := ["walk", "walk_fast", "run", "sprint", "swim", "fly"]
var body: Node3D
var ap: AnimationPlayer
var hp := 0.0
var tall := 1.75
var walk_speed := 1.4
var run_speed := 3.5
var _gaits: Array = [] # [metres per second at which the feet do not slide, clip]
var _busy := 0.0

func _ready() -> void:
	hp = health
	wear(model)

func wear(m: PackedScene) -> void:
	if body: body.queue_free()
	body = m.instantiate()
	add_child(body)
	ap = body.find_children("*", "AnimationPlayer", true, false)[0] if body.find_children("*", "AnimationPlayer", true, false).size() > 0 else null
	var info: Dictionary = StarterMoves.INFO.get(body.get_meta("model_id", m.resource_path.get_file().get_basename()), {})
	tall = maxf(float(info.get("height", 1.75)), 0.3)
	_gaits.clear()
	for g: String in GAITS:
		if has(g): _gaits.append([maxf(float(info.get("speed", {}).get(g, 0.0)), 0.3), g])
	_gaits.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	if not _gaits.is_empty():
		walk_speed = clampf(_gaits[0][0] * 1.2, 1.1, 2.2)
		run_speed = maxf(_gaits[-1][0], walk_speed * 1.9)
	for old in get_children():
		if old is CollisionShape3D: old.queue_free()
	var c := CollisionShape3D.new()
	var s := CapsuleShape3D.new()
	s.radius = clampf(tall * 0.155, 0.14, 0.28) if tall < 2.3 else clampf(tall * 0.17, 0.3, 0.7) # the ways in the places are made for 0.3
	s.height = maxf(minf(tall, 2.2), s.radius * 2.0)
	c.shape = s
	c.position.y = s.height * 0.5
	add_child(c)
	floor_snap_length = 0.4
	floor_max_angle = deg_to_rad(50)
	play("idle")

func has(clip: String) -> bool:
	return ap != null and ap.has_animation(clip)

## the first of these moves that this model has
func one_of(clips: Array) -> String:
	for c: String in clips:
		if has(c): return c
	return ""

func play(clip: String, fade := 0.2, speed := 1.0) -> void:
	if has(clip):
		if ap.current_animation != clip: ap.play(clip, fade)
		ap.speed_scale = speed

## Once from the start, nothing else moves the body meanwhile. Tells how long it takes.
func once(clips: Array, speed := 1.0, share := 1.0) -> float:
	var c := one_of(clips)
	if c == "": return 0.0
	ap.stop(true)
	ap.play(c, 0.1)
	ap.speed_scale = speed
	_busy = ap.get_animation(c).length / speed * share
	return _busy

## The walk or run that fits this speed, played so that the feet stay where they land.
func gait(speed: float) -> void:
	if _busy > 0.0: return
	if speed < 0.15 or _gaits.is_empty():
		play("idle", 0.25)
		return
	var best: Array = _gaits[0]
	for g: Array in _gaits:
		if absf(log(speed / g[0])) < absf(log(speed / best[0])): best = g
	play(best[1], 0.2, clampf(speed / best[0], 0.5, 2.2))

func alive() -> bool:
	return hp > 0.0

func hurt(n: float, from: Vector3) -> void:
	if not alive(): return
	hp -= n
	play_sfx("hit_impact", -5.0, randf_range(0.92, 1.08))
	show_effect("hit_star", global_position + Vector3.UP * tall * 0.65)
	velocity += (global_position - from).slide(Vector3.UP).normalized() * 2.5
	if hp > 0.0:
		once(["hit", "knockback"], 1.3)
	else:
		once(["death"])
		_busy = INF
		collision_layer = 0
		collision_mask = 1
		died.emit(self)

func play_sfx(sfx_name: String, vol_db := -6.0, pitch := 1.0) -> void:
	var p := "res://model_library/shared/sfx/%s.wav" % sfx_name
	if not ResourceLoader.exists(p): return
	var stream := load(p) as AudioStream
	if stream == null: return
	var asp := AudioStreamPlayer.new()
	asp.stream = stream
	asp.volume_db = vol_db
	asp.pitch_scale = pitch
	add_child(asp)
	asp.finished.connect(asp.queue_free)
	asp.play()

func show_effect(what: String, at: Vector3, size := 1.0) -> void:
	if ResourceLoader.exists(LibraryEffect.ROOT + what + ".scn"): LibraryEffect.at(get_tree().current_scene, what, at, size)

func face(dir: Vector3, delta: float, quick := 10.0) -> void:
	if dir.length() > 0.01: body.rotation.y = lerp_angle(body.rotation.y, atan2(dir.x, dir.z), 1.0 - exp(-quick * delta))

func fall(delta: float) -> void:
	_busy -= delta
	if not is_on_floor(): velocity.y -= 19.0 * delta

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
