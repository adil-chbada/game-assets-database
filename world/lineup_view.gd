class_name LineupView
extends Stage
## Places 2 to 6 picked models side by side at true 1:1 metre scale for proportion & art-style comparison.

var ids: Array[String] = []
var actors: Array[Actor] = []
var playing := true

static func open(model_ids: Array, theme: Dictionary) -> LineupView:
	var lv := LineupView.new()
	for mid: Variant in model_ids:
		var s := String(mid)
		if Lib.models.has(s) and not Lib.is_set(s) and lv.ids.size() < 6:
			lv.ids.append(s)
	if lv.ids.size() < 2:
		for fallback: String in ["man_hoodie", "monster_yeti", "car_police"]:
			if Lib.models.has(fallback) and not fallback in lv.ids and lv.ids.size() < 3:
				lv.ids.append(fallback)
	lv._build(theme)
	return lv

func _build(theme: Dictionary) -> void:
	var widths: Array[float] = []
	var max_h := 1.8
	for id: String in ids:
		var a := Actor.make(id, 1)
		if a == null:
			continue
		actors.append(a)
		var b := a.box()
		widths.append(maxf(b.size.x, 0.7))
		max_h = maxf(max_h, b.size.y)
	var gap := 0.85
	var total_w := 0.0
	for w in widths:
		total_w += w
	total_w += gap * maxf(0, widths.size() - 1)
	var cur_x := -total_w * 0.5
	for i in actors.size():
		var a := actors[i]
		var w := widths[i]
		var cx := cur_x + w * 0.5
		cur_x += w + gap
		a.position.x = cx
		add_child(a)
		if a.ap:
			var c := "idle" if a.has("idle") else ("walk" if a.has("walk") else "")
			if c != "":
				a.play(c, 0.0)
		var l := Label3D.new()
		l.text = "%s\n%.2f m" % [Lib.display_name(a.id), float(a.data.height)]
		l.font = UiKit.bold()
		l.font_size = 48
		l.outline_size = 8
		l.pixel_size = clampf(max_h * 0.0014, 0.0028, 0.007)
		l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		l.position = Vector3(cx, float(a.data.height) + 0.35, 0)
		l.modulate = UiKit.TEXT
		add_child(l)
	# Background metre height wall grid behind the lineup
	var im := ImmediateMesh.new()
	im.surface_begin(Mesh.PRIMITIVE_LINES)
	var half_w := maxf(total_w * 0.65, 3.0)
	var top_m := ceilf(max_h + 0.5)
	var z_back := -maxf(max_h * 0.5, 1.8)
	for m in range(0, int(top_m) + 1):
		im.surface_add_vertex(Vector3(-half_w, float(m), z_back))
		im.surface_add_vertex(Vector3(half_w, float(m), z_back))
	for x in range(int(-half_w), int(half_w) + 1):
		im.surface_add_vertex(Vector3(float(x), 0.0, z_back))
		im.surface_add_vertex(Vector3(float(x), top_m, z_back))
	im.surface_end()
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(0.55, 0.72, 0.92, 0.4)
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var grid := MeshInstance3D.new()
	grid.mesh = im
	grid.material_override = mat
	grid.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(grid)

	focus = Vector3(0, max_h * 0.48, 0)
	dist = maxf(max_h * 2.1, total_w * 1.15 + 2.0)
	yaw = 0.0
	pitch = -0.14
	prepare(theme, dist)
	snap()

func toggle_play() -> void:
	playing = not playing
	for a in actors:
		if a.ap:
			a.ap.active = playing
