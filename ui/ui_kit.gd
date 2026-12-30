class_name UiKit
extends RefCounted
## Fonts, colours and small building blocks of the interface. Arabic first, right to left.

const INK := Color("#0d1522")
const PANEL := Color(0.050, 0.078, 0.125, 0.90)
const LINE := Color(1, 1, 1, 0.10)
const TEXT := Color("#f2f4f8")
const SOFT := Color("#a9b4c6")
const GOOD := Color("#6fdc97")
const WARN := Color("#f3b75b")
const BAD := Color("#ff7d6b")

static var accent := Color("#e8b45a")
static var _regular: FontFile
static var _bold: FontFile

static func regular() -> Font:
	if _regular == null:
		_regular = _font("400")
	return _regular

static func bold() -> Font:
	if _bold == null:
		_bold = _font("700")
	return _bold

static func _font(w: String) -> FontFile:
	var ar: FontFile = load("res://ui/cairo-arabic-%s-normal.woff2" % w)
	var la: FontFile = load("res://ui/cairo-latin-%s-normal.woff2" % w)
	var f: Array[Font] = [ar]
	la.fallbacks = f
	return la

static func theme() -> Theme:
	var t := Theme.new()
	t.default_font = regular()
	t.default_font_size = 15
	t.set_color("font_color", "Label", TEXT)
	t.set_constant("line_spacing", "Label", -4)
	for k: String in ["Button", "OptionButton"]:
		t.set_stylebox("normal", k, box(Color(1, 1, 1, 0.07), 8, 12, 5))
		t.set_stylebox("hover", k, box(Color(1, 1, 1, 0.15), 8, 12, 5))
		t.set_stylebox("pressed", k, box(Color(1, 1, 1, 0.22), 8, 12, 5))
		t.set_stylebox("disabled", k, box(Color(1, 1, 1, 0.03), 8, 12, 5))
		var f := box(Color(0, 0, 0, 0), 8, 12, 5)
		f.set_border_width_all(2)
		f.border_color = Color(1, 1, 1, 0.55)
		t.set_stylebox("focus", k, f)
		t.set_color("font_color", k, TEXT)
		t.set_color("font_hover_color", k, Color.WHITE)
		t.set_color("font_pressed_color", k, Color.WHITE)
		t.set_color("font_disabled_color", k, Color(1, 1, 1, 0.35))
	t.set_stylebox("slider", "HSlider", box(Color(1, 1, 1, 0.16), 3, 0, 3))
	t.set_stylebox("grabber_area", "HSlider", box(Color(1, 1, 1, 0.45), 3, 0, 3))
	t.set_stylebox("grabber_area_highlight", "HSlider", box(Color(1, 1, 1, 0.6), 3, 0, 3))
	t.set_stylebox("normal", "LineEdit", box(Color(1, 1, 1, 0.07), 8, 10, 5))
	t.set_stylebox("focus", "LineEdit", box(Color(1, 1, 1, 0.14), 8, 10, 5))
	t.set_stylebox("panel", "PopupMenu", box(INK, 8, 6, 6))
	t.set_stylebox("panel", "PanelContainer", box(PANEL, 14, 18, 14))
	var sb := box(Color(1, 1, 1, 0.05), 3, 0, 0)
	sb.content_margin_left = 3
	sb.content_margin_right = 3
	t.set_stylebox("scroll", "VScrollBar", sb)
	t.set_stylebox("grabber", "VScrollBar", box(Color(1, 1, 1, 0.25), 3, 0, 0))
	t.set_stylebox("grabber_highlight", "VScrollBar", box(Color(1, 1, 1, 0.4), 3, 0, 0))
	return t

static func box(c: Color, r: int, mx: int, my: int) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = c
	s.set_corner_radius_all(r)
	s.content_margin_left = mx
	s.content_margin_right = mx
	s.content_margin_top = my
	s.content_margin_bottom = my
	return s

static func label(text: String, size: int = 15, color: Color = TEXT, heavy: bool = false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	if heavy:
		l.add_theme_font_override("font", bold())
	return l

static func wrap(text: String, size: int = 14, color: Color = SOFT) -> Label:
	var l := label(text, size, color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l

static func button(text: String, call: Callable, strong: bool = false) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(call)
	if strong:
		for k: String in ["normal", "hover", "pressed"]:
			var c := accent if k == "normal" else accent.lightened(0.15)
			b.add_theme_stylebox_override(k, box(c, 8, 14, 6))
		for k: String in ["font_color", "font_hover_color", "font_pressed_color"]:
			b.add_theme_color_override(k, INK)
		b.add_theme_font_override("font", bold())
	return b

static func row(gap: int = 8) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", gap)
	return h

static func column(gap: int = 6) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", gap)
	return v

static func rule() -> ColorRect:
	var c := ColorRect.new()
	c.color = LINE
	c.custom_minimum_size.y = 1
	return c

static func space(h: int) -> Control:
	var c := Control.new()
	c.custom_minimum_size.y = h
	return c

## A name on one side, its figure on the other.
static func figure(key: String, value: String, color: Color = TEXT) -> HBoxContainer:
	var h := row(10)
	var k := label(key, 14, SOFT)
	k.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(k)
	var v := label(value, 14, color, true)
	v.name = "Value"
	h.add_child(v)
	return h

## Keeps a figure with Latin letters in one piece inside an Arabic line.
static func ltr(s: String) -> String:
	return "\u2066" + s + "\u2069"
