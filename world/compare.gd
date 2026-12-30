class_name CompareView
extends Stage
## Multi-version model comparison: compare Current vs ANY older version (Original v0, Previous vN-1, etc.),
## or toggle 3-Way side-by-side (Original | Previous | Current) with synchronized animations.

var id: String
var against := 0 ## exact version index on the left (0..versions.size()-2)
var mid_idx := -1 ## optional middle version index when three_way is enabled
var three_way := false
var left: Actor
var mid: Actor
var right: Actor
var clip := ""
var playing := true
var speed := 1.0
var treadmill := false
var blend := 0.2
var sequence_on := false
var _seq: Array[String] = []
var _seq_i := 0
var _scroll := 0.0

static func open(model_id: String, theme: Dictionary, with: int = -2, show_three: bool = false) -> CompareView:
	var c := CompareView.new()
	c.id = model_id
	var vers: Array = Lib.models[model_id].versions
	var avail := Lib.available_older_versions(model_id)
	var target := with
	if target < 0:
		target = vers.size() + target
	if target < 0 or target >= vers.size() - 1 or not target in avail:
		target = avail[-1] if not avail.is_empty() else 0
	c.against = clampi(target, 0, maxf(0, vers.size() - 2))
	c.three_way = show_three and avail.size() >= 2
	if c.three_way:
		c.against = avail[0]
		c.mid_idx = avail[-1]
	c._set_up(theme)
	return c

func actors_list() -> Array:
	var out := []
	for a in [left, mid, right]:
		if a:
			out.append(a)
	return out

func _set_up(theme: Dictionary) -> void:
	var last_idx: int = Lib.models[id].versions.size() - 1
	right = Actor.make_at(id, last_idx)
	left = Actor.make_at(id, against) if Lib.has_version_at(id, against) and against < last_idx else null
	mid = Actor.make_at(id, mid_idx) if three_way and mid_idx >= 0 and mid_idx < last_idx and mid_idx != against and Lib.has_version_at(id, mid_idx) else null
	var b := right.box()
	var gap := maxf(b.size.x * 0.5 + 0.38, 0.68)
	if Lib.models[id].kind == "animals":
		gap = maxf(b.size.x * 0.5 + 0.72, b.size.z * 0.38)
	var h: float = maxf(b.size.y, 0.3)
	var slots: Array = []
	if mid != null and left != null:
		slots = [
			[left, -gap * 1.9, left_name(), Color.WHITE],
			[mid, 0.0, mid_name(), Color("#62c8f5")],
			[right, gap * 1.9, right_name(), UiKit.GOOD],
		]
	else:
		slots = [
			[left, -gap, left_name(), Color.WHITE],
			[right, gap, right_name(), UiKit.GOOD],
		]
	for s: Array in slots:
		var act_node: Actor = s[0]
		if act_node:
			add_child(act_node)
			act_node.position.x = s[1]
			var l := Label3D.new()
			l.text = String(s[2])
			l.font = UiKit.bold()
			l.font_size = 64
			l.outline_size = 0
			l.pixel_size = maxf(h, gap) * 0.0011
			l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			l.position = Vector3(s[1], h * 1.1 + 0.04, 0)
			l.modulate = s[3]
			add_child(l)
	focus = Vector3(0, h * 0.54, 0)
	var span_mult := 6.6 if mid != null else 4.6
	dist = maxf(h * 1.95, gap * span_mult)
	prepare(theme, dist)
	snap()
	clip = "walk" if right.has("walk") else ("idle" if right.has("idle") else "")
	set_clip(clip)

func left_name() -> String:
	return String(Lib.version_at(id, against).get("label", "v%d" % against))

func mid_name() -> String:
	return String(Lib.version_at(id, mid_idx).get("label", "v%d" % mid_idx)) if mid_idx >= 0 else ""

func right_name() -> String:
	return String(Lib.version_at(id, -1).get("label", Lib.t("ديالنا دابا", "Current")))

func set_clip(c: String, fade: float = 0.0) -> void:
	clip = c
	for a: Actor in actors_list():
		if a.has(c):
			a.play(c, fade)
			a.ap.seek(0.0, true)

func toggle_sequence() -> bool:
	sequence_on = not sequence_on
	_seq.clear()
	_seq_i = 0
	if sequence_on:
		for c: String in ["idle", "walk", "run", "attack", "hit", "death"]:
			if right and right.has(c):
				_seq.append(c)
		if _seq.size() < 2:
			sequence_on = false
			return false
		playing = true
		set_clip(_seq[0], blend)
	return sequence_on

func step_clip(n: int) -> void:
	sequence_on = false
	var all: Array = Lib.moves(id)
	if all.is_empty():
		return
	set_clip(all[(all.find(clip) + n + all.size()) % all.size()])

func pause() -> void:
	playing = not playing

func clip_length() -> float:
	if right and right.ap and clip != "" and right.ap.has_animation(clip):
		return maxf(right.ap.get_animation(clip).length, 0.01)
	return 0.0

func clip_pos() -> float:
	if right and right.ap and clip != "" and right.ap.current_animation == clip:
		return clampf(right.ap.current_animation_position, 0.0, clip_length())
	return 0.0

func scrub(t: float) -> void:
	playing = false
	for a: Actor in actors_list():
		if a.ap and a.has(clip):
			if a.ap.current_animation != clip:
				a.play(clip, 0.0)
			a.ap.seek(clampf(t, 0.0, maxf(a.ap.get_animation(clip).length - 0.001, 0.0)), true)

func _process(delta: float) -> void:
	super(delta)
	if clip == "":
		return
	# one clock moves all versions together, so they stay on the exact same frame
	for a: Actor in actors_list():
		if a.ap:
			a.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	if not playing:
		return
	if right.ap and not right.ap.is_playing():
		if sequence_on and _seq.size() > 1:
			_seq_i = (_seq_i + 1) % _seq.size()
			set_clip(_seq[_seq_i], blend)
		else:
			set_clip(clip)
	elif sequence_on and _seq.size() > 1 and right.ap and right.ap.get_animation(clip).loop_mode != Animation.LOOP_NONE and right.ap.current_animation_position >= clip_length() - 0.04:
		_seq_i = (_seq_i + 1) % _seq.size()
		set_clip(_seq[_seq_i], blend)
	if treadmill:
		var spd: float = float(Lib.models[id].clips.get(clip, {}).get("speed", 0.0))
		if spd > 0.01:
			_scroll = fposmod(_scroll + spd * speed * delta, 5.0)
			set_floor_scroll(_scroll)
	for a: Actor in actors_list():
		if a.ap and a.ap.is_playing():
			a.ap.advance(delta * speed)
	if show_skeleton:
		refresh_skeleton_xray(actors_list())
