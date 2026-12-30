class_name Hud
extends CanvasLayer
## Everything you read and press. Built in code so it stays one file.

signal act(what: String, arg: Variant)

var root: Control
var near := ""
var _card: PanelContainer
var _card_box: VBoxContainer
var _card_id := ""
var _open := false
var _bar: HFlowContainer
var _title: Label
var _sub: Label
var _toast: Label
var _toast_t := 0.0
var _shade: ColorRect
var _shade_text: Label
var _shade_btn: Button
var _panel: Control
var panel_name := ""
var _filters := {"style": "", "kind": "", "era": "", "picked": "", "tag": "", "sort": "default"}
const QUICK_TAGS := ["zombie", "horror", "rpg", "racing", "scifi", "drivable", "boss", "mobile_friendly", "cc0"]
const PACK_GENRES := [["zombie", "realistic", "زومبي واقعي", "Realistic Zombie"], ["rpg", "cartoon", "RPG كرتون", "Cartoon RPG"], ["racing", "realistic", "سباق واقعي", "Realistic Racing"], ["horror", "realistic", "رعب واقعي", "Realistic Horror"], ["space", "cartoon", "فضاء", "Space Sci-Fi"], ["pirate", "cartoon", "قراصنة", "Pirates"]]
var _tiles := {}
var _lib_foot: Label
var _lib_ex: Button
var _cmp_clip: OptionButton
var _cmp_scrub: HSlider
var _cmp_time: Label
var _scrub_busy := false
var _wear_list: Array = []
var _graphs: Array[Graph] = []
var _live: Dictionary = {}
var _result: VBoxContainer
var _busy: Label
var _names: Array = []
var _warm := 0
var pad: TouchPad
var minimap: Minimap
var _fps: Label
var _overlay: Control

func _ready() -> void:
	layer = 5
	root = Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.layout_direction = Control.LAYOUT_DIRECTION_LTR if Lib.is_en() else Control.LAYOUT_DIRECTION_RTL
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = UiKit.theme()
	add_child(root)
	var head := UiKit.column(-4)
	head.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	head.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	head.position = Vector2(0, 0)
	head.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_title = UiKit.label("", 26, UiKit.TEXT, true)
	_sub = UiKit.label("", 14, Color(1, 1, 1, 0.8))
	for l: Label in [_title, _sub]:
		l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.55))
		l.add_theme_constant_override("shadow_offset_y", 1)
		l.add_theme_constant_override("shadow_outline_size", 5)
		head.add_child(l)
	var hm := _margin(head, 24, 14)
	hm.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	root.add_child(hm)
	if DisplayServer.is_touchscreen_available():
		pad = TouchPad.new()
		pad.visible = false
		root.add_child(pad)
	_card = PanelContainer.new()
	_card.custom_minimum_size.x = 330
	_card.visible = false
	root.add_child(_card)
	var bm := MarginContainer.new()
	bm.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	bm.grow_vertical = Control.GROW_DIRECTION_BEGIN
	for s: String in ["left", "right"]:
		bm.add_theme_constant_override("margin_" + s, 24)
	bm.add_theme_constant_override("margin_bottom", 16)
	bm.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bar = HFlowContainer.new()
	_bar.alignment = FlowContainer.ALIGNMENT_CENTER
	_bar.add_theme_constant_override("h_separation", 6)
	_bar.add_theme_constant_override("v_separation", 6)
	_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bm.add_child(_bar)
	root.add_child(bm)
	_toast = UiKit.label("", 17, UiKit.TEXT, true)
	_toast.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_toast.position.y = 84
	_toast.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_toast.add_theme_stylebox_override("normal", UiKit.box(UiKit.PANEL, 10, 18, 8))
	_toast.visible = false
	_toast.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(_toast)
	_overlay = Control.new()
	_overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	_overlay.layout_direction = Control.LAYOUT_DIRECTION_LTR
	_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overlay.theme = root.theme
	add_child(_overlay)
	_fps = UiKit.label("", 14, UiKit.TEXT, true)
	_fps.add_theme_stylebox_override("normal", UiKit.box(UiKit.PANEL, 8, 10, 4))
	_fps.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overlay.add_child(_fps)
	minimap = Minimap.new()
	_overlay.add_child(minimap)
	_shade = ColorRect.new()
	_shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_shade.color = Color("#070c16")
	_shade_text = UiKit.label("", 22, UiKit.TEXT, true)
	_shade_text.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_shade_text.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_shade.add_child(_shade_text)
	add_child(_shade)
	_shade.theme = root.theme
	get_window().size_changed.connect(_fit)
	_fit()
	Lib.picks_changed.connect(func() -> void:
		_card_id = ""
		if panel_name == "library":
			_refresh_library_picks())

## Keeps the text readable on a phone: the interface never gets smaller than a set size on the glass.
func _fit() -> void:
	var w := get_window()
	var s := Vector2(w.size)
	var now := minf(s.x / 1280.0, s.y / 720.0)
	var want := maxf(now, 0.86 * DisplayServer.screen_get_scale() if DisplayServer.is_touchscreen_available() else 0.72)
	w.content_scale_factor = want / maxf(now, 0.01)
	_card_id = ""
	_place_corners.call_deferred()

func _place_corners() -> void:
	if _fps == null or minimap == null or _overlay == null:
		return
	_fps.reset_size()
	minimap.reset_size()
	var w := _overlay.size.x
	if Lib.is_en():
		_fps.position = Vector2(maxf(20.0, w - _fps.size.x - 20.0), 14.0)
		minimap.position = Vector2(maxf(20.0, w - minimap.size.x - 20.0), 56.0)
	else:
		_fps.position = Vector2(20.0, 14.0)
		minimap.position = Vector2(20.0, 56.0)

func _margin(c: Control, x: int, y: int) -> MarginContainer:
	var m := MarginContainer.new()
	for s: String in ["left", "right"]:
		m.add_theme_constant_override("margin_" + s, x)
	for s: String in ["top", "bottom"]:
		m.add_theme_constant_override("margin_" + s, y)
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	m.add_child(c)
	return m

func _process(delta: float) -> void:
	_fps.visible = Lib.settings.fps
	if _fps.visible:
		_fps.text = UiKit.ltr("%d fps  %.1f ms" % [Engine.get_frames_per_second(), 1000.0 / maxf(Engine.get_frames_per_second(), 1.0)])
		_place_corners()
	for p: Control in [_panel, _card]:
		if p and p.visible and p.size.y > p.get_combined_minimum_size().y + 1.0:
			p.reset_size()
			if p == _card:
				_place_card()
	if _toast_t > 0.0:
		_toast_t -= delta
		_toast.modulate.a = clampf(_toast_t * 2.5, 0.0, 1.0)
		_toast.visible = _toast_t > 0.0

func say(text: String, secs: float = 2.6) -> void:
	_toast.text = text
	_toast.visible = true
	_toast.modulate.a = 1.0
	_toast_t = secs
	_toast.reset_size()

func title(a: String, b: String) -> void:
	_title.text = a
	_sub.text = b

func apply_language() -> void:
	root.layout_direction = Control.LAYOUT_DIRECTION_LTR if Lib.is_en() else Control.LAYOUT_DIRECTION_RTL
	_card_id = ""
	_names = ["?"]
	_place_corners.call_deferred()

func shade(to: float, text: String, secs: float) -> void:
	if _shade_btn:
		_shade_btn.queue_free()
		_shade_btn = null
	_shade_text.text = text
	_shade.visible = true
	_shade.mouse_filter = Control.MOUSE_FILTER_STOP if to > 0.5 else Control.MOUSE_FILTER_IGNORE
	if secs > 0.0:
		var t := create_tween()
		t.tween_property(_shade, "modulate:a", to, secs)
		await t.finished
	_shade.modulate.a = to
	_shade.visible = to > 0.01

func shade_retry(text: String, on_retry: Callable) -> void:
	if _shade_btn:
		_shade_btn.queue_free()
	_shade_text.text = text
	_shade.visible = true
	_shade.modulate.a = 1.0
	_shade.mouse_filter = Control.MOUSE_FILTER_STOP
	_shade_btn = UiKit.button("عاود المحاولة", func() -> void:
		if _shade_btn:
			_shade_btn.queue_free()
			_shade_btn = null
		on_retry.call(), true)
	_shade_btn.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_shade_btn.position.y += 52
	_shade_btn.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_shade.add_child(_shade_btn)

