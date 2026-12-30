extends StarterGame
class_name StarterRpgGame
## RPG starter: gain XP & level up by defeating foes and opening interactive treasure chests.

var xp := 0
var level := 1

func _ready() -> void:
	waves = 2
	super()
	var chest_path := "res://model_library/kits/interactive/pieces/treasure_chest.scn"
	if ResourceLoader.exists(chest_path) and _place and _place.has_method("spots"):
		var chest_ps := load(chest_path) as PackedScene
		for s: Marker3D in _place.spots("item"):
			var ch := chest_ps.instantiate() as LibraryInteractive
			ch.position = _place.transform * s.position + Vector3(0.9, 0, 0)
			ch.auto_trigger = true
			ch.one_shot = true
			ch.triggered.connect(func(_on: bool) -> void: _gain_xp(45))
			add_child(ch)

func _gain_xp(amount: int) -> void:
	xp += amount
	while xp >= level * 100:
		xp -= level * 100
		level += 1
		hero.hp = minf(hero.hp + 30.0, hero.health)
		if "damage" in hero:
			hero.damage += 8.0
		if hero.has_method("play_sfx"):
			hero.play_sfx("pickup_coin", -4.0, 1.25)

func _process(d: float) -> void:
	super(d)
	if _words and hero.alive() and not _done:
		_words.text += "    Lv %d (XP %d/%d)" % [level, xp, level * 100]
