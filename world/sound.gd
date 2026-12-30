class_name Sound
extends Node
## What you hear: the air of each planet, your steps, and small signs from the interface. All made for this project.

var _air: Array[AudioStreamPlayer] = []
var _one := {}
var _steps := {"grass": [], "stone": [], "snow": [], "sand": []}
var _step: AudioStreamPlayer
var _engine: AudioStreamPlayer
var _n := 0

func _ready() -> void:
	_step = AudioStreamPlayer.new()
	_step.max_polyphony = 4
	add_child(_step)
	for kind: String in ["grass", "stone", "snow", "sand"]:
		for i in 4:
			var p := "res://sounds/step_%s_%d.wav" % [kind, i]
			if ResourceLoader.exists(p):
				var s := load(p)
				if s:
					_steps[kind].append(s)
	if ResourceLoader.exists("res://sounds/car_engine.wav"):
		var es: AudioStreamWAV = load("res://sounds/car_engine.wav")
		if es:
			es.loop_mode = AudioStreamWAV.LOOP_FORWARD
			es.loop_end = int(es.get_length() * es.mix_rate)
			_engine = AudioStreamPlayer.new()
			_engine.stream = es
			_engine.volume_db = -26.0
			add_child(_engine)
	for k: String in ["tap", "pick", "unpick", "land", "fly"]:
		var p := AudioStreamPlayer.new()
		p.stream = load("res://sounds/%s.wav" % k)
		p.volume_db = {"tap": -16.0, "pick": -9.0, "unpick": -11.0, "land": -12.0, "fly": -8.0}[k]
		add_child(p)
		_one[k] = p

func play(k: String) -> void:
	if _one.has(k):
		(_one[k] as AudioStreamPlayer).play()

## The list holds [name, loudness in dB]; what played before fades away.
func air(list: Array) -> void:
	for p in _air:
		var t := create_tween()
		t.tween_property(p, "volume_db", -50.0, 0.8)
		t.tween_callback(p.queue_free)
	_air.clear()
	for a: Array in list:
		var path := "res://sounds/%s.wav" % a[0]
		if not ResourceLoader.exists(path):
			continue
		var p := AudioStreamPlayer.new()
		var s: AudioStreamWAV = load(path)
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_end = int(s.get_length() * s.mix_rate)
		p.stream = s
		p.volume_db = -50.0
		add_child(p)
		p.play(randf() * 5.0)
		create_tween().tween_property(p, "volume_db", float(a[1]), 1.5)
		_air.append(p)

func step(hard: bool, speed: float, heavy: float, surface := "") -> void:
	var key := "stone" if hard else (surface if surface != "" and not _steps.get(surface, []).is_empty() else "grass")
	var bank: Array = _steps.get(key, _steps["grass"])
	if bank.is_empty():
		return
	_n = (_n + 1 + randi() % 2) % bank.size()
	_step.stream = bank[_n]
	_step.pitch_scale = randf_range(0.92, 1.08) / clampf(sqrt(heavy), 0.8, 1.7)
	_step.volume_db = lerpf(-19.0, -9.0, clampf(speed / 5.0, 0.0, 1.0))
	_step.play()

func engine(on: bool, speed: float = 0.0) -> void:
	if _engine == null:
		return
	if not on:
		if _engine.playing:
			_engine.stop()
		return
	if not _engine.playing:
		_engine.play()
	_engine.pitch_scale = clampf(0.85 + absf(speed) * 0.055, 0.85, 2.2)
	_engine.volume_db = lerpf(-22.0, -11.0, clampf(absf(speed) / 18.0, 0.0, 1.0))

static func mute(on: bool) -> void:
	AudioServer.set_bus_mute(0, on)