func loading(k: float) -> void:
	_shade_text.text = _shade_text.text.get_slice("  ", 0) + "  %d%%" % int(k * 100)

# ---- the row of actions at the bottom

func actions(list: Array) -> void:
	var want := list.map(func(e: Array) -> String: return "%s|%s|%s" % [e[0], e[1], e[3] if e.size() > 3 else false])
	if want == _names:
		return
	_names = want
	for c in _bar.get_children():
		_bar.remove_child(c)
		c.queue_free()
	for e: Array in list:
		var what: String = e[2]
		var b := UiKit.button("", func() -> void: act.emit(what, null), e.size() > 3 and e[3])
		b.text = (e[1] as String) + ("   " + UiKit.ltr(e[0]) if e[0] != "" and (pad == null or e[1] == "") else "")
		if not (e.size() > 3 and e[3]):
			b.add_theme_stylebox_override("normal", UiKit.box(Color(UiKit.INK, 0.72), 8, 12, 5))
			b.add_theme_stylebox_override("hover", UiKit.box(Color(UiKit.INK, 0.92), 8, 12, 5))
		_bar.add_child(b)

# ---- the card of the model in front of you

func card(id: String, open: bool) -> void:
	if id == "" or panel_name != "":
		_card.visible = false
		_card_id = ""
		return
	if id == _card_id and open == _open:
		return
	_card_id = id
	_open = open
	_card.visible = true
	for c in _card.get_children():
		_card.remove_child(c)
		c.queue_free()
	var d: Dictionary = Lib.models[id]
	var v := UiKit.column(5)
	var top := UiKit.row()
	var t := UiKit.label(d.name_ar, 21, UiKit.TEXT, true)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	top.add_child(t)
	if Lib.is_picked(id):
		top.add_child(UiKit.label("معزول", 14, UiKit.GOOD, true))
	v.add_child(top)
	v.add_child(UiKit.label("%s، %s، %s" % [Lib.KIND_AR[d.kind], Lib.STYLE_AR[d.style], Lib.ERA_AR[d.era]], 13, UiKit.SOFT))
	v.add_child(UiKit.rule())
	var last: Dictionary = d.versions[-1]
	var vr: Dictionary = last.get("vram", {})
	v.add_child(UiKit.figure("المثلثات", UiKit.ltr(Lib.nice(last.tris))))
	v.add_child(UiKit.figure("الذاكرة VRAM", UiKit.ltr(Lib.mb(vr.get("total", 0)))))
	v.add_child(UiKit.figure("قد الملف", UiKit.ltr(Lib.mb(last.bytes))))
	var m := Lib.measured(id, 1)
	if m.is_empty():
		v.add_child(UiKit.figure("كلفة الفريم", "ما تقاساتش فهاد الجهاز", UiKit.SOFT))
	else:
		v.add_child(UiKit.figure("كلفة نسخة وحدة", UiKit.ltr(Lib.cost(m.each_us))))
		v.add_child(UiKit.figure("شحال قبل ما ننزلو على 60", ("كتر من " if m.at_least else "") + UiKit.ltr(str(int(m.fits_60)))))
	v.add_child(UiKit.figure("الرخصة", UiKit.ltr(d.licence), UiKit.GOOD if d.commercial else UiKit.BAD))
	if open:
		var sc := ScrollContainer.new()
		sc.custom_minimum_size = Vector2(320, minf(330.0, root.size.y - 450.0))
		sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
		var w := UiKit.column(4)
		w.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		w.add_child(UiKit.label("منين جا", 15, UiKit.accent, true))
		w.add_child(UiKit.wrap("%s، نهار %s" % [Lib.ORIGIN_AR.get(d.origin, d.origin), UiKit.ltr(d.downloaded)], 14, UiKit.TEXT))
		w.add_child(UiKit.wrap("المصدر: %s" % UiKit.ltr(d.source)))
		w.add_child(UiKit.wrap("صاحبو: %s" % UiKit.ltr(d.author)))
		if d.credit_required:
			w.add_child(UiKit.wrap("خاص سميتو تكون فلائحة الشكر ديال اللعبة", 14, UiKit.WARN))
		w.add_child(UiKit.space(4))
		w.add_child(UiKit.label("النسخ", 15, UiKit.accent, true))
		for x: Dictionary in d.versions:
			w.add_child(UiKit.wrap("%s، %s: %s مثلث، %s" % [x.label, UiKit.ltr(x.date), UiKit.ltr(Lib.nice(x.tris)), UiKit.ltr(Lib.mb(x.get("vram", {}).get("total", 0)))], 14, UiKit.TEXT))
			for c: String in x.changes:
				w.add_child(UiKit.wrap("• " + c, 13))
		w.add_child(UiKit.space(4))
		w.add_child(UiKit.label("رأيي", 15, UiKit.accent, true))
		w.add_child(UiKit.wrap(d.verdict))
		w.add_child(UiKit.label("الحركات: %d" % d.clips.size(), 14, UiKit.SOFT))
		var tags: Array = d.get("tags", [])
		if not tags.is_empty():
			w.add_child(UiKit.wrap("التاغات: " + UiKit.ltr(", ".join(PackedStringArray(tags))), 12, UiKit.SOFT))
		sc.add_child(w)
		v.add_child(UiKit.rule())
		v.add_child(sc)
	_card.add_child(v)
	_card.reset_size()
	_place_card.call_deferred()

func _place_card() -> void:
	_card.reset_size()
	_card.position = Vector2(root.size.x - _card.size.x - 24, 92)

# ---- panels

func close_panel() -> void:
	panel_name = ""
	_card_id = ""
	_tiles.clear()
	_lib_foot = null
	_lib_ex = null
	_cmp_clip = null
	_cmp_scrub = null
	_cmp_time = null
	_graphs.clear()
	_warm = 0
	_live.clear()
	_result = null
	_busy = null
	if _panel:
		_panel.queue_free()
		_panel = null

func _new_panel(name_: String, preset: int, size: Vector2) -> VBoxContainer:
	close_panel()
	panel_name = name_
	_toast_t = minf(_toast_t, 1.4)
	_card.visible = false
	var p := PanelContainer.new()
	p.custom_minimum_size = size
	var v := UiKit.column(8)
	p.add_child(v)
	root.add_child(p)
	_panel = p
	p.reset_size()
	_dock.call_deferred(p, preset)
	p.resized.connect(func() -> void: _dock(p, preset))
	return v

func _dock(which: Variant, preset: int) -> void:
	if not is_instance_valid(which):
		return
	var p: Control = which
	var r := root.size
	match preset:
		0: p.position = ((r - p.size) * 0.5).floor()
		1: p.position = Vector2(r.x - p.size.x - 24, 86)
		2: p.position = Vector2(24, 24)

func _head(v: VBoxContainer, text: String, back: String = "close") -> void:
	var h := UiKit.row()
	var l := UiKit.label(text, 20, UiKit.TEXT, true)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(l)
	h.add_child(UiKit.button("رجوع", func() -> void: act.emit(back, null)))
	v.add_child(h)

