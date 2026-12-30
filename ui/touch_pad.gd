class_name TouchPad
extends Control
## The stick that appears under your thumb on a phone or tablet, and a jump button.

signal jump

var value := Vector2.ZERO
var _id := -1
var _from := Vector2.ZERO
var _at := Vector2.ZERO
const R := 62.0

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var b := UiKit.button("نقز", func() -> void: jump.emit())
	b.custom_minimum_size = Vector2(72, 72)
	b.add_theme_stylebox_override("normal", UiKit.box(Color(UiKit.INK, 0.6), 36, 6, 6))
	b.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	b.position = Vector2(size.x - 100, size.y * 0.62)
	b.name = "Jump"
	add_child(b)
	resized.connect(func() -> void: b.position = Vector2(size.x - 100, size.y * 0.62))

## Takes the finger if it started on the left; says whether it did.
func finger(e: InputEvent) -> bool:
	if e is InputEventScreenTouch:
		if e.pressed and _id < 0 and e.position.x < size.x * 0.42 and e.position.y > size.y * 0.3:
			_id = e.index
			_from = e.position
			_at = _from
			queue_redraw()
			return true
		if not e.pressed and e.index == _id:
			_id = -1
			value = Vector2.ZERO
			queue_redraw()
			return true
	elif e is InputEventScreenDrag and e.index == _id:
		_at = e.position
		var v := (_at - _from) / R
		if v.length() > 1.25:
			_from = _at - v.normalized() * R * 1.25
		value = v.limit_length(1.0)
		if value.length() < 0.15:
			value = Vector2.ZERO
		queue_redraw()
		return true
	return false

func _draw() -> void:
	if _id < 0:
		return
	draw_arc(_from, R, 0, TAU, 48, Color(1, 1, 1, 0.45), 2.0, true)
	draw_circle(_from + (_at - _from).limit_length(R), 24.0, Color(1, 1, 1, 0.55))
