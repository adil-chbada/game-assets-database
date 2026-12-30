extends Node3D
## An effect: fire, smoke, an explosion, a hit. Every one works on a computer, a phone and in a browser.
## `Effect.at(self, "explosion", where)` shows it once and cleans up after itself;
## or put the scene in your map: the ones that burn go on, the ones that burst wait for play().
class_name LibraryEffect

const ROOT := "res://model_library/kits/effects/pieces/"

## it goes on until you say stop()
@export var lasts := true
@export var seconds := 1.0
## bursts by itself when it enters the scene
@export var at_once := true

static func at(where: Node, what: String, spot: Vector3, size: float = 1.0) -> LibraryEffect:
	var e: LibraryEffect = (load(ROOT + what + ".scn") as PackedScene).instantiate()
	where.add_child(e)
	e.global_position = spot
	e.scale = Vector3.ONE * size
	if not e.lasts:
		e.get_tree().create_timer(e.seconds + 0.2).timeout.connect(e.queue_free)
	return e

func _ready() -> void:
	if not lasts:
		if at_once: play()
		else: stop()

func play() -> void:
	for p: CPUParticles3D in find_children("*", "CPUParticles3D", true, false):
		p.restart()
		p.emitting = true
	for l: OmniLight3D in find_children("*", "OmniLight3D", true, false):
		if not lasts:
			var top: float = l.get_meta("top", 3.0)
			l.light_energy = top
			create_tween().tween_property(l, "light_energy", 0.0, minf(seconds, 0.45))

func stop() -> void:
	for p: CPUParticles3D in find_children("*", "CPUParticles3D", true, false):
		p.emitting = false
	for l: OmniLight3D in find_children("*", "OmniLight3D", true, false):
		l.light_energy = 0.0