func library() -> void:
	var v := _new_panel("library", 0, Vector2(minf(900, root.size.x - 40), minf(640, root.size.y - 40)))
	_head(v, Lib.t("مكتبة الموديلات", "Model Library"))
	var f := UiKit.row(6)
	var sets := [
		["style", Lib.t("كل الستيلات", "All Styles"), Lib.style_map()],
		["kind", Lib.t("كلشي", "All Kinds"), Lib.kind_map()],
		["era", Lib.t("كل الأزمنة", "All Eras"), Lib.era_map()],
	]
	for s: Array in sets:
		var o := OptionButton.new()
		o.focus_mode = Control.FOCUS_NONE
		o.add_item(s[1])
		o.set_item_metadata(0, "")
		for k: String in s[2]:
			if Lib.find({s[0]: k}).is_empty():
				continue
			o.add_item(s[2][k])
			o.set_item_metadata(o.item_count - 1, k)
			if _filters[s[0]] == k:
				o.select(o.item_count - 1)
		var key: String = s[0]
		o.item_selected.connect(func(i: int) -> void:
			_filters[key] = o.get_item_metadata(i)
			library())
		f.add_child(o)
	var sort_o := OptionButton.new()
	sort_o.focus_mode = Control.FOCUS_NONE
	for pair: Array in [["default", Lib.t("الترتيب", "Sort")], ["recent", Lib.t("الأحدث ↓", "Newest ↓")], ["vram", "VRAM ↑"], ["tris", Lib.t("المثلثات ↑", "Tris ↑")], ["clips", Lib.t("الحركات ↓", "Clips ↓")]]:
		sort_o.add_item(pair[1])
		sort_o.set_item_metadata(sort_o.item_count - 1, pair[0])
		if _filters.sort == pair[0]:
			sort_o.select(sort_o.item_count - 1)
	sort_o.item_selected.connect(func(i: int) -> void:
		_filters.sort = sort_o.get_item_metadata(i)
		library())
	f.add_child(sort_o)
	var only := UiKit.button(Lib.t("غير المعزولين", "Picked"), func() -> void:
		_filters.picked = "" if _filters.picked != "" else "1"
		library(), _filters.picked != "")
	f.add_child(only)
	var find := LineEdit.new()
	find.placeholder_text = Lib.t("قلب بالسمية أو التاغ", "Search name or tag")
	find.text = _filters.get("text", "")
	find.clear_button_enabled = true
	find.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	f.add_child(find)
	v.add_child(f)
	# Quick tag filter chips + 1-click starter pack dropdown
	var chip_row := HFlowContainer.new()
	chip_row.add_theme_constant_override("h_separation", 4)
	chip_row.add_theme_constant_override("v_separation", 4)
	for tg: String in QUICK_TAGS:
		var active: bool = _filters.tag == tg
		var cb := UiKit.button(UiKit.ltr("#" + tg), func() -> void:
			_filters.tag = "" if _filters.tag == tg else tg
			library(), active)
		chip_row.add_child(cb)
	var pack_o := OptionButton.new()
	pack_o.focus_mode = Control.FOCUS_NONE
	pack_o.add_item(Lib.t("+ عزل باك لعبة جاهز", "+ Pick Starter Pack"))
	for pk: Array in PACK_GENRES:
		pack_o.add_item(pk[3] if Lib.is_en() else pk[2])
	pack_o.item_selected.connect(func(i: int) -> void:
		if i > 0:
			var pk: Array = PACK_GENRES[i - 1]
			act.emit("pick_pack", [pk[0], pk[1]]))
	chip_row.add_child(pack_o)
	v.add_child(chip_row)
	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var g := GridContainer.new()
	g.columns = 4 if root.size.x > 800 else 2
	g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	g.add_theme_constant_override("h_separation", 8)
	g.add_theme_constant_override("v_separation", 8)
	var ids := Lib.find({"style": _filters.style, "kind": _filters.kind, "era": _filters.era})
	if _filters.tag != "":
		ids = ids.filter(func(x: String) -> bool: return Lib.has_tag(x, _filters.tag))
	if _filters.picked != "":
		ids = ids.filter(func(x: String) -> bool: return Lib.is_picked(x))
	match _filters.sort:
		"recent": ids.sort_custom(func(a: String, b: String) -> bool: return String(Lib.latest_activity(a).get("timestamp", "")) > String(Lib.latest_activity(b).get("timestamp", "")))
		"vram": ids.sort_custom(func(a: String, b: String) -> bool: return Lib.models[a].versions[-1].get("vram", {}).get("total", 0) < Lib.models[b].versions[-1].get("vram", {}).get("total", 0))
		"tris": ids.sort_custom(func(a: String, b: String) -> bool: return Lib.models[a].versions[-1].tris < Lib.models[b].versions[-1].tris)
		"clips": ids.sort_custom(func(a: String, b: String) -> bool: return Lib.models[a].clips.size() > Lib.models[b].clips.size())
	var none := UiKit.label(Lib.t("ما كاين والو هنا", "Nothing matches"), 15, UiKit.SOFT)
	var hits: Array = []
	# the tiles are made as you go down: hundreds of pictures at once would fill the memory of a phone
	var more := func() -> void:
		var from := g.get_child_count()
		for i in range(from, mini(from + 24, hits.size())):
			g.add_child(_tile(hits[i]))
	var sift := func(t: String) -> void:
		_filters.text = t
		_tiles.clear()
		hits.assign(ids.filter(func(x: String) -> bool: return Lib.answers(x, t)))
		for c in g.get_children():
			g.remove_child(c)
			c.queue_free()
		none.visible = hits.is_empty()
		sc.scroll_vertical = 0
		more.call()
	var bar := sc.get_v_scroll_bar()
	bar.value_changed.connect(func(at: float) -> void:
		if at + bar.page > bar.max_value - 400.0 and g.get_child_count() < hits.size():
			more.call())
	find.text_changed.connect(sift)
	sift.call(find.text)
	sc.add_child(g)
	v.add_child(none)
	v.add_child(sc)
	var foot := UiKit.row()
	var bud := Lib.picks_budget()
	var n := int(bud.count)
	_lib_foot = UiKit.label(Lib.t("%d موديل · معزول %d (%s VRAM)" % [Lib.order.size(), n, UiKit.ltr(Lib.mb(bud.vram))], "%d models · %d picked (%s VRAM)" % [Lib.order.size(), n, UiKit.ltr(Lib.mb(bud.vram))]), 13, UiKit.GOOD if n > 0 and bud.vram < 32.0 * 1048576.0 else UiKit.SOFT)
	_lib_foot.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	foot.add_child(_lib_foot)
	foot.add_child(UiKit.button(Lib.t("المجموعات", "Collections"), func() -> void: act.emit("collections", null)))
	foot.add_child(UiKit.button(Lib.t("الخط الزمني", "Timeline"), func() -> void: act.emit("timeline", null)))
	foot.add_child(UiKit.button(Lib.t("الشجرة والعوالم", "Tree & Multiverse"), func() -> void: act.emit("multiverse", null)))
	foot.add_child(UiKit.button(Lib.t("مقارنة الحجم 1:1", "1:1 Lineup"), func() -> void: act.emit("lineup", null)))
	_lib_ex = UiKit.button(Lib.t("خرج المعزولين", "Export picked"), func() -> void: act.emit("export", null), n > 0)
	_lib_ex.disabled = n == 0
	foot.add_child(_lib_ex)
	v.add_child(foot)

func _refresh_library_picks() -> void:
	if _filters.picked != "":
		library()
		return
	var bud := Lib.picks_budget()
	var n := int(bud.count)
	if _lib_foot:
		_lib_foot.text = Lib.t("%d موديل · معزول %d (%s VRAM)" % [Lib.order.size(), n, UiKit.ltr(Lib.mb(bud.vram))], "%d models · %d picked (%s VRAM)" % [Lib.order.size(), n, UiKit.ltr(Lib.mb(bud.vram))])
	if _lib_ex:
		_lib_ex.disabled = n == 0
	for id: String in _tiles:
		var t: Dictionary = _tiles[id]
		if not is_instance_valid(t.panel) or not is_instance_valid(t.btn):
			continue
		var on := Lib.is_picked(id)
		(t.panel as PanelContainer).add_theme_stylebox_override("panel", UiKit.box(Color(1, 1, 1, 0.09 if on else 0.045), 10, 8, 8))
		var b := t.btn as Button
		b.text = "معزول" if on else "عزلو"
		if on:
			for k: String in ["normal", "hover", "pressed"]:
				var c := UiKit.accent if k == "normal" else UiKit.accent.lightened(0.15)
				b.add_theme_stylebox_override(k, UiKit.box(c, 8, 14, 6))
			for k: String in ["font_color", "font_hover_color", "font_pressed_color"]:
				b.add_theme_color_override(k, UiKit.INK)
		else:
			for k: String in ["normal", "hover", "pressed"]:
				b.remove_theme_stylebox_override(k)
			for k: String in ["font_color", "font_hover_color", "font_pressed_color"]:
				b.remove_theme_color_override(k)

