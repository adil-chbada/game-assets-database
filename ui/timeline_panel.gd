class_name TimelinePanel
extends VBoxContainer
## Chronological Activity Timeline of newly added models and version updates across Kawakib.

signal goto_model(id: String)
signal compare_model(id: String, with_idx: int, three_way: bool)
signal tree_model(id: String)
signal pick_model(id: String)
signal lineup_models(ids: Array, title_text: String)
signal close_requested

var filter_type := "all" # "all" | "added" | "updated" | "latest"
var filter_date := ""
var filter_style := ""
var filter_kind := ""
var filter_text := ""
var _shown := 0
var _filtered: Array = []
var _list_box: VBoxContainer
var _scroll: ScrollContainer
var _count_lbl: Label
var _last_day_header := ""

func setup(initial_type: String = "all") -> void:
	filter_type = initial_type
	_rebuild()

func _rebuild() -> void:
	for c in get_children():
		remove_child(c)
		c.queue_free()
	add_theme_constant_override("separation", 8)
	var tl := Lib.timeline_data()
	var days: Array = tl.get("days", [])
	var latest_dt := String(tl.get("latest_date", ""))

	# Header bar
	var head := UiKit.row(6)
	var ttl := UiKit.label(Lib.t("الخط الزمني للمودلز (جديد وتحديثات)", "Model Activity Timeline (Added & Updated)"), 20, UiKit.TEXT, true)
	ttl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(ttl)
	# Quick 1:1 Lineup of latest updated models
	var recent_ids: Array[String] = []
	for ev: Dictionary in tl.get("events", []):
		var eid := String(ev.id)
		if String(ev.date) == latest_dt and ev.type == "updated" and Lib.models.has(eid) and not Lib.is_set(eid) and not eid in recent_ids:
			recent_ids.append(eid)
			if recent_ids.size() >= 6:
				break
	if recent_ids.size() >= 2:
		head.add_child(UiKit.button(Lib.t("قارن آخر التحديثات 1:1", "Lineup Latest Updates"), func() -> void:
			lineup_models.emit(recent_ids, Lib.t("آخر الموديلات المحسّنة (%s)" % latest_dt, "Latest Improved Models (%s)" % latest_dt))))
	head.add_child(UiKit.button(Lib.t("رجوع", "Close"), func() -> void: close_requested.emit()))
	add_child(head)

	# Filter chips row
	var f1 := UiKit.row(6)
	for pair: Array in [
		["all", Lib.t("الكل", "All")],
		["latest", Lib.t("⚡ آخر يوم (%s)" % latest_dt, "⚡ Latest (%s)" % latest_dt)],
		["updated", Lib.t("🔧 تحسّنو / Updated", "🔧 Updated")],
		["added", Lib.t("✨ تزادو / Added", "✨ Added")],
	]:
		var key: String = pair[0]
		f1.add_child(UiKit.button(pair[1], func() -> void:
			filter_type = key
			if key == "latest":
				filter_date = latest_dt
			elif filter_date == latest_dt and key != "latest":
				filter_date = ""
			_rebuild(), filter_type == key))
	_count_lbl = UiKit.label("", 13, UiKit.SOFT)
	_count_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_count_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	f1.add_child(_count_lbl)
	add_child(f1)

	# Dropdowns + Search row
	var f2 := UiKit.row(6)
	var dsel := OptionButton.new()
	dsel.focus_mode = Control.FOCUS_NONE
	dsel.add_item(Lib.t("كل التواريخ", "All Dates"))
	dsel.set_item_metadata(0, "")
	for dy: Dictionary in days:
		var dt := String(dy.date)
		dsel.add_item("%s (+%d / 🔧%d)" % [dt, int(dy.added), int(dy.updated)])
		dsel.set_item_metadata(dsel.item_count - 1, dt)
		if dt == filter_date:
			dsel.select(dsel.item_count - 1)
	dsel.item_selected.connect(func(i: int) -> void:
		filter_date = String(dsel.get_item_metadata(i))
		if filter_type == "latest" and filter_date != latest_dt:
			filter_type = "all"
		_apply_filters())
	f2.add_child(dsel)

	var ssel := OptionButton.new()
	ssel.focus_mode = Control.FOCUS_NONE
	ssel.add_item(Lib.t("كل الستيلات", "All Styles"))
	ssel.set_item_metadata(0, "")
	for k: String in Lib.style_map():
		ssel.add_item(Lib.style_map()[k])
		ssel.set_item_metadata(ssel.item_count - 1, k)
		if k == filter_style:
			ssel.select(ssel.item_count - 1)
	ssel.item_selected.connect(func(i: int) -> void:
		filter_style = String(ssel.get_item_metadata(i))
		_apply_filters())
	f2.add_child(ssel)

	var ksel := OptionButton.new()
	ksel.focus_mode = Control.FOCUS_NONE
	ksel.add_item(Lib.t("كل الأنواع", "All Kinds"))
	ksel.set_item_metadata(0, "")
	for k: String in Lib.kind_map():
		ksel.add_item(Lib.kind_map()[k])
		ksel.set_item_metadata(ksel.item_count - 1, k)
		if k == filter_kind:
			ksel.select(ksel.item_count - 1)
	ksel.item_selected.connect(func(i: int) -> void:
		filter_kind = String(ksel.get_item_metadata(i))
		_apply_filters())
	f2.add_child(ksel)

	var sr := LineEdit.new()
	sr.placeholder_text = Lib.t("قلب بالسمية أو التغيير...", "Search model or change...")
	sr.text = filter_text
	sr.clear_button_enabled = true
	sr.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sr.text_changed.connect(func(t: String) -> void:
		filter_text = t
		_apply_filters())
	f2.add_child(sr)
	add_child(f2)

	# Scrollable feed
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_list_box = UiKit.column(8)
	_list_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(_list_box)
	var bar := _scroll.get_v_scroll_bar()
	bar.value_changed.connect(func(at: float) -> void:
		if at + bar.page > bar.max_value - 450.0 and _shown < _filtered.size():
			_append_more())
	add_child(_scroll)
	_apply_filters()

