class_name Graph
extends Control
## A small live line graph. One axis, at most two lines, and a mark for the 60 frames limit.

var title := ""
var unit := ""
var names: Array[String] = []
var colors: Array[Color] = []
var limit := 0.0
var limit_text := ""
var data: Array[PackedFloat32Array] = []
var whole := false
const KEEP := 180

func _init(t: String, u: String, n: Array[String], c: Array[Color]) -> void:
	title = t
	unit = u
	names = n
	colors = c
	for i in n.size():
		data.append(PackedFloat32Array())
	custom_minimum_size = Vector2(300, 92)
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func push(v: Array) -> void:
	for i in data.size():
		data[i].append(v[i])
		if data[i].size() > KEEP:
			data[i].remove_at(0)
	queue_redraw()

func _nice(m: float) -> float:
	var p := pow(10.0, floor(log(maxf(m, 0.001)) / log(10.0)))
	for k: float in [1.0, 2.0, 5.0, 10.0]:
		if m <= k * p:
			return k * p
	return m

func _fmt(v: float) -> String:
	if whole:
		return Lib.nice(v)
	return ("%.0f" if v >= 100.0 else "%.1f") % v

func _draw() -> void:
	var f := UiKit.regular()
	var b := UiKit.bold()
	var w := size.x
	var top := 24.0
	var h := size.y - top - 4.0
	draw_string(b, Vector2(0, 15), title, HORIZONTAL_ALIGNMENT_RIGHT, w, 13, UiKit.TEXT)
	var m := limit * 1.25
	for d in data:
		for v in d:
			m = maxf(m, v * 1.1)
	m = _nice(m)
	draw_line(Vector2(0, top + h), Vector2(w, top + h), Color(1, 1, 1, 0.18), 1.0)
	draw_string(f, Vector2(0, top + 10), _fmt(m) + " " + unit, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color(1, 1, 1, 0.45))
	if limit > 0.0 and limit < m:
		var y := top + h * (1.0 - limit / m)
		draw_dashed_line(Vector2(0, y), Vector2(w, y), Color(1, 1, 1, 0.45), 1.0, 5.0)
		draw_string(f, Vector2(0, y - 3), limit_text, HORIZONTAL_ALIGNMENT_RIGHT, w, 11, Color(1, 1, 1, 0.6))
	var x := 0.0
	for i in data.size():
		var d := data[i]
		if d.size() > 1:
			var pts := PackedVector2Array()
			pts.resize(d.size())
			for k in d.size():
				pts[k] = Vector2(w * (KEEP - d.size() + k) / float(KEEP - 1), top + h * (1.0 - clampf(d[k] / m, 0.0, 1.0)))
			draw_polyline(pts, colors[i], 2.0, true)
		if d.size() > 0:
			var s := UiKit.ltr(_fmt(d[-1]) + (" " + unit if unit != "" else ""))
			if names[i] != "":
				s = names[i] + " " + s
			draw_circle(Vector2(x + 4, 11), 3.5, colors[i])
			draw_string(b, Vector2(x + 12, 15), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, UiKit.TEXT)
			x += b.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x + 28