func _tile(id: String) -> Control:
	var d: Dictionary = Lib.models[id]
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", UiKit.box(Color(1, 1, 1, 0.09 if Lib.is_picked(id) else 0.045), 10, 8, 8))
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var v := UiKit.column(3)
	var tr := TextureRect.new()
	tr.custom_minimum_size = Vector2(0, 112)
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	var tp := "res://ui/thumbs/%s.webp" % id
	if ResourceLoader.exists(tp):
		tr.texture = load(tp)
	v.add_child(tr)
	var n := UiKit.label(Lib.display_name(id), 14, UiKit.TEXT, true)
	n.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	n.clip_text = true
	v.add_child(n)
	var act_info := Lib.latest_activity(id)
	var badge := ""
	if Lib.is_recent_model(id):
		badge = " · 🔧v%d" % int(act_info.get("version", 2)) if String(act_info.get("type", "")) == "updated" else " · ✨NEW"
	v.add_child(UiKit.label("%s، %s%s" % [Lib.style_map()[d.style], UiKit.ltr(Lib.mb(d.versions[-1].get("vram", {}).get("total", 0))), badge], 12, UiKit.GOOD if badge != "" else UiKit.SOFT))
	var h := UiKit.row(5)
	var go := UiKit.button(Lib.t("سير ليه", "Go"), func() -> void: act.emit("goto", id))
	go.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(go)
	h.add_child(UiKit.button(Lib.t("شجرة", "Tree"), func() -> void: act.emit("lineage_id", id)))
	var pk := UiKit.button(Lib.t("معزول", "Picked") if Lib.is_picked(id) else Lib.t("عزلو", "Pick"), func() -> void: act.emit("pick_id", id), Lib.is_picked(id))
	pk.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(pk)
	v.add_child(h)
	p.add_child(v)
	_tiles[id] = {"panel": p, "btn": pk}
	return p

func export_panel() -> void:
	var v := _new_panel("export", 0, Vector2(minf(560, root.size.x - 40), 0))
	_head(v, "خرج المعزولين", "library")
	var names := PackedStringArray()
	var bytes := 0.0
	for id: String in Lib.picks:
		names.append(Lib.models[id].name_ar)
		bytes += Lib.models[id].versions[-1].bytes
	v.add_child(UiKit.wrap("، ".join(names), 15, UiKit.TEXT))
	if not Exporter.can_copy():
		v.add_child(UiKit.wrap("فالمتصفح كنعطيك غير اللائحة. النسخة ديال أوبونتو هي اللي كتخرج الملفات براسهم."))
		var lines := PackedStringArray()
		for id: String in Lib.picks:
			lines.append(id)
		var te := UiKit.label("\n".join(lines), 14, UiKit.TEXT)
		te.text_direction = Control.TEXT_DIRECTION_LTR
		v.add_child(te)
		var h := UiKit.row()
		h.add_child(UiKit.button("كوبي اللائحة", func() -> void: act.emit("copy_list", null), true))
		h.add_child(UiKit.button("أمر take.py", func() -> void: act.emit("copy_take", null)))
		if not OS.has_feature("mobile"):
			h.add_child(UiKit.button("حملها", func() -> void: act.emit("save_list", null)))
		v.add_child(h)
		return
	v.add_child(UiKit.wrap("الدوسي كيتحط فـ project ديالك كيف هو: المشاهد، التصاور، الحركات، ملف المعلومات والرخص."))
	var e := LineEdit.new()
	e.text = Exporter.default_folder()
	e.text_direction = Control.TEXT_DIRECTION_LTR
	e.alignment = HORIZONTAL_ALIGNMENT_LEFT
	v.add_child(e)
	var o := CheckBox.new()
	o.text = "زيد معاهم النسخ الأصلية"
	o.focus_mode = Control.FOCUS_NONE
	# the installed program carries the originals only for looking, the project folder has the files
	o.visible = Exporter.has_originals()
	v.add_child(o)
	var bh := UiKit.row()
	var exp_b := UiKit.button("خرج %d موديل" % Lib.picks.size(), func() -> void: act.emit("do_export", [e.text, o.button_pressed]), true)
	exp_b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bh.add_child(exp_b)
	bh.add_child(UiKit.button("كوبي أمر take.py", func() -> void: act.emit("copy_take", null)))
	v.add_child(bh)

func exported(r: Dictionary) -> void:
	var v := _new_panel("export", 0, Vector2(minf(560, root.size.x - 40), 0))
	_head(v, "خرجو واجدين" if r.ok else "ما خرجوش", "library")
	if r.ok:
		v.add_child(UiKit.wrap("%d ملف، %s" % [r.files, UiKit.ltr(Lib.mb(r.bytes))], 15, UiKit.TEXT))
		var p := UiKit.wrap(r.folder, 13)
		p.text_direction = Control.TEXT_DIRECTION_LTR
		v.add_child(p)
		v.add_child(UiKit.wrap("كوبي model_library لوسط البروجي ديالك، وحل Godot مرة وحدة باش يستوردهم. README وCREDITS وسطو."))
		v.add_child(UiKit.button("حل الدوسي", func() -> void: OS.shell_open(r.folder)))
	else:
		v.add_child(UiKit.wrap(r.error, 15, UiKit.BAD))

# ---- change a person

const HOLD_PROPS := ["pistol", "rifle", "sword", "axe", "machete", "mace", "war_hammer", "sledgehammer"]

func _wear_pieces() -> Array:
	if _wear_list.is_empty():
		var k: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://model_library/kits/wear/kit.json"))
		if k is Dictionary:
			for p: Dictionary in k.pieces:
				_wear_list.append(String(p.id))
	return _wear_list

func look_panel(a: Actor, id: String) -> void:
	var v := _new_panel("look", 1, Vector2(340, 0))
	_head(v, Lib.models[id].name_ar)
	var l := Lib.look(id)
	var send := func(save_now := true) -> void: act.emit("wear", [id, l, save_now])
	if a.has_hair():
		v.add_child(UiKit.label("لون الشعر", 14, UiKit.SOFT))
		var h := HFlowContainer.new()
		h.add_theme_constant_override("h_separation", 5)
		h.add_theme_constant_override("v_separation", 5)
		for i in Actor.HAIR.size():
			var c: Color = Actor.HAIR[i]
			h.add_child(UiKit.button(Actor.HAIR_AR[i], func() -> void:
				l.hair = c
				send.call(true)
				look_panel(a, id), (l.get("hair", Color.WHITE) as Color).is_equal_approx(c)))
		v.add_child(h)
	if a.can_shape():
		var far := 1.4 if Lib.models[id].style == "realistic" else 1.8
		for k: Array in [["build", "رقيق", "عامر", -1.0, 1.0, 0.0], ["belly", "بلا كرش", "بالكرش", -1.0, 1.0, 0.0], ["shoulders", "كتاف صغار", "كتاف كبار", -1.0, 1.0, 0.0], ["head", "راس صغير", "راس كبير", -1.0, 1.0, 0.0], ["height", "قصير", "طويل", 0.85, 1.15, 1.0]]:
			var r := UiKit.row(8)
			var x := UiKit.label(k[1], 13, UiKit.SOFT)
			x.custom_minimum_size.x = 70
			r.add_child(x)
			var s := HSlider.new()
			s.min_value = k[3] * (far if k[5] == 0.0 else 1.0)
			s.max_value = k[4] * (far if k[5] == 0.0 else 1.0)
			s.step = 0.01
			s.value = l.get(k[0], k[5])
			s.focus_mode = Control.FOCUS_NONE
			s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			s.custom_minimum_size.y = 26
			var key: String = k[0]
			s.value_changed.connect(func(n: float) -> void:
				l[key] = snappedf(n, 0.01)
				send.call(false))
			s.drag_ended.connect(func(_changed: bool) -> void:
				act.emit("save_look", [id, l]))
			r.add_child(s)
			var y := UiKit.label(k[2], 13, UiKit.SOFT)
			y.custom_minimum_size.x = 62
			r.add_child(y)
			v.add_child(r)
	if a.can_wear() or a.can_hold():
		v.add_child(UiKit.rule())
		v.add_child(UiKit.label("اللباس والسلاح (تجربة حية)", 14, UiKit.accent, true))
	if a.can_wear():
		var wr := UiKit.row(6)
		wr.add_child(UiKit.label("فوق الراس/الظهر", 13, UiKit.SOFT))
		var wo := OptionButton.new()
		wo.focus_mode = Control.FOCUS_NONE
		wo.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		wo.add_item("والو")
		wo.set_item_metadata(0, "")
		var cur_w: String = l.get("wear", "")
		for wid: String in _wear_pieces():
			wo.add_item(UiKit.ltr(wid))
			wo.set_item_metadata(wo.item_count - 1, wid)
			if wid == cur_w:
				wo.select(wo.item_count - 1)
		wo.item_selected.connect(func(i: int) -> void:
			var picked_w: String = wo.get_item_metadata(i)
			if picked_w == "": l.erase("wear")
			else: l.wear = picked_w
			send.call(true))
		wr.add_child(wo)
		v.add_child(wr)
	if a.can_hold():
		var hr := UiKit.row(6)
		hr.add_child(UiKit.label("فليد", 13, UiKit.SOFT))
		var ho := OptionButton.new()
		ho.focus_mode = Control.FOCUS_NONE
		ho.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ho.add_item("والو")
		ho.set_item_metadata(0, "")
		var cur_h: String = l.get("hold", "")
		for hid: String in HOLD_PROPS:
			if not Lib.models.has(hid):
				continue
			ho.add_item("%s (%s)" % [Lib.models[hid].name_ar, UiKit.ltr(hid)])
			ho.set_item_metadata(ho.item_count - 1, hid)
			if hid == cur_h:
				ho.select(ho.item_count - 1)
		ho.item_selected.connect(func(i: int) -> void:
			var picked_h: String = ho.get_item_metadata(i)
			if picked_h == "": l.erase("hold")
			else: l.hold = picked_h
			send.call(true))
		hr.add_child(ho)
		v.add_child(hr)
	var parts := a.pieces()
	if not parts.is_empty():
		v.add_child(UiKit.label("القطع", 14, UiKit.SOFT))
		var f := HFlowContainer.new()
		f.add_theme_constant_override("h_separation", 5)
		f.add_theme_constant_override("v_separation", 5)
		for p: MeshInstance3D in parts:
			var n := String(p.name)
			f.add_child(UiKit.button(UiKit.ltr(n.get_slice("_", 1) if "_" in n else n), func() -> void:
				var off: Array = Array(l.get("without", []))
				if n in off: off.erase(n)
				else: off.append(n)
				l.without = off
				send.call(true)
				look_panel(a, id), p.visible))
		v.add_child(f)
	v.add_child(UiKit.rule())
	v.add_child(UiKit.wrap("كيبقى محفوظ، ومنين تخرج الموديل كيخرج معاه كيف بدلتيه", 13))
	v.add_child(UiKit.button("رجعو كيف كان", func() -> void:
		act.emit("wear", [id, {}, true])
		look_panel(a, id)))