func _apply_filters() -> void:
	var tl := Lib.timeline_data()
	var latest_dt := String(tl.get("latest_date", ""))
	var q := filter_text.strip_edges().to_lower()
	_filtered.clear()
	for ev: Dictionary in tl.get("events", []):
		if filter_type == "added" and ev.type != "added":
			continue
		if filter_type == "updated" and ev.type != "updated":
			continue
		if filter_type == "latest" and String(ev.date) != latest_dt:
			continue
		if filter_date != "" and String(ev.date) != filter_date:
			continue
		if filter_style != "" and String(ev.style) != filter_style:
			continue
		if filter_kind != "" and String(ev.kind) != filter_kind:
			continue
		if q != "":
			var hay := ("%s %s %s %s %s" % [ev.id, ev.name_en, ev.name_ar, ev.label, " ".join(PackedStringArray(ev.get("changes", [])))]).to_lower()
			if not (q in hay):
				continue
		_filtered.append(ev)
	_count_lbl.text = Lib.t("%d حدث" % _filtered.size(), "%d events" % _filtered.size())
	for c in _list_box.get_children():
		_list_box.remove_child(c)
		c.queue_free()
	_shown = 0
	_last_day_header = ""
	_scroll.scroll_vertical = 0
	if _filtered.is_empty():
		_list_box.add_child(UiKit.label(Lib.t("ما كاين حتى حدث بهاد الفلتر.", "No timeline events match."), 14, UiKit.SOFT))
		return
	_append_more()

func _append_more() -> void:
	var days_map := {}
	for dy: Dictionary in Lib.timeline_data().get("days", []):
		days_map[String(dy.date)] = dy
	var end_i := mini(_shown + 30, _filtered.size())
	for i in range(_shown, end_i):
		var ev: Dictionary = _filtered[i]
		var dt := String(ev.date)
		if dt != _last_day_header:
			_last_day_header = dt
			var dy: Dictionary = days_map.get(dt, {})
			var hdr := PanelContainer.new()
			hdr.add_theme_stylebox_override("panel", UiKit.box(Color(UiKit.accent, 0.16), 8, 10, 5))
			var htxt := "📅 %s   ·   +%d %s   ·   🔧 %d %s" % [
				dt,
				int(dy.get("added", 0)), Lib.t("جديد", "added"),
				int(dy.get("updated", 0)), Lib.t("تحديث", "updated"),
			]
			hdr.add_child(UiKit.label(htxt, 14, UiKit.accent, true))
			_list_box.add_child(hdr)
		_list_box.add_child(_event_card(ev))
	_shown = end_i

