class_name Minimap
extends PanelContainer
## Toggleable top-down radar for planets showing player, models, picked highlights, travel pad, and zone teleport shortcuts.

signal teleport(at: Vector3)

var planet: Planet
var player: Player
var _radar: Control
var _zones_box: HFlowContainer

func _init() -> void:
	custom_minimum_size = Vector2(216, 250)
	visible = false

func _ready() -> void:
	var v := UiKit.column(6)
	var head := UiKit.row(4)
	var lbl := UiKit.label(Lib.t("خريطة الكوكب", "Planet Map"), 13, UiKit.TEXT, true)
	lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(lbl)
	head.add_child(UiKit.label(UiKit.ltr("Tab"), 11, UiKit.SOFT))
	v.add_child(head)
	_radar = _Radar.new()
	_radar.custom_minimum_size = Vector2(180, 180)
	v.add_child(_radar)
	_zones_box = HFlowContainer.new()
	_zones_box.add_theme_constant_override("h_separation", 4)
	_zones_box.add_theme_constant_override("v_separation", 4)
	v.add_child(_zones_box)
	add_child(v)

func bind(p: Planet, pl: Player) -> void:
	planet = p
	player = pl
	(_radar as _Radar).planet = p
	(_radar as _Radar).player = pl
	for c in _zones_box.get_children():
		c.queue_free()
	if p == null or p.theme.has("place"):
		return
	# Zone teleport buttons
	var kind_pos := {}
	for r in p.roamers:
		var k: String = r.actor.data.kind
		if not kind_pos.has(k):
			kind_pos[k] = [Vector3.ZERO, 0]
		kind_pos[k][0] += r.home
		kind_pos[k][1] += 1
	var kmap := Lib.kind_map()
	for k: String in kind_pos:
		var avg: Vector3 = kind_pos[k][0] / float(kind_pos[k][1])
		var b := UiKit.button(String(kmap.get(k, k)), func() -> void: teleport.emit(avg))
		b.add_theme_font_size_override("font_size", 11)
		_zones_box.add_child(b)
	var pad_b := UiKit.button(Lib.t("المنصة", "Pad"), func() -> void: teleport.emit(p.pad))
	pad_b.add_theme_font_size_override("font_size", 11)
	_zones_box.add_child(pad_b)

func _process(_d: float) -> void:
	if visible and _radar:
		_radar.queue_redraw()


class _Radar extends Control:
	var planet: Planet
	var player: Player

	func _draw() -> void:
		var c := size * 0.5
		var rad := minf(size.x, size.y) * 0.48
		draw_circle(c, rad, Color(0.04, 0.07, 0.12, 0.92))
		draw_arc(c, rad, 0.0, TAU, 48, Color(1, 1, 1, 0.18), 1.5)
		draw_arc(c, rad * 0.5, 0.0, TAU, 36, Color(1, 1, 1, 0.07), 1.0)
		if planet == null or player == null:
			return
		var scale_r := rad / Planet.EDGE
		# Travel pad
		var pad_p := c + Vector2(planet.pad.x, planet.pad.z) * scale_r
		draw_circle(pad_p, 4.0, UiKit.accent)
		# Models
		for r in planet.roamers:
			var p2 := c + Vector2(r.global_position.x, r.global_position.z) * scale_r
			if p2.distance_to(c) > rad - 2.0:
				continue
			var col := UiKit.GOOD if Lib.is_picked(r.id) else Color(0.65, 0.80, 0.98, 0.8)
			draw_circle(p2, 3.0 if Lib.is_picked(r.id) else 2.0, col)
		# Player dot + direction
		var pl_p := c + Vector2(player.global_position.x, player.global_position.z) * scale_r
		var fwd := Vector2(sin(player.yaw + PI), cos(player.yaw + PI)) * 8.0
		draw_line(pl_p, pl_p + fwd, Color.WHITE, 2.0)
		draw_circle(pl_p, 3.8, Color("#ff7d6b"))
