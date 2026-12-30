extends StarterGame
class_name StarterSurvivalGame
## Survival starter: manage hunger/energy while fighting escalating waves and foraging pickups.

@export var hunger_rate := 1.8
var energy := 100.0

func _ready() -> void:
	waves = 3
	super()

func _process(d: float) -> void:
	if hero.alive() and not _done and not get_tree().paused:
		energy = maxf(0.0, energy - hunger_rate * d)
		if energy <= 0.0:
			hero.hurt(6.0 * d, hero.global_position)
	super(d)
	if _words and hero.alive() and not _done:
		_words.text += "    Energy %d%%" % int(energy)

func _tell() -> void:
	energy = minf(100.0, energy + 18.0)
	super()
