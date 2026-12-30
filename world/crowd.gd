class_name CrowdView
extends Stage
## Puts many copies of one model on the map and shows what they cost, live.

signal progress(text: String)

var id: String
var version := 1
var count := 0
var moving := true
var shadows := true
var busy := false
var stop := false
var _list: Array[Actor] = []
var _step := 1.2

static func open(model_id: String, theme: Dictionary) -> CrowdView:
	var c := CrowdView.new()
	c.id = model_id
	var a := Actor.make(model_id)
	var b := a.box()
	a.free()
	c._step = clampf(maxf(b.size.x, b.size.z) * 1.1, 0.45, 9.0)
	c.prepare(theme, 70.0)
	c.focus = Vector3(0, b.size.y * 0.4, 0)
	c.pitch = -0.42
	c.snap()
	return c

func fill(n: int) -> void:
	n = clampi(n, 0, 5000)
	while _list.size() > n:
		_list.pop_back().free()
	while _list.size() < n:
		var a := Actor.make(id, version)
		if a == null:
			break
		add_child(a)
		var i := _list.size()
		a.position = _place(i)
		a.rotation.y = 0.35 * sin(i * 12.9898)
		_list.append(a)
		_dress(a, i)
	count = _list.size()
	var side := sqrt(maxf(count, 1.0)) * _step
	dist = maxf(3.2 * _step + 2.0, side * 1.35)
	pitch = -0.42

func _place(i: int) -> Vector3:
	# rings of a square, so the crowd grows around the middle
	var k := int(ceil((sqrt(i + 1.0) - 1.0) * 0.5))
	if k == 0:
		return Vector3.ZERO
	var s := 2 * k
	var r := i - (2 * k - 1) * (2 * k - 1)
	var side := r / s
	var o := r % s
	var p := [Vector2(k, -k + 1 + o), Vector2(k - 1 - o, k), Vector2(-k, k - 1 - o), Vector2(-k + 1 + o, -k)][side] as Vector2
	return Vector3(p.x, 0, p.y) * _step

func _dress(a: Actor, i: int) -> void:
	if a.ap:
		if moving:
			a.ap.active = true
			var c := "walk" if a.has("walk") else "idle"
			a.play(c, 0.0)
			a.ap.seek(fposmod(i * 0.618, 1.0) * a.ap.current_animation_length, true)
		else:
			a.ap.active = false
	for mi: GeometryInstance3D in a.body.find_children("*", "GeometryInstance3D", true, false):
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func refresh() -> void:
	for i in _list.size():
		_dress(_list[i], i)

func set_version(v: int) -> void:
	if v == version or (v == 0 and not Lib.has_original(id)):
		return
	version = v
	var n := count
	fill(0)
	fill(n)

func _cost(s: Dictionary) -> float:
	# with the screen's own rhythm off, the whole frame is the honest figure; a browser keeps it on
	if OS.has_feature("web"):
		return maxf(s.cpu, s.gpu)
	return s.frame

## Doubles the crowd until a frame takes longer than 60 a second allows, then closes in on the limit.
func find_limit() -> Dictionary:
	busy = true
	stop = false
	Meter.unlock()
	var limit := 1000.0 / 60.0
	var tri_each := maxf(Lib.version(id, version).tris, 1.0)
	var most := clampi(int(1.5e8 / tri_each), 8, 4096)
	fill(0)
	progress.emit("كنقيس المكان خاوي")
	var empty: Dictionary = await meter.sample(20, 60)
	var base := _cost(empty)
	var lo := 0
	var lo_t := base
	var hi := 0
	var hi_t := 0.0
	var n := 4
	var last := empty
	while not stop:
		progress.emit("كنجرب %d نسخة" % n)
		fill(n)
		last = await meter.sample(10, 50, 1200.0)
		var t := _cost(last)
		if t > limit or n >= most:
			hi = n
			hi_t = t
			break
		lo = n
		lo_t = t
		n = mini(n * 2, most)
	if stop:
		busy = false
		Meter.relock()
		return {}
	var fits := hi if hi_t <= limit else lo
	var capped := hi_t <= limit
	if not capped and base < limit:
		for k in 3:
			if hi - lo < 2 or stop:
				break
			var g := clampi(lo + int((hi - lo) * clampf((limit - lo_t) / maxf(hi_t - lo_t, 0.001), 0.1, 0.9)), lo + 1, hi - 1)
			progress.emit("كنجرب %d نسخة" % g)
			fill(g)
			last = await meter.sample(10, 50, 1200.0)
			if _cost(last) > limit:
				hi = g
				hi_t = _cost(last)
			else:
				lo = g
				lo_t = _cost(last)
		fits = lo
	# where the copies are a small part of the frame, more of them are needed before the figure means something
	while not stop and hi_t - base < maxf(base * 0.6, 2.0) and hi_t < 400.0 and hi < most:
		hi = mini(maxi(hi * 2, 16), most)
		progress.emit("كنحسب كلفة نسخة وحدة بـ %d" % hi)
		fill(hi)
		last = await meter.sample(10, 30, 4000.0)
		hi_t = _cost(last)
	var each := (hi_t - base) / maxf(hi, 1.0)
	var out := {
		"fits_60": fits, "at_least": capped, "too_slow_empty": base >= limit,
		"each_us": snappedf(maxf(each, 0.0) * 1000.0, 0.1), "empty_ms": snappedf(base, 0.01),
		"cpu_ms": snappedf(last.cpu, 0.01), "gpu_ms": snappedf(last.gpu, 0.01), "last_count": count,
		"moving": moving, "shadows": shadows, "size": "%dx%d" % [get_window().size.x, get_window().size.y],
		"software": Lib.is_software(),
	}
	Lib.store_measure(id, version, out)
	Meter.relock()
	busy = false
	return out