func _event_card(ev: Dictionary) -> Control:
	var mid := String(ev.id)
	var is_upd := String(ev.type) == "updated"
	var p := PanelContainer.new()
	var border_col := Color(UiKit.GOOD, 0.12) if is_upd else Color(Color("#62c8f5"), 0.10)
	p.add_theme_stylebox_override("panel", UiKit.box(border_col, 10, 10, 8))
	var row := UiKit.row(10)

	var tr := TextureRect.new()
	tr.custom_minimum_size = Vector2(68, 68)
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	var tp := "res://ui/thumbs/%s.webp" % mid
	if ResourceLoader.exists(tp):
		tr.texture = load(tp)
	row.add_child(tr)

	var info := UiKit.column(3)
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var top := UiKit.row(8)
	var badge_txt := Lib.t("🔧 تحديث v%d" % int(ev.version), "🔧 UPDATED v%d" % int(ev.version)) if is_upd else Lib.t("✨ جديد", "✨ NEW")
	var badge := UiKit.label(badge_txt, 12, UiKit.GOOD if is_upd else Color("#62c8f5"), true)
	top.add_child(badge)
	var nm := Lib.display_name(mid) if Lib.models.has(mid) else String(ev.name_en)
	top.add_child(UiKit.label("%s (%s)" % [nm, UiKit.ltr(mid)], 15, UiKit.TEXT, true))
	info.add_child(top)

	var meta := "%s · %s · %s · %s" % [
		Lib.kind_map().get(String(ev.kind), String(ev.kind)),
		Lib.style_map().get(String(ev.style), String(ev.style)),
		Lib.era_map().get(String(ev.era), String(ev.era)),
		String(ev.label),
	]
	if is_upd and ev.has("prev_vram_mb"):
		meta += " · " + UiKit.ltr("%s→%s tris · %.1f→%.1f MB" % [Lib.nice(float(ev.prev_tris)), Lib.nice(float(ev.tris)), float(ev.prev_vram_mb), float(ev.vram_mb)])
	else:
		meta += " · " + UiKit.ltr("%s tris · %.1f MB" % [Lib.nice(float(ev.tris)), float(ev.vram_mb)])
	info.add_child(UiKit.label(meta, 12, UiKit.SOFT))

	var chs: Array = ev.get("changes", [])
	if not chs.is_empty():
		var shown_ch := PackedStringArray()
		for k in mini(chs.size(), 2):
			shown_ch.append("• " + String(chs[k]))
		info.add_child(UiKit.wrap("  ".join(shown_ch), 12, UiKit.TEXT))

	# Full Version Track Strip: Original (v0) -> Before (v_prev) -> After / New (v_cur)
	var chain: Array = ev.get("versions_chain", [])
	if not chain.is_empty():
		var vstrip := HFlowContainer.new()
		vstrip.add_theme_constant_override("h_separation", 5)
		vstrip.add_theme_constant_override("v_separation", 3)
		for ci: Dictionary in chain:
			var cidx := int(ci.idx)
			var is_cur := cidx == int(ev.get("ver_idx", 0))
			var is_latest := cidx == chain.size() - 1
			var role := ""
			if cidx == 0 and chain.size() > 1:
				role = Lib.t("الأصلية", "Original")
			elif is_upd and cidx == int(ev.get("ver_idx", 0)) - 1:
				role = Lib.t("قبل التحديث", "Before")
			elif is_upd and is_cur:
				role = Lib.t("بعد التحديث", "After")
			elif not is_upd and cidx == 0:
				role = Lib.t("جديد", "New")
			elif is_latest:
				role = Lib.t("الحالية", "Current")
			else:
				role = "v%d" % int(ci.v)
			var disk_mark := "" if bool(ci.get("on_disk", false)) else " (—)"
			var txt := "%s v%d (%s · %.1fMB)%s" % [role, int(ci.v), Lib.nice(float(ci.tris)), float(ci.vram_mb), disk_mark]
			var col := UiKit.GOOD if is_cur and is_upd else (Color("#62c8f5") if is_cur else (UiKit.TEXT if bool(ci.get("on_disk", false)) else UiKit.SOFT))
			var pill := UiKit.label(txt, 11, col, is_cur)
			pill.add_theme_stylebox_override("normal", UiKit.box(Color(1, 1, 1, 0.11 if is_cur else 0.04), 6, 7, 2))
			vstrip.add_child(pill)
			if cidx < chain.size() - 1:
				vstrip.add_child(UiKit.label("→", 11, UiKit.SOFT))
		info.add_child(vstrip)
	row.add_child(info)

	# Action buttons column (Before/After, Original/After, 3-Way, Go, Tree, Pick)
	var acts := UiKit.column(4)
	if Lib.models.has(mid):
		var d: Dictionary = Lib.models[mid]
		if d.versions.size() > 1 and not Lib.is_set(mid):
			var avail := Lib.available_older_versions(mid)
			var prev_idx := maxi(0, int(ev.get("ver_idx", d.versions.size() - 1)) - 1)
			if avail.size() >= 2:
				acts.add_child(UiKit.button(Lib.t("3 نسخ (أصل|قبل|بعد)", "3-Way (Orig|Prev|New)"), func() -> void: compare_model.emit(mid, 0, true), true))
			var cmp_row := UiKit.row(4)
			cmp_row.add_child(UiKit.button(Lib.t("قبل ↔ بعد", "Before↔After"), func() -> void: compare_model.emit(mid, prev_idx, false), is_upd and avail.size() < 2))
			if 0 in avail and prev_idx != 0:
				cmp_row.add_child(UiKit.button(Lib.t("الأصلية ↔ دابا", "Orig↔Now"), func() -> void: compare_model.emit(mid, 0, false)))
			acts.add_child(cmp_row)
		var b2 := UiKit.row(4)
		b2.add_child(UiKit.button(Lib.t("شوف الجديد", "Inspect") if not is_upd else Lib.t("سير", "Go"), func() -> void: goto_model.emit(mid), not is_upd))
		b2.add_child(UiKit.button(Lib.t("شجرة", "Tree"), func() -> void: tree_model.emit(mid)))
		b2.add_child(UiKit.button("✓" if Lib.is_picked(mid) else "+", func() -> void:
			pick_model.emit(mid)
			_apply_filters(), Lib.is_picked(mid)))
		acts.add_child(b2)
	row.add_child(acts)
	p.add_child(row)
	return p
