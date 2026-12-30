class_name Actor
extends Node3D
## One model standing in the world. Knows its clips by their common names, so people and animals are driven the same way.

const GAITS := ["walk", "trot", "walk_fast", "run", "sprint", "swim", "fly"]
const HAIR := [Color(1, 1, 1), Color("#1d1714"), Color("#b98f55"), Color("#8f4422"), Color("#b4b4b8"), Color("#3f6fb5")]
const HAIR_AR := ["الأصلي", "كحل", "زعر", "حمر", "شايب", "زرق"]

var id: String
var version := 1
var data: Dictionary
var body: Node3D
var ap: AnimationPlayer
var clip := ""
var _gaits: Array = []
var _gait := -1
var tall := 1.0

static func make(model_id: String, v: int = 1) -> Actor:
	var n := Board.make(model_id) if Lib.is_set(model_id) else Lib.spawn(model_id, v)
	return _wrap(model_id, v, n)

static func make_at(model_id: String, ver_idx: int) -> Actor:
	var n := Board.make(model_id) if Lib.is_set(model_id) else Lib.spawn_at(model_id, ver_idx)
	return _wrap(model_id, ver_idx, n)

static func _wrap(model_id: String, v: int, n: Node3D) -> Actor:
	if n == null:
		return null
	var a := Actor.new()
	a.id = model_id
	a.version = v
	a.data = Lib.models[model_id]
	a.body = n
	a.add_child(n)
	if v != 0 or a.data.get("group", "") != "hands":
		n.position.y += a.data.get("floats", 0.0) # fish and birds: in the library their middle is at zero, here they hang in the air
	a.ap = Lib.anim_of(n)
	if a.ap:
		a.ap.autoplay = ""
		for g: String in GAITS:
			if a.ap.has_animation(g):
				var s: float = a.data.clips.get(g, {}).get("speed", 0.0)
				a._gaits.append([s if s > 0.05 else [1.2, 2.2, 1.8, 3.6, 5.5, 1.8, 4.0][GAITS.find(g)], g])
		a._gaits.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
		a.play("idle", 0.0)
	return a

func has(c: String) -> bool:
	return ap != null and ap.has_animation(c)

func play(c: String, fade: float = 0.2, speed: float = 1.0) -> bool:
	if not has(c):
		return false
	if clip != c or not ap.is_playing():
		ap.play(c, fade)
	clip = c
	ap.speed_scale = speed
	return true

func top_speed() -> float:
	return 0.0 if _gaits.is_empty() else _gaits[-1][0] * tall

func walk_speed() -> float:
	return 1.4 if _gaits.is_empty() else _gaits[0][0] * tall

## The gait whose own speed is nearest, played a little faster or slower so the feet stay where they land.
func move(speed: float) -> void:
	speed /= tall
	if _gaits.is_empty() or speed < 0.12:
		_gait = -1
		play("idle", 0.25)
		return
	var best := 0
	var gap := INF
	for i in _gaits.size():
		var g := absf(log(speed / _gaits[i][0]))
		if i == _gait:
			g -= 0.12
		if g < gap:
			gap = g
			best = i
	_gait = best
	play(_gaits[best][1], 0.25, clampf(speed / _gaits[best][0], 0.5, 1.7))

## Counts the feet that came down since the last call, from where the walk stands in its loop.
func steps() -> int:
	if _gait < 0 or ap == null or ap.current_animation == "":
		_beat = -1
		return 0
	var per := 4 if data.kind == "animals" and data.name_en.to_lower().find("chicken") < 0 and data.name_en.to_lower().find("rooster") < 0 else 2
	var b := int(ap.current_animation_position / maxf(ap.current_animation_length, 0.01) * per)
	var hit := int(b != _beat and _beat >= 0)
	_beat = b
	return hit

var _beat := -1

# ---- faces that can move blink by themselves

var _eyes: Array = []
var _next_blink := 2.0

func _ready() -> void:
	for mi: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		var i := mi.find_blend_shape_by_name("blink")
		if i >= 0:
			_eyes.append([mi, i])
	set_process(not _eyes.is_empty())
	_next_blink = randf_range(0.5, 4.0)

func _process(delta: float) -> void:
	_next_blink -= delta
	var k := 0.0
	if _next_blink < 0.0:
		k = sin(clampf(-_next_blink / 0.16, 0.0, 1.0) * PI)
		if _next_blink < -0.16:
			_next_blink = randf_range(1.6, 5.0)
	for e: Array in _eyes:
		e[0].set_blend_shape_value(e[1], k)

func hold(on: bool) -> void:
	if ap:
		ap.active = not on

# ---- looks: only what the model really allows

const Look := preload("res://model_library/shared/look.gd")

func can_shape() -> bool:
	return version == 1 and data.kind in ["people", "creatures"] and Look.fits(body)

func has_hair() -> bool:
	return version == 1 and data.get("hair", true) and Look.has_hair(body)

func pieces() -> Array:
	return Look.pieces_of(body) if version == 1 and data.style == "cartoon" and data.kind in ["people", "creatures"] else []

func can_wear() -> bool:
	return version == 1 and data.kind in ["people", "creatures"] and Look.can_wear(body)

func can_hold() -> bool:
	return version == 1 and data.kind in ["people", "creatures"] and Look.can_hold(body)

func can_change() -> bool:
	return can_shape() or has_hair() or not pieces().is_empty() or can_wear() or can_hold()

func wear(l: Dictionary) -> void:
	tall = l.get("height", 1.0)
	Look.apply(body, l)

func box() -> AABB:
	var b := AABB()
	var first := true
	for mi: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		var t := mi.transform
		var p := mi.get_parent()
		while p != body and p is Node3D:
			t = (p as Node3D).transform * t
			p = p.get_parent()
		var x := t * mi.get_aabb()
		b = x if first else b.merge(x)
		first = false
	return b
