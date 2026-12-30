extends StarterGame
class_name StarterTowerDefenseGame
## Tower Defense starter: press E near your hero to place auto-firing turrets (cost 30 gold) against incoming waves.

var gold := 90
var _turrets: Array[Node3D] = []
var _fire_t := 0.0

func _ready() -> void:
	waves = 3
	super()

func _unhandled_input(e: InputEvent) -> void:
	super(e)
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_E and gold >= 30 and hero.alive():
		_place_turret()

func _place_turret() -> void:
	gold -= 30
	var t := Node3D.new()
	var tp := "res://model_library/kits/turrets/pieces/cannon_1.scn"
	if ResourceLoader.exists(tp):
		t.add_child((load(tp) as PackedScene).instantiate())
	else:
		var mi := MeshInstance3D.new()
		mi.mesh = CylinderMesh.new()
		t.add_child(mi)
	t.position = hero.global_position + Vector3(0, 0.05, 0)
	add_child(t)
	_turrets.append(t)
	if hero.has_method("play_sfx"):
		hero.play_sfx("door_open", -6.0, 1.2)

func _process(d: float) -> void:
	super(d)
	if not get_tree().paused and not _done:
		_fire_t -= d
		if _fire_t <= 0.0:
			_fire_t = 0.85
			for t in _turrets:
				var best: StarterBody = null
				var best_d := 12.0
				for f in get_tree().get_nodes_in_group("foes"):
					if f is StarterBody and f.alive():
						var dist := t.global_position.distance_to(f.global_position)
						if dist < best_d:
							best_d = dist
							best = f
				if best:
					t.look_at(Vector3(best.global_position.x, t.global_position.y, best.global_position.z), Vector3.UP)
					best.hurt(24.0, t.global_position)
					hero.show_effect("muzzle_flash", t.global_position + Vector3.UP * 1.1, 0.5)
					if not best.alive():
						gold += 15
	if _words and hero.alive() and not _done:
		_words.text += "    Gold %d (Press E: Build Turret -30g)" % gold
