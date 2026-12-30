extends Node3D
class_name StarterGame
## Puts the hero, the foes and the things to find on the spots of the place, counts, and starts again when it is over.

@export var foe: PackedScene
@export var foes := 5
@export var waves := 1
## something to pick up: a coin, a key, a box of medicine
@export var item: PackedScene
## the colour of the ground around the place
@export var around := Color("#6f6a5c")
var hero: CharacterBody3D # a StarterHero, or a StarterCar
var _words: Label
var _hp_bar: ProgressBar
var _pause_panel: PanelContainer
var _found := 0
var _items := 0
var _left := 0
var _wave := 1
var _place: Node3D
var _enemy_spots: Array = []

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	hero = $Hero
	var place := $Place
	_place = place
	var start: Array = place.spots("start") if place.has_method("spots") else []
	hero.position = place.transform * start[0].position + Vector3.UP * 0.15 if start else Vector3.UP
	if start: hero.look_to(place.rotation.y + start[0].rotation.y + PI)
	if hero.view == StarterHero.View.TOP and place.has_method("show_roof"): place.show_roof(false)
	_ground_around(place)
	hero.died.connect(func(_w: Node) -> void: _over("You fell"))
	await get_tree().physics_frame # the ways to walk are ready now
	await get_tree().physics_frame
	_enemy_spots = place.spots("enemy") if place.has_method("spots") else []
	_spawn_wave()
	for s: Marker3D in place.spots("item") if item and place.has_method("spots") else []:
		_put_item(place.transform * s.position)
	if item: # the same things lying in the place already count too
		for n: Node in place.find_children(item.resource_path.get_file().get_basename() + "_*", "Node3D", true, false):
			if not n.get_parent() is Area3D and n.scene_file_path == item.resource_path:
				_put_item((n as Node3D).global_position - Vector3.UP * 0.5)
				n.queue_free()
	_build_hud()
	_tell()

func _spawn_wave() -> void:
	var count := foes + (_wave - 1) * 2
	for i in count if foe and not _enemy_spots.is_empty() else 0:
		var f := StarterFoe.new()
		f.model = foe
		f.hero = hero
		f.position = _place.transform * _enemy_spots[i % _enemy_spots.size()].position + Vector3(i / _enemy_spots.size() * 1.3, 0.15, 0)
		add_child(f)
		f.died.connect(func(_w: Node) -> void:
			_left -= 1
			if _left <= 0 and _wave < waves and hero.alive():
				_wave += 1
				_spawn_wave()
			_tell())
		_left += 1

func _build_hud() -> void:
	var layer := CanvasLayer.new()
	var box := VBoxContainer.new()
	box.position = Vector2(24, 18)
	_hp_bar = ProgressBar.new()
	_hp_bar.custom_minimum_size = Vector2(240, 18)
	_hp_bar.max_value = hero.health
	_hp_bar.value = hero.hp
	_hp_bar.show_percentage = false
	box.add_child(_hp_bar)
	_words = Label.new()
	_words.add_theme_font_size_override("font_size", 22)
	_words.add_theme_constant_override("outline_size", 6)
	_words.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.75))
	box.add_child(_words)
	layer.add_child(box)

	_pause_panel = PanelContainer.new()
	_pause_panel.visible = false
	_pause_panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	var pv := VBoxContainer.new()
	pv.add_theme_constant_override("separation", 10)
	var pt := Label.new()
	pt.text = "Paused"
	pt.add_theme_font_size_override("font_size", 26)
	pt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pv.add_child(pt)
	var b_res := Button.new()
	b_res.text = "Resume (P)"
	b_res.pressed.connect(_toggle_pause)
	pv.add_child(b_res)
	var b_rst := Button.new()
	b_rst.text = "Restart"
	b_rst.pressed.connect(func() -> void:
		get_tree().paused = false
		get_tree().reload_current_scene())
	pv.add_child(b_rst)
	var b_q := Button.new()
	b_q.text = "Quit"
	b_q.pressed.connect(func() -> void: get_tree().quit())
	pv.add_child(b_q)
	_pause_panel.add_child(pv)
	layer.add_child(_pause_panel)
	add_child(layer)

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_P and not _done:
		_toggle_pause()

func _toggle_pause() -> void:
	get_tree().paused = not get_tree().paused
	if _pause_panel: _pause_panel.visible = get_tree().paused
	if get_tree().paused: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

## A plain ground around the place, so that nobody drops off its edge. Not where falling is part of the game.
func _ground_around(place: Node3D) -> void:
	var low: float = place.get_meta("low", -9.0)
	if low < -5.0 or hero.view == StarterHero.View.SIDE: return
	var body := StaticBody3D.new()
	var c := CollisionShape3D.new()
	c.shape = WorldBoundaryShape3D.new()
	body.add_child(c)
	var m := MeshInstance3D.new()
	m.mesh = PlaneMesh.new()
	(m.mesh as PlaneMesh).size = Vector2.ONE * 1200.0
	var paint := StandardMaterial3D.new()
	paint.albedo_color = around
	paint.roughness = 1.0
	m.material_override = paint
	body.add_child(m)
	body.position.y = place.position.y + low - 0.03
	add_child(body)

func _put_item(at: Vector3) -> void:
	_items += 1
	var a := Area3D.new()
	var c := CollisionShape3D.new()
	c.shape = SphereShape3D.new()
	c.shape.radius = 1.4
	a.add_child(c)
	var n: Node3D = item.instantiate()
	for b: CollisionObject3D in n.find_children("*", "CollisionObject3D", true, false): b.queue_free()
	var box := AABB()
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false): box = box.merge(m.transform * m.get_aabb())
	var turn := Node3D.new()
	turn.scale = Vector3.ONE * clampf(0.45 / maxf(box.get_longest_axis_size(), 0.01), 0.2, 6.0) # easy to see, whatever its size
	n.position = -box.get_center()
	turn.add_child(n)
	a.add_child(turn)
	a.position = at + Vector3.UP * 0.7
	add_child(a)
	turn.create_tween().set_loops().tween_property(turn, "rotation:y", TAU, 3.0).as_relative()
	a.body_entered.connect(func(b: Node3D) -> void:
		if b == hero and a.visible:
			a.visible = false
			_found += 1
			if hero.has_method("play_sfx"): hero.play_sfx("pickup_coin", -5.0)
			hero.show_effect("coin_pickup", a.global_position)
			a.queue_free()
			_tell())

func _tell() -> void:
	if _hp_bar: _hp_bar.value = maxf(hero.hp, 0.0)
	var w_txt := "    Wave %d/%d" % [_wave, waves] if waves > 1 else ""
	if _words: _words.text = "HP %d    Items %d/%d    Foes %d%s" % [maxf(hero.hp, 0.0), _found, _items, _left, w_txt]
	if _found + _left > 0 or _items > 0:
		if _items == _found and _left == 0 and _wave >= waves and hero.alive(): _over("Well done!")

func _process(_d: float) -> void:
	if _hp_bar: _hp_bar.value = maxf(hero.hp, 0.0)
	var w_txt := "    Wave %d/%d" % [_wave, waves] if waves > 1 else ""
	if _words and hero.alive() and not _done: _words.text = "HP %d    Items %d/%d    Foes %d%s" % [maxf(hero.hp, 0.0), _found, _items, _left, w_txt]
	if hero.position.y < -30.0: hero.hurt(1000.0, hero.position)

var _done := false
func _over(say: String) -> void:
	if _done: return
	_done = true
	get_tree().paused = false
	if _words: _words.text = say
	await get_tree().create_timer(4.0).timeout
	get_tree().reload_current_scene()