# ---- settings

func settings_panel() -> void:
	var v := _new_panel("settings", 0, Vector2(minf(440, root.size.x - 40), 0))
	_head(v, Lib.t("الإعدادات", "Settings"))
	v.add_child(UiKit.label(Lib.t("اللغة / Language", "Language / اللغة"), 14, UiKit.SOFT))
	var lh := UiKit.row(6)
	for lp: Array in [["ar", "الدارجة / العربية"], ["en", "English"]]:
		var lb := UiKit.button(lp[1], func() -> void: act.emit("set", ["lang", lp[0]]), String(Lib.settings.get("lang", "ar")) == lp[0])
		lb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		lh.add_child(lb)
	v.add_child(lh)
	v.add_child(UiKit.label(Lib.t("جودة الصورة", "Graphics Quality"), 14, UiKit.SOFT))
	var h := UiKit.row(6)
	var q_en := ["Light", "Medium", "High"]
	for i in Planet.QUALITY.size():
		var b := UiKit.button(q_en[i] if Lib.is_en() else Planet.QUALITY[i], func() -> void: act.emit("set", ["quality", i]), int(Lib.settings.quality) == i)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(b)
	v.add_child(h)
	for k: Array in [["sound", Lib.t("الصوت", "Sound")], ["fps", Lib.t("بين الفريمات فالثانية", "Show FPS")]]:
		var c := CheckBox.new()
		c.text = k[1]
		c.focus_mode = Control.FOCUS_NONE
		c.button_pressed = Lib.settings[k[0]]
		c.toggled.connect(func(on: bool) -> void: act.emit("set", [k[0], on]))
		v.add_child(c)
	v.add_child(UiKit.rule())
	if not pad:
		v.add_child(UiKit.label("المفاتيح", 14, UiKit.SOFT))
		for k: Array in [["WASD", "تمشى"], ["Shift / Space", "جري / نقز"], ["الفأرة", "دور، والرويضة كتقرب"], ["F / E / Y", "عزل / القصة / الشجرة والعائلة"], ["C / G / U", "مقارنة / تجربة الضغط / الخط الزمني"], ["T / N / R", "كون هو / حركة / بدل فيه"], ["V / L / M / O", "كاميرا / مكتبة / سفر / إعدادات"]]:
			v.add_child(UiKit.figure(k[1], UiKit.ltr(k[0])))
	v.add_child(UiKit.wrap("الماشينة: " + UiKit.ltr(Lib.machine()), 13))
	if not OS.has_feature("web"):
		v.add_child(UiKit.button("خرج من اللعبة", func() -> void: get_tree().quit()))

# ---- original and ours

