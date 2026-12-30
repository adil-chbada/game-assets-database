extends StarterGame
class_name StarterStealthGame
## Stealth starter: avoid sweeping security cameras & patrolling enemies while collecting objectives.

var alert := 0.0
var _cams: Array[Node3D] = []

func _ready() -> void:
	super()
	var cam_path := "res://model_library/kits/interactive/pieces/security_camera.scn"
	if ResourceLoader.exists(cam_path) and _place and _place.has_method("spots"):
		var cam_ps := load(cam_path) as PackedScene
		for i in mini(3, _place.spots("enemy").size()):
			var c := cam_ps.instantiate() as Node3D
			c.position = _place.transform * _place.spots("enemy")[i].position + Vector3(0, 2.4, 0)
			add_child(c)
			_cams.append(c)

func _process(d: float) -> void:
	if hero.alive() and not _done and not get_tree().paused:
		var seen := false
		for c in _cams:
			var to := hero.global_position - c.global_position
			if to.length() < 9.5 and (-c.global_basis.z).dot(to.normalized()) > 0.55:
				seen = true
		alert = clampf(alert + (38.0 if seen else -16.0) * d, 0.0, 100.0)
		if alert >= 100.0:
			hero.hurt(25.0 * d, hero.global_position)
	super(d)
	if _words and hero.alive() and not _done:
		_words.text += "    Alert %d%%" % int(alert)