func compare(view: CompareView) -> void:
	var d: Dictionary = Lib.models[view.id]
	var v := _new_panel("compare", 1, Vector2(382, 0))
	_head(v, "%s (%dv)" % [Lib.display_name(view.id), d.versions.size()])
	# Version History selector + 3-Way toggle + Safe Prune
	var avail := Lib.available_older_versions(view.id)
	if d.versions.size() > 1:
		var vh := UiKit.row(6)
		var vsel := OptionButton.new()
		vsel.focus_mode = Control.FOCUS_NONE
		vsel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		for i in range(0, d.versions.size() - 1):
			var ve: Dictionary = d.versions[i]
			var on_disk := i in avail
			vsel.add_item("v%d: %s%s" % [int(ve.get("v", i)), String(ve.get("label", "")), "" if on_disk else " (—)"])
			vsel.set_item_metadata(vsel.item_count - 1, i)
			if i == view.against:
				vsel.select(vsel.item_count - 1)
		vsel.item_selected.connect(func(idx: int) -> void:
			act.emit("compare_with", int(vsel.get_item_metadata(idx))))
		vh.add_child(vsel)
		if avail.size() >= 2:
			vh.add_child(UiKit.button(Lib.t("3 نسخ حدا بعض", "3-Way"), func() -> void: act.emit("compare_three", null), view.three_way))
		v.add_child(vh)
		if not OS.has_feature("web") and not OS.has_feature("mobile") and view.against < d.versions.size() - 1:
			var confirm := [false]
			var del_btn := UiKit.button(Lib.t("🗑 محي النسخة v%d من التاريخ" % int(d.versions[view.against].get("v", view.against)), "🗑 Delete old v%d" % int(d.versions[view.against].get("v", view.against))), func() -> void: pass)
			del_btn.pressed.connect(func() -> void:
				if not confirm[0]:
					confirm[0] = true
					del_btn.text = Lib.t("متأكد؟ اضغط تاني باش تمحيها!", "Sure? Click again to delete!")
				else:
					act.emit("compare_prune", view.against))
			v.add_child(del_btn)
	var a: Dictionary = Lib.version_at(view.id, view.against)
	var b: Dictionary = d.versions[-1]
	var g := GridContainer.new()
	g.columns = 3
	g.add_theme_constant_override("h_separation", 14)
	g.add_theme_constant_override("v_separation", 3)
	_cells(g, ["", view.left_name(), "ديالنا"], true)
	_versus(g, "المثلثات", a.tris, b.tris, Lib.nice)
	_versus(g, "VRAM", a.get("vram", {}).get("total", 0), b.get("vram", {}).get("total", 0), Lib.mb)
	_versus(g, "منها التصاور", a.get("vram", {}).get("textures", 0), b.get("vram", {}).get("textures", 0), Lib.mb)
	_versus(g, "منها الشكل", a.get("vram", {}).get("meshes", 0), b.get("vram", {}).get("meshes", 0), Lib.mb)
	_versus(g, "قد الملف", a.bytes, b.bytes, Lib.mb)
	_versus(g, "مرات الرسم", a.surfaces, b.surfaces, Lib.nice)
	if b.bones > 0 or a.bones > 0:
		_versus(g, "العظام", a.bones, b.bones, Lib.nice)
	var m0: Dictionary = Lib.measured(view.id, 0) if view.against == 0 else {}
	var m1 := Lib.measured(view.id, 1)
	_cells(g, ["كلفة نسخة", UiKit.ltr(Lib.cost(m0.each_us)) if m0 else "ما تقاستش", UiKit.ltr(Lib.cost(m1.each_us)) if m1 else "ما تقاستش"])
	_cells(g, ["قبل ما ننزلو على 60", _fits(m0), _fits(m1)])
	v.add_child(g)
	if (m0 or m1) and Lib.is_software():
		v.add_child(UiKit.wrap("هاد الأرقام تقاسو بلا كارط كرافيك، المقارنة بيناتهم هي اللي كتنفع", 13, UiKit.WARN))
	if view.left == null:
		v.add_child(UiKit.wrap("النسخة الأصلية ما كايناش فهاد البيلد حيت ثقيلة. كاينة فالنسخة ديال أوبونتو.", 14, UiKit.WARN))
	_busy = UiKit.wrap("", 14, UiKit.accent)
	_busy.visible = false
	v.add_child(_busy)
	var dbg := UiKit.row(4)
	for i in Stage.LIGHTS.size():
		var lb := UiKit.button(Stage.LIGHTS[i], func() -> void: act.emit("stage_light", i), view.light_mode == i)
		lb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		dbg.add_child(lb)
	v.add_child(dbg)
	var ov := UiKit.row(4)
	var wb := UiKit.button(Lib.t("شبكة", "Wire"), func() -> void: act.emit("stage_wire", null), view.wireframe)
	wb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ov.add_child(wb)
	var bb := UiKit.button(Lib.t("مقياس", "Bounds"), func() -> void: act.emit("stage_bounds", null), view.show_bounds)
	bb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ov.add_child(bb)
	var db := UiKit.button(Lib.t("المواد", "Draws"), func() -> void: act.emit("stage_draws", null), view.draw_highlight)
	db.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ov.add_child(db)
	var ph := UiKit.button(Lib.t("لقطة", "Photo"), func() -> void: act.emit("stage_photo", null))
	ph.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ov.add_child(ph)
	v.add_child(ov)
	var ov2 := UiKit.row(4)
	var uvb := UiKit.button(Lib.t("شبكة UV", "UV Grid"), func() -> void: act.emit("stage_uv", null), view.uv_check)
	uvb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ov2.add_child(uvb)
	var skb := UiKit.button(Lib.t("العظام", "Bones"), func() -> void: act.emit("stage_skel", null), view.show_skeleton)
	skb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ov2.add_child(skb)
	var ttb := UiKit.button(Lib.t("360° شريط", "360° Strip"), func() -> void: act.emit("stage_turntable", null))
	ttb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ov2.add_child(ttb)
	v.add_child(ov2)
	var surfs := view.inspect_surfaces([view.right])
	if not surfs.is_empty():
		var slines := PackedStringArray()
		for i in mini(surfs.size(), 4):
			var sf: Dictionary = surfs[i]
			slines.append("%s#%d %s (r=%.2f m=%.2f)" % [sf.mesh, sf.surface, sf.type, sf.roughness, sf.metallic])
		v.add_child(UiKit.wrap(UiKit.ltr("Surfaces (%d): %s" % [surfs.size(), " | ".join(slines)]), 11, UiKit.SOFT))
	var clips := Lib.moves(view.id)
	if not clips.is_empty():
		var tr_row := UiKit.row(6)
		var tm := UiKit.button(Lib.t("بساط المشي", "Treadmill"), func() -> void: act.emit("stage_treadmill", null), view.treadmill)
		tm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tr_row.add_child(tm)
		var sq := UiKit.button(Lib.t("تسلسل حركات", "Clip Chain"), func() -> void: act.emit("stage_sequence", null), view.sequence_on)
		sq.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tr_row.add_child(sq)
		v.add_child(tr_row)
		var cr := UiKit.row(6)
		_cmp_clip = OptionButton.new()
		_cmp_clip.focus_mode = Control.FOCUS_NONE
		_cmp_clip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		for c: String in clips:
			_cmp_clip.add_item(UiKit.ltr(c))
			_cmp_clip.set_item_metadata(_cmp_clip.item_count - 1, c)
			if c == view.clip:
				_cmp_clip.select(_cmp_clip.item_count - 1)
		_cmp_clip.item_selected.connect(func(i: int) -> void:
			act.emit("stage_pick_clip", _cmp_clip.get_item_metadata(i)))
		cr.add_child(_cmp_clip)
		var sp := OptionButton.new()
		sp.focus_mode = Control.FOCUS_NONE
		for s: float in [0.25, 0.5, 1.0, 1.5, 2.0]:
			sp.add_item(UiKit.ltr("%sx" % str(s)))
			sp.set_item_metadata(sp.item_count - 1, s)
			if is_equal_approx(view.speed, s):
				sp.select(sp.item_count - 1)
		sp.item_selected.connect(func(i: int) -> void:
			act.emit("stage_speed", sp.get_item_metadata(i)))
		cr.add_child(sp)
		v.add_child(cr)
		var sr := UiKit.row(8)
		_cmp_scrub = HSlider.new()
		_cmp_scrub.focus_mode = Control.FOCUS_NONE
		_cmp_scrub.min_value = 0.0
		_cmp_scrub.max_value = maxf(view.clip_length(), 0.01)
		_cmp_scrub.step = 0.01
		_cmp_scrub.value = view.clip_pos()
		_cmp_scrub.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_cmp_scrub.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		_cmp_scrub.value_changed.connect(func(val: float) -> void:
			if not _scrub_busy:
				act.emit("stage_scrub", val))
		sr.add_child(_cmp_scrub)
		_cmp_time = UiKit.label(UiKit.ltr("%.2fs" % view.clip_pos()), 12, UiKit.SOFT)
		_cmp_time.custom_minimum_size.x = 46
		sr.add_child(_cmp_time)
		v.add_child(sr)
	v.add_child(UiKit.button(Lib.t("شجرة المودل والعوالم", "Model Tree & Multiverse"), func() -> void: act.emit("lineage_id", view.id)))
	v.add_child(UiKit.rule())
	v.add_child(UiKit.label(Lib.t("شنو بدلنا فهاد النسخة", "What changed in this version"), 15, UiKit.accent, true))
	var w := UiKit.column(4)
	w.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var lines := 0
	for x: Dictionary in d.versions:
		if x.v > a.v:
			if d.versions.size() > 2 and a.v == 0:
				w.add_child(UiKit.label(str(x.label), 13, UiKit.TEXT, true))
				lines += 1
			for c: String in x.changes:
				w.add_child(UiKit.wrap("• " + c, 13))
				lines += 1 + c.length() / 46
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.custom_minimum_size = Vector2(320, minf(lines * 27.0, maxf(90.0, root.size.y - 610.0)))
	sc.add_child(w)
	v.add_child(sc)

func compare_sync(view: CompareView) -> void:
	if _cmp_clip and is_instance_valid(_cmp_clip):
		for i in _cmp_clip.item_count:
			if String(_cmp_clip.get_item_metadata(i)) == view.clip:
				_cmp_clip.select(i)
				break
	if _cmp_scrub and is_instance_valid(_cmp_scrub):
		_scrub_busy = true
		_cmp_scrub.max_value = maxf(view.clip_length(), 0.01)
		_cmp_scrub.value = view.clip_pos()
		_scrub_busy = false

func compare_live(view: CompareView) -> void:
	if view == null or _cmp_scrub == null or not is_instance_valid(_cmp_scrub):
		return
	var len_ := view.clip_length()
	var pos := view.clip_pos()
	_scrub_busy = true
	_cmp_scrub.max_value = maxf(len_, 0.01)
	_cmp_scrub.value = pos
	_scrub_busy = false
	if _cmp_time and is_instance_valid(_cmp_time):
		_cmp_time.text = UiKit.ltr("%.2fs" % pos)

func _fits(m: Dictionary) -> String:
	if m.is_empty():
		return ""
	if m.too_slow_empty or m.fits_60 == 0:
		return "ولا وحدة"
	return ("كتر من " if m.at_least else "") + UiKit.ltr(str(int(m.fits_60)))

func _cells(g: GridContainer, t: Array, heavy: bool = false) -> void:
	for i in 3:
		var l := UiKit.label(str(t[i]), 14, UiKit.SOFT if i == 0 else UiKit.TEXT, heavy or i > 0)
		if i == 0:
			l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		g.add_child(l)

func _versus(g: GridContainer, key: String, a: float, b: float, f: Callable) -> void:
	_cells(g, [key, UiKit.ltr(f.call(a)), UiKit.ltr(f.call(b))])
	var l := g.get_child(g.get_child_count() - 1) as Label
	if b < a * 0.97:
		l.add_theme_color_override("font_color", UiKit.GOOD)
	elif b > a * 1.03:
		l.add_theme_color_override("font_color", UiKit.WARN)

# ---- the crowd

func crowd(view: CrowdView) -> void:
	var v := _new_panel("crowd", 1, Vector2(348, 0))
	_head(v, Lib.models[view.id].name_ar)
	var h := UiKit.row(4)
	for n: int in [1, 10, 50, 100, 500, 1000]:
		var b := UiKit.button(str(n), func() -> void: act.emit("crowd_n", n))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.add_theme_stylebox_override("normal", UiKit.box(Color(1, 1, 1, 0.08), 8, 4, 5))
		h.add_child(b)
	v.add_child(h)
	var h2 := UiKit.row(6)
	var e := LineEdit.new()
	e.placeholder_text = "ولا كتب العدد"
	e.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	e.text_submitted.connect(func(s: String) -> void:
		if s.is_valid_int():
			act.emit("crowd_n", int(s))
		e.release_focus())
	h2.add_child(e)
	if Lib.has_original(view.id):
		h2.add_child(UiKit.button("ديالنا" if view.version == 1 else "الأصلية", func() -> void: act.emit("crowd_v", null)))
	if view.version >= 0 and not Lib.models[view.id].clips.is_empty():
		h2.add_child(UiKit.button("كيتحركو" if view.moving else "واقفين", func() -> void: act.emit("crowd_move", null)))
	h2.add_child(UiKit.button("بالظل" if view.shadows else "بلا ظل", func() -> void: act.emit("crowd_shadow", null)))
	v.add_child(h2)
	var h3 := UiKit.row(4)
	h3.add_child(UiKit.button("ضو: " + Stage.LIGHTS[view.light_mode], func() -> void: act.emit("stage_light", view.light_mode + 1)))
	h3.add_child(UiKit.button("شبكة", func() -> void: act.emit("stage_wire", null), view.wireframe))
	v.add_child(h3)
	var g1 := Graph.new("وقت الفريم", "ms", ["المعالج", "الكارط"] as Array[String], [Color("#5aa9ff"), Color("#ffb454")] as Array[Color])
	g1.limit = 1000.0 / 60.0
	g1.limit_text = "حد 60 فريم"
	var g2 := Graph.new("المثلثات", "", [""] as Array[String], [Color("#5aa9ff")] as Array[Color])
	g2.whole = true
	var g3 := Graph.new("مرات الرسم", "", [""] as Array[String], [Color("#5aa9ff")] as Array[Color])
	g3.whole = true
	for g: Graph in [g1, g2, g3]:
		v.add_child(g)
		_graphs.append(g)
	g2.custom_minimum_size.y = 70
	g3.custom_minimum_size.y = 70
	for k: Array in [["fps", "الفريمات فالثانية"], ["vram", "VRAM كاملة"], ["count", "النسخ"]]:
		var f := UiKit.figure(k[1], "")
		_live[k[0]] = f.get_node("Value")
		v.add_child(f)
	_busy = UiKit.wrap("", 14, UiKit.accent)
	_busy.visible = false
	v.add_child(_busy)
	_result = UiKit.column(3)
	v.add_child(_result)
	v.add_child(UiKit.button("شحال نقدرو نحطو قبل 60؟", func() -> void: act.emit("crowd_limit", null), true))
	crowd_result(view)

func crowd_live(view: CrowdView) -> void:
	if _graphs.is_empty():
		return
	var m := view.meter
	_warm += 1
	if _warm < 12:
		return
	_graphs[0].push([m.cpu, m.gpu])
	_graphs[1].push([m.tris])
	_graphs[2].push([m.draws])
	(_live.fps as Label).text = UiKit.ltr("%.0f" % (1000.0 / maxf(m.frame, 0.01)))
	(_live.vram as Label).text = UiKit.ltr(Lib.mb(m.vram))
	(_live.count as Label).text = UiKit.ltr(str(view.count))

func crowd_result(view: CrowdView) -> void:
	if _result == null:
		return
	for c in _result.get_children():
		c.queue_free()
	for ver: int in [0, 1]:
		var m := Lib.measured(view.id, ver)
		if m.is_empty():
			continue
		var t := "الأصلية" if ver == 0 else "ديالنا"
		var s := "بلا موديل وهو تحت 60" if m.too_slow_empty else _fits(m)
		_result.add_child(UiKit.figure("%s قبل 60" % t, s, UiKit.GOOD if ver == 1 else UiKit.TEXT))
		_result.add_child(UiKit.figure("كلفة نسخة", UiKit.ltr(Lib.cost(m.each_us)), UiKit.SOFT))
	if _result.get_child_count() > 0 and Lib.is_software():
		_result.add_child(UiKit.wrap("تقاس بلا كارط كرافيك", 13, UiKit.WARN))

func busy(text: String) -> void:
	if _busy:
		_busy.text = text
		_busy.visible = text != ""

# ---- interactive kit piece browser

func kit_panel(view: KitView, reset_search := true) -> void:
	var v := _new_panel("kit", 1, Vector2(360, 0))
	_head(v, Lib.display_name(view.id))
	var sr := LineEdit.new()
	sr.placeholder_text = Lib.t("قلب على قطعة وسط الطقم", "Search pieces in kit")
	sr.text = view.filter_text
	sr.clear_button_enabled = true
	sr.text_submitted.connect(func(s: String) -> void:
		act.emit("kit_filter", s)
		sr.release_focus())
	v.add_child(sr)
	var nav := UiKit.row(6)
	nav.add_child(UiKit.button("‹", func() -> void: act.emit("kit_step", -1)))
	var sel := OptionButton.new()
	sel.focus_mode = Control.FOCUS_NONE
	sel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for i in view.filtered.size():
		var pid: String = view.filtered[i].id
		sel.add_item(UiKit.ltr("%d. %s" % [i + 1, pid]))
	if not view.filtered.is_empty():
		sel.select(view.at)
	sel.item_selected.connect(func(i: int) -> void: act.emit("kit_pick_idx", i))
	nav.add_child(sel)
	nav.add_child(UiKit.button("›", func() -> void: act.emit("kit_step", 1)))
	v.add_child(nav)
	var p := view.current_piece()
	if not p.is_empty():
		var sz: Array = p.get("size", [0, 0, 0])
		v.add_child(UiKit.figure(Lib.t("القطعة", "Piece"), UiKit.ltr(view.current_spec())))
		v.add_child(UiKit.figure(Lib.t("القياس (متر)", "Size (m)"), UiKit.ltr("%.2f × %.2f × %.2f" % [float(sz[0]), float(sz[1]), float(sz[2])])))
		v.add_child(UiKit.figure(Lib.t("العدد", "Index"), UiKit.ltr("%d / %d" % [view.at + 1, view.filtered.size()])))
		var sp := view.current_spec()
		var picked := Lib.is_piece_picked(sp)
		var ah := UiKit.row(6)
		var pb := UiKit.button(Lib.t("معزولة", "Picked") if picked else Lib.t("عزل القطعة", "Pick piece"), func() -> void: act.emit("kit_pick_piece", null), not picked)
		pb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ah.add_child(pb)
		ah.add_child(UiKit.button("take.py", func() -> void: act.emit("kit_copy_piece", null)))
		v.add_child(ah)
	else:
		v.add_child(UiKit.wrap(Lib.t("ما كاين حتى قطعة بهاد السمية", "No matching piece")))
	v.add_child(UiKit.rule())
	var dbg := UiKit.row(4)
	for i in Stage.LIGHTS.size():
		var lb := UiKit.button(Stage.LIGHTS[i], func() -> void: act.emit("stage_light", i), view.light_mode == i)
		lb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		dbg.add_child(lb)
	v.add_child(dbg)
	var ov := UiKit.row(6)
	var wb := UiKit.button(Lib.t("شبكة", "Wire"), func() -> void: act.emit("stage_wire", null), view.wireframe)
	wb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ov.add_child(wb)
	var bb := UiKit.button(Lib.t("مقياس ومربع", "Bounds"), func() -> void: act.emit("stage_bounds", null), view.show_bounds)
	bb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ov.add_child(bb)
	v.add_child(ov)
	v.add_child(UiKit.rule())
	v.add_child(UiKit.button(Lib.t("🧱 مركب البنايات (%d قطع)" % view.placed_pieces.size(), "🧱 Prefab Composer (%d)" % view.placed_pieces.size()), func() -> void: act.emit("kit_composer", null), view.composer_on))
	if view.composer_on:
		v.add_child(UiKit.label(UiKit.ltr("Grid: (%d, %d, %d) · Rot %d°" % [view.grid_cell.x, view.grid_cell.y, view.grid_cell.z, view.piece_yaw_steps * 90]), 12, UiKit.accent))
		var mv1 := UiKit.row(4)
		for pair: Array in [["X-", Vector3i(-1, 0, 0)], ["X+", Vector3i(1, 0, 0)], ["Z-", Vector3i(0, 0, -1)], ["Z+", Vector3i(0, 0, 1)], ["Y+", Vector3i(0, 1, 0)], ["Y-", Vector3i(0, -1, 0)]]:
			var mb := UiKit.button(pair[0], func() -> void: act.emit("kit_move", pair[1]))
			mb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			mv1.add_child(mb)
		v.add_child(mv1)
		var ca := UiKit.row(4)
		var stb := UiKit.button(Lib.t("حط (Enter)", "Stamp"), func() -> void: act.emit("kit_stamp", null), true)
		stb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ca.add_child(stb)
		ca.add_child(UiKit.button("↻ 90° (R)", func() -> void: act.emit("kit_rot", null)))
		ca.add_child(UiKit.button(Lib.t("تراجع", "Undo"), func() -> void: act.emit("kit_undo", null)))
		v.add_child(ca)
		if not view.placed_pieces.is_empty():
			var ce := UiKit.row(4)
			var sv := UiKit.button(Lib.t("حفظ Prefab (.tscn)", "Save Prefab (.tscn)"), func() -> void: act.emit("kit_save_prefab", null), true)
			sv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			ce.add_child(sv)
			ce.add_child(UiKit.button(Lib.t("مسح", "Clear"), func() -> void: act.emit("kit_clear", null)))
			v.add_child(ce)
	v.add_child(UiKit.button(Lib.t("عزل الطقم كامل", "Pick whole kit"), func() -> void: act.emit("pick_id", view.id)))

# ---- 1:1 multi-model scale lineup panel

func lineup_panel(view: LineupView) -> void:
	var v := _new_panel("lineup", 1, Vector2(340, 0))
	_head(v, Lib.t("مقارنة الحجم 1:1", "1:1 Scale Lineup"))
	for a in view.actors:
		v.add_child(UiKit.figure(Lib.display_name(a.id), UiKit.ltr("%.2f m · %s" % [float(a.data.height), a.data.style])))
	v.add_child(UiKit.rule())
	var dbg := UiKit.row(4)
	for i in Stage.LIGHTS.size():
		var lb := UiKit.button(Stage.LIGHTS[i], func() -> void: act.emit("stage_light", i), view.light_mode == i)
		lb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		dbg.add_child(lb)
	v.add_child(dbg)
	var ov := UiKit.row(4)
	for item: Array in [
		[Lib.t("شبكة", "Wire"), "stage_wire", view.wireframe],
		[Lib.t("مقياس", "Bounds"), "stage_bounds", view.show_bounds],
		[Lib.t("المواد", "Draws"), "stage_draws", view.draw_highlight],
		[Lib.t("لقطة", "Photo"), "stage_photo", false],
	]:
		var b := UiKit.button(item[0], func() -> void: act.emit(item[1], null), item[2])
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ov.add_child(b)
	v.add_child(ov)
	v.add_child(UiKit.button(Lib.t("وقف الحركات", "Pause All") if view.playing else Lib.t("كمل الحركات", "Play All"), func() -> void: act.emit("lineup_pause", null)))

# ---- interactive model tree & multiverse panel

func lineage_panel(id: String = "", start_tab: String = "tree") -> void:
	var v := _new_panel("lineage", 0, Vector2(minf(980, root.size.x - 40), minf(660, root.size.y - 40)))
	var lp := LineagePanel.new()
	lp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	lp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lp.goto_model.connect(func(mid: String) -> void: act.emit("goto", mid))
	lp.pick_model.connect(func(mid: String) -> void: act.emit("pick_id", mid))
	lp.lineup_models.connect(func(ids: Array, title_text: String) -> void: act.emit("lineup_ids", [ids, title_text]))
	lp.close_requested.connect(func() -> void: act.emit("close", null))
	v.add_child(lp)
	lp.setup(id, start_tab)

# ---- interactive chronological timeline panel

func timeline_panel(initial_type: String = "all") -> void:
	var v := _new_panel("timeline", 0, Vector2(minf(980, root.size.x - 40), minf(660, root.size.y - 40)))
	var tp := TimelinePanel.new()
	tp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	tp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tp.goto_model.connect(func(mid: String) -> void: act.emit("goto", mid))
	tp.compare_model.connect(func(mid: String, with_idx: int, three_way: bool) -> void: act.emit("compare_id", [mid, with_idx, three_way]))
	tp.tree_model.connect(func(mid: String) -> void: act.emit("lineage_id", mid))
	tp.pick_model.connect(func(mid: String) -> void: act.emit("pick_id", mid))
	tp.lineup_models.connect(func(ids: Array, title_text: String) -> void: act.emit("lineup_ids", [ids, title_text]))
	tp.close_requested.connect(func() -> void: act.emit("close", null))
	v.add_child(tp)
	tp.setup(initial_type)

# ---- named collections & VRAM/disk budget manager

func collections_panel() -> void:
	var v := _new_panel("collections", 0, Vector2(minf(600, root.size.x - 40), minf(520, root.size.y - 40)))
	_head(v, Lib.t("المجموعات وميزانية الأداء", "Collections & Budget Meter"), "library")
	var bud := Lib.picks_budget()
	v.add_child(UiKit.figure(Lib.t("المعزولين دابا", "Current Picks"), UiKit.ltr("%d models" % int(bud.count))))
	v.add_child(UiKit.figure("VRAM", UiKit.ltr(Lib.mb(bud.vram)), UiKit.GOOD if bud.vram < 32.0 * 1048576.0 else UiKit.WARN))
	v.add_child(UiKit.figure(Lib.t("المثلثات", "Triangles"), UiKit.ltr(Lib.nice(bud.tris))))
	v.add_child(UiKit.figure(Lib.t("الحجم على القرص", "Disk Size"), UiKit.ltr(Lib.mb(bud.disk))))
	var sr := UiKit.row(6)
	var ne := LineEdit.new()
	ne.placeholder_text = Lib.t("سمية المجموعة (مثلاً: باقة الزومبي)", "Collection name (e.g. Mobile Zombie Cast)")
	ne.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sr.add_child(ne)
	sr.add_child(UiKit.button(Lib.t("حفظ", "Save"), func() -> void:
		if Lib.save_collection(ne.text):
			say(Lib.t("تحفظات المجموعة", "Saved collection"), 2.0)
			collections_panel()
		else:
			say(Lib.t("عزل شي موديلات وكتب سمية", "Pick models and enter a name"), 2.0), true))
	v.add_child(sr)
	v.add_child(UiKit.rule())
	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var box := UiKit.column(6)
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if Lib.collections.is_empty():
		box.add_child(UiKit.label(Lib.t("ما كاين حتى مجموعة محفوظة بعد.", "No saved collections yet."), 13, UiKit.SOFT))
	else:
		for cname: String in Lib.collections.keys():
			var c: Dictionary = Lib.collections[cname]
			var row := UiKit.row(6)
			var l := UiKit.label("%s (%d)" % [cname, c.get("ids", []).size()], 14, UiKit.TEXT, true)
			l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(l)
			row.add_child(UiKit.button(Lib.t("تحميل", "Load"), func() -> void:
				Lib.load_collection(cname, true)
				say(Lib.t("تحملات المجموعة", "Loaded " + cname), 2.0)
				collections_panel()))
			row.add_child(UiKit.button("Three.js", func() -> void:
				DisplayServer.clipboard_set("python3 library_tools/take.py ./assets --format threejs " + " ".join(PackedStringArray(c.get("ids", []))))
				say(Lib.t("تكوبا أمر Three.js", "Copied Three.js command"), 2.0)))
			row.add_child(UiKit.button("🗑", func() -> void:
				Lib.delete_collection(cname)
				collections_panel()))
			box.add_child(row)
	sc.add_child(box)
	v.add_child(sc)
