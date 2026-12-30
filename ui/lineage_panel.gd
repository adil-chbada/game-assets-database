class_name LineagePanel
extends VBoxContainer
## Interactive Model Tree, Origin Lines, and Style × Era Multiverse Matrix.

signal navigate(id: String)
signal goto_model(id: String)
signal pick_model(id: String)
signal lineup_models(ids: Array, title_text: String)
signal close_requested

var current_id := ""
var tab := "tree" # "tree" | "matrix" | "lines"
var _history: Array[String] = []
var _selected_concept := ""
var _selected_line := ""
var _content: ScrollContainer
var _tab_bar: HBoxContainer

func setup(id: String = "", start_tab: String = "tree") -> void:
	tab = start_tab
	if id != "" and Lib.models.has(id):
		current_id = id
	elif current_id == "" and not Lib.order.is_empty():
		current_id = "zombie_man" if Lib.models.has("zombie_man") else Lib.order[0]
	var node := Lib.lineage_of(current_id)
	var cs: Array = node.get("concepts", [])
	if _selected_concept == "" and not cs.is_empty():
		_selected_concept = String(cs[0])
	if _selected_line == "":
		_selected_line = String(node.get("line", ""))
	_rebuild()

func focus_model(id: String, record_history := true) -> void:
	if not Lib.models.has(id):
		return
	if record_history and current_id != "" and current_id != id:
		_history.append(current_id)
	current_id = id
	tab = "tree"
	var node := Lib.lineage_of(id)
	var cs: Array = node.get("concepts", [])
	if not cs.is_empty():
		_selected_concept = String(cs[0])
	_selected_line = String(node.get("line", ""))
	_rebuild()

func _rebuild() -> void:
	for c in get_children():
		remove_child(c)
		c.queue_free()
	add_theme_constant_override("separation", 8)
	# Top bar: Title + Tabs + Back + Close
	var head := UiKit.row(6)
	var ttl := UiKit.label(Lib.t("شجرة المودلز والعوالم", "Model Tree & Multiverse"), 20, UiKit.TEXT, true)
	ttl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(ttl)
	if not _history.is_empty() and tab == "tree":
		head.add_child(UiKit.button(Lib.t("‹ السابق", "‹ Back"), func() -> void:
			var prev: String = _history.pop_back()
			focus_model(prev, false)))
	head.add_child(UiKit.button(Lib.t("رجوع", "Close"), func() -> void: close_requested.emit()))
	add_child(head)

	_tab_bar = UiKit.row(6)
	for tpair: Array in [
		["tree", Lib.t("شجرة المودل", "Model Tree")],
		["matrix", Lib.t("مصفوفة العوالم والحقب", "Multiverse Matrix")],
		["lines", Lib.t("أشجار الأصول", "Origin Lines")],
	]:
		var key: String = tpair[0]
		var b := UiKit.button(tpair[1], func() -> void:
			tab = key
			_rebuild(), tab == key)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_tab_bar.add_child(b)
	add_child(_tab_bar)

	_content = ScrollContainer.new()
	_content.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_content.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var body := UiKit.column(10)
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	match tab:
		"tree": _build_tree_tab(body)
		"matrix": _build_matrix_tab(body)
		"lines": _build_lines_tab(body)
	_content.add_child(body)
	add_child(_content)

func _build_tree_tab(body: VBoxContainer) -> void:
	if current_id == "" or not Lib.models.has(current_id):
		body.add_child(UiKit.label(Lib.t("ما كاينش موديل محدد", "No model selected"), 15, UiKit.SOFT))
		return
	var d: Dictionary = Lib.models[current_id]
	var n := Lib.lineage_of(current_id)
	var line := Lib.line_info(String(n.get("line", "")))

	# 1. Hero summary card
	var hero_p := PanelContainer.new()
	hero_p.add_theme_stylebox_override("panel", UiKit.box(Color(1, 1, 1, 0.06), 10, 12, 10))
	var hr := UiKit.row(12)
	var tr := _thumb(current_id, Vector2(96, 96))
	hr.add_child(tr)
	var info := UiKit.column(4)
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.add_child(UiKit.label("%s  (%s)" % [Lib.display_name(current_id), UiKit.ltr(current_id)], 18, UiKit.TEXT, true))
	var meta_txt := "%s · %s · %s · %s" % [
		Lib.kind_map().get(d.kind, d.kind),
		Lib.style_map().get(d.style, d.style),
		Lib.era_map().get(d.era, d.era),
		UiKit.ltr("%.2fm · %d clips" % [float(d.height), d.clips.size()]),
	]
	info.add_child(UiKit.label(meta_txt, 13, UiKit.SOFT))
	if not line.is_empty():
		var lname := String(line.name_en) if Lib.is_en() else String(line.name_ar)
		var rig_tag := Lib.t(" · نفس الهيكل والحركات ✓", " · Shared Rig / Swappable Clips ✓") if bool(line.get("rig_shared", false)) else ""
		info.add_child(UiKit.label(Lib.t("السلسلة الأصلية: ", "Origin Line: ") + lname + rig_tag, 13, UiKit.GOOD if bool(line.get("rig_shared", false)) else UiKit.accent))
	var act_row := HFlowContainer.new()
	act_row.add_theme_constant_override("h_separation", 6)
	act_row.add_theme_constant_override("v_separation", 5)
	act_row.add_child(UiKit.button(Lib.t("سير ليه", "Go To"), func() -> void: goto_model.emit(current_id), true))
	act_row.add_child(UiKit.button(Lib.t("معزول ✓", "Picked ✓") if Lib.is_picked(current_id) else Lib.t("عزلو", "Pick"), func() -> void:
		pick_model.emit(current_id)
		_rebuild(), Lib.is_picked(current_id)))
	var fam_ids := Lib.family_lineup_ids(current_id, "family")
	if fam_ids.size() >= 2:
		act_row.add_child(UiKit.button(Lib.t("قارن العائلة 1:1 (%d)" % fam_ids.size(), "Lineup Family 1:1 (%d)" % fam_ids.size()), func() -> void:
			lineup_models.emit(fam_ids, Lib.t("عائلة ", "Family: ") + Lib.display_name(current_id))))
	var world_ids := Lib.family_lineup_ids(current_id, "worlds")
	if world_ids.size() >= 2:
		act_row.add_child(UiKit.button(Lib.t("قارن العوالم 1:1 (%d)" % world_ids.size(), "Lineup Worlds 1:1 (%d)" % world_ids.size()), func() -> void:
			lineup_models.emit(world_ids, Lib.t("نفس المعنى فـ عوالم خرى: ", "Cross-World: ") + Lib.display_name(current_id))))
	var era_ids := Lib.family_lineup_ids(current_id, "eras")
	if era_ids.size() >= 2:
		act_row.add_child(UiKit.button(Lib.t("قارن عبر الزمن (%d)" % era_ids.size(), "Lineup Eras (%d)" % era_ids.size()), func() -> void:
			lineup_models.emit(era_ids, Lib.t("عبر الحقب: ", "Across Eras: ") + Lib.display_name(current_id))))
	info.add_child(act_row)
	hr.add_child(info)
	hero_p.add_child(hr)
	body.add_child(hero_p)

	# 2. Ancestry & Derivation Branch (Origin -> Parent -> Self -> Derived Children)
	var parent_id := String(n.get("parent", ""))
	var children: Array = n.get("children", [])
	body.add_child(_sec_title(Lib.t("1. الأصل والفروع المباشرة (نفس الموديل المشتق)", "1. Origin & Direct Derivations (Same Base Mesh)")))
	var chain := HFlowContainer.new()
	chain.add_theme_constant_override("h_separation", 8)
	chain.add_theme_constant_override("v_separation", 6)
	if not line.is_empty():
		var lb := UiKit.button("🌲 " + (String(line.name_en) if Lib.is_en() else String(line.name_ar)) + " (%d)" % int(line.count), func() -> void:
			_selected_line = String(line.id)
			tab = "lines"
			_rebuild())
		chain.add_child(lb)
		chain.add_child(UiKit.label("→", 16, UiKit.SOFT, true))
	if parent_id != "" and Lib.models.has(parent_id):
		chain.add_child(_mini_card(parent_id, Lib.t("الأصل المباشر", "Parent")))
		chain.add_child(UiKit.label("→ (%s) →" % Lib.relation_label(String(n.get("parent_rel", ""))), 13, UiKit.accent, true))
	chain.add_child(_mini_card(current_id, Lib.t("★ الموديل الحالي", "★ Current"), true))
	if not children.is_empty():
		chain.add_child(UiKit.label("→", 16, UiKit.GOOD, true))
		for ch: Dictionary in children:
			var cid := String(ch.id)
			if Lib.models.has(cid):
				chain.add_child(_mini_card(cid, Lib.relation_label(String(ch.rel))))
	body.add_child(chain)

	# 2b. Version Evolution timeline
	var vers: Array = n.get("versions", [])
	if vers.size() > 1:
		var vr := HFlowContainer.new()
		vr.add_theme_constant_override("h_separation", 6)
		vr.add_theme_constant_override("v_separation", 4)
		vr.add_child(UiKit.label(Lib.t("تطور النسخ:", "Versions:"), 13, UiKit.SOFT, true))
		for i in vers.size():
			var vx: Dictionary = vers[i]
			var lbl := "%s (%s tris · %.1f MB)" % [String(vx.label), Lib.nice(float(vx.tris)), float(vx.vram_mb)]
			var vp := UiKit.label(lbl, 12, UiKit.GOOD if i == vers.size() - 1 else UiKit.TEXT)
			vp.add_theme_stylebox_override("normal", UiKit.box(Color(1, 1, 1, 0.08 if i == vers.size() - 1 else 0.04), 6, 8, 3))
			vr.add_child(vp)
			if i < vers.size() - 1:
				vr.add_child(UiKit.label("→", 13, UiKit.SOFT))
		body.add_child(vr)

	# 2c. Place Assembly Links (assembled_from / used_in_places)
	var af: Array = n.get("assembled_from", [])
	if not af.is_empty():
		body.add_child(UiKit.label(Lib.t("مبني من هاد الموديلات والأطقم (%d):" % af.size(), "Assembled from (%d models/kits):" % af.size()), 13, UiKit.SOFT, true))
		body.add_child(_chip_flow(af.slice(0, 18)))
	var uip: Array = n.get("used_in_places", [])
	if not uip.is_empty():
		body.add_child(UiKit.label(Lib.t("مستعمل فهاد المابات (%d):" % uip.size(), "Used in playable places (%d):" % uip.size()), 13, UiKit.SOFT, true))
		body.add_child(_chip_flow(uip))

	body.add_child(UiKit.rule())

	# 3. Cross-World / Cross-Style Twins (Same Meaning in Other Worlds)
	var cs_map: Dictionary = n.get("cross_style", {})
	var concepts: Array = n.get("concepts", [])
	var concept_names := PackedStringArray()
	for cid: String in concepts:
		var ci := Lib.concept_info(cid)
		if not ci.is_empty():
			concept_names.append(String(ci.name_en) if Lib.is_en() else String(ci.name_ar))
	var ctitle := Lib.t("2. نفس المعنى في عوالم وستايلات أخرى", "2. Same Meaning in Other Worlds / Styles")
	if not concept_names.is_empty():
		ctitle += "  [" + ", ".join(concept_names) + "]"
	body.add_child(_sec_title(ctitle))
	if cs_map.is_empty():
		body.add_child(UiKit.label(Lib.t("هاد المفهوم موجود غير فهاد الستايل حالياً.", "This concept currently exists only in this style."), 13, UiKit.SOFT))
	else:
		for st: String in ["realistic", "cartoon", "anime"]:
			if not cs_map.has(st):
				continue
			body.add_child(UiKit.label("• " + String(Lib.style_map().get(st, st)), 14, UiKit.accent, true))
			body.add_child(_card_flow(cs_map[st]))

	body.add_child(UiKit.rule())

	# 4. Cross-Era Evolution (Past <-> Present <-> Future)
	var ce_map: Dictionary = n.get("cross_era", {})
	body.add_child(_sec_title(Lib.t("3. نفس المعنى عبر الحقب الزمنية (الماضي ↔ الحاضر ↔ المستقبل)", "3. Same Meaning Across Time Eras (Past ↔ Present ↔ Future)")))
	if ce_map.is_empty():
		body.add_child(UiKit.label(Lib.t("ما كاينش نفس المفهوم فحقب زمنية أخرى حالياً.", "No counterparts in other time eras yet."), 13, UiKit.SOFT))
	else:
		for er: String in ["past", "present", "future"]:
			if not ce_map.has(er):
				continue
			body.add_child(UiKit.label("• " + String(Lib.era_map().get(er, er)), 14, UiKit.accent, true))
			body.add_child(_card_flow(ce_map[er]))

	body.add_child(UiKit.rule())

	# 5. Same-Line Siblings
	var sibs: Array = n.get("same_line", [])
	body.add_child(_sec_title(Lib.t("4. إخوة نفس السلسلة (نفس الـ Line / %d)" % sibs.size(), "4. Same-Line Siblings (%d)" % sibs.size())))
	if not sibs.is_empty():
		body.add_child(_card_flow(sibs))

func _build_matrix_tab(body: VBoxContainer) -> void:
	var concepts: Dictionary = Lib.lineage_data().get("concepts", {})
	var keys := concepts.keys()
	keys.sort_custom(func(a: String, b: String) -> bool: return int(concepts[a].count) > int(concepts[b].count))
	if _selected_concept == "" or not concepts.has(_selected_concept):
		_selected_concept = String(keys[0]) if not keys.is_empty() else ""

	var top := UiKit.row(8)
	top.add_child(UiKit.label(Lib.t("اختار المفهوم / الفئة:", "Choose Concept / Category:"), 14, UiKit.SOFT))
	var sel := OptionButton.new()
	sel.focus_mode = Control.FOCUS_NONE
	sel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for cid: String in keys:
		var ci: Dictionary = concepts[cid]
		var nm := String(ci.name_en) if Lib.is_en() else String(ci.name_ar)
		sel.add_item("%s (%d)" % [nm, int(ci.count)])
		sel.set_item_metadata(sel.item_count - 1, cid)
		if cid == _selected_concept:
			sel.select(sel.item_count - 1)
	sel.item_selected.connect(func(i: int) -> void:
		_selected_concept = String(sel.get_item_metadata(i))
		_rebuild())
	top.add_child(sel)
	body.add_child(top)

	if _selected_concept == "":
		return
	var ci: Dictionary = concepts[_selected_concept]
	var mat: Dictionary = ci.get("matrix", {})
	body.add_child(UiKit.label(Lib.t("الستايلات (الأعمدة) × الحقب الزمنية (السطور) — اضغط على أي موديل باش تشوف شجرتو", "Styles × Time Eras — click any model to inspect its tree"), 13, UiKit.SOFT))

	var grid := GridContainer.new()
	grid.columns = 4
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	for hdr: String in ["", Lib.style_map()["realistic"], Lib.style_map()["cartoon"], Lib.style_map()["anime"]]:
		var hl := UiKit.label(hdr, 14, UiKit.accent, true)
		hl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		grid.add_child(hl)

	for er: String in ["past", "present", "future", "any"]:
		var has_any := false
		for st: String in ["realistic", "cartoon", "anime"]:
			if not mat.get(st, {}).get(er, []).is_empty():
				has_any = true
		if er == "any" and not has_any:
			continue
		var el := UiKit.label(Lib.era_map()[er], 14, UiKit.TEXT, true)
		el.custom_minimum_size.x = 84
		grid.add_child(el)
		for st: String in ["realistic", "cartoon", "anime"]:
			var cell_p := PanelContainer.new()
			cell_p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			var list: Array = mat.get(st, {}).get(er, [])
			cell_p.add_theme_stylebox_override("panel", UiKit.box(Color(1, 1, 1, 0.06 if not list.is_empty() else 0.02), 8, 8, 6))
			if list.is_empty():
				cell_p.add_child(UiKit.label("—", 13, UiKit.SOFT))
			else:
				cell_p.add_child(_chip_flow(list.slice(0, 8)))
			grid.add_child(cell_p)
	body.add_child(grid)

func _build_lines_tab(body: VBoxContainer) -> void:
	var lines: Dictionary = Lib.lineage_data().get("lines", {})
	var keys := lines.keys()
	keys.sort_custom(func(a: String, b: String) -> bool: return int(lines[a].count) > int(lines[b].count))
	if _selected_line == "" or not lines.has(_selected_line):
		_selected_line = String(keys[0]) if not keys.is_empty() else ""

	var top := UiKit.row(8)
	top.add_child(UiKit.label(Lib.t("اختار الشجرة الأصلية:", "Choose Origin Line:"), 14, UiKit.SOFT))
	var sel := OptionButton.new()
	sel.focus_mode = Control.FOCUS_NONE
	sel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for lid: String in keys:
		var li: Dictionary = lines[lid]
		var nm := String(li.name_en) if Lib.is_en() else String(li.name_ar)
		var tag := " ★" if bool(li.get("rig_shared", false)) else ""
		sel.add_item("%s (%d)%s" % [nm, int(li.count), tag])
		sel.set_item_metadata(sel.item_count - 1, lid)
		if lid == _selected_line:
			sel.select(sel.item_count - 1)
	sel.item_selected.connect(func(i: int) -> void:
		_selected_line = String(sel.get_item_metadata(i))
		_rebuild())
	top.add_child(sel)
	body.add_child(top)

	if _selected_line == "":
		return
	var li: Dictionary = lines[_selected_line]
	var sub := "%d %s · %s" % [
		int(li.count),
		Lib.t("موديل", "models"),
		Lib.t("نفس الهيكل (الحركات متبادلة) ✓", "Shared Rig (Animations Swappable) ✓") if bool(li.get("rig_shared", false)) else Lib.t("مجموعة أصول مشتركة", "Shared Origin Family"),
	]
	body.add_child(UiKit.label(sub, 13, UiKit.GOOD if bool(li.get("rig_shared", false)) else UiKit.SOFT))

	# Show roots that have derived children first, then other roots
	var roots: Array = li.get("roots", []).duplicate()
	roots.sort_custom(func(a: String, b: String) -> bool:
		var ca: int = Lib.lineage_of(a).get("children", []).size()
		var cb: int = Lib.lineage_of(b).get("children", []).size()
		return ca > cb if ca != cb else a < b)

	var shown := 0
	for rid: String in roots:
		if not Lib.models.has(rid) or shown >= 45:
			continue
		shown += 1
		var rn := Lib.lineage_of(rid)
		var chs: Array = rn.get("children", [])
		var row := HFlowContainer.new()
		row.add_theme_constant_override("h_separation", 6)
		row.add_theme_constant_override("v_separation", 4)
		row.add_child(UiKit.button(Lib.display_name(rid), func() -> void: focus_model(rid), rid == current_id))
		if not chs.is_empty():
			row.add_child(UiKit.label("──▶", 13, UiKit.accent, true))
			for ch: Dictionary in chs:
				var cid := String(ch.id)
				if Lib.models.has(cid):
					row.add_child(UiKit.button("%s [%s]" % [Lib.display_name(cid), Lib.relation_label(String(ch.rel))], func() -> void: focus_model(cid)))
		body.add_child(row)

func _sec_title(t: String) -> Label:
	return UiKit.label(t, 15, UiKit.accent, true)

func _thumb(id: String, sz: Vector2) -> TextureRect:
	var tr := TextureRect.new()
	tr.custom_minimum_size = sz
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	var tp := "res://ui/thumbs/%s.webp" % id
	if ResourceLoader.exists(tp):
		tr.texture = load(tp)
	return tr

func _mini_card(id: String, badge: String, highlight := false) -> Control:
	var p := PanelContainer.new()
	p.custom_minimum_size = Vector2(126, 0)
	p.add_theme_stylebox_override("panel", UiKit.box(Color(UiKit.accent, 0.22) if highlight else Color(1, 1, 1, 0.055), 8, 6, 6))
	var v := UiKit.column(3)
	v.add_child(_thumb(id, Vector2(110, 70)))
	var l := UiKit.label(Lib.display_name(id), 12, UiKit.TEXT, true)
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	v.add_child(l)
	var b := UiKit.label(badge, 11, UiKit.GOOD if highlight else UiKit.SOFT)
	b.clip_text = true
	v.add_child(b)
	if not highlight:
		v.add_child(UiKit.button(Lib.t("افتح الشجرة", "Tree"), func() -> void: focus_model(id)))
	p.add_child(v)
	return p

func _card_flow(ids: Array) -> HFlowContainer:
	var f := HFlowContainer.new()
	f.add_theme_constant_override("h_separation", 6)
	f.add_theme_constant_override("v_separation", 6)
	for x: Variant in ids:
		var mid := String(x)
		if not Lib.models.has(mid):
			continue
		var d: Dictionary = Lib.models[mid]
		var badge := "%s · %s" % [Lib.style_map().get(d.style, d.style), Lib.era_map().get(d.era, d.era)]
		f.add_child(_mini_card(mid, badge))
	return f

func _chip_flow(ids: Array) -> HFlowContainer:
	var f := HFlowContainer.new()
	f.add_theme_constant_override("h_separation", 5)
	f.add_theme_constant_override("v_separation", 5)
	for x: Variant in ids:
		var mid := String(x)
		if not Lib.models.has(mid):
			continue
		f.add_child(UiKit.button(Lib.display_name(mid), func() -> void: focus_model(mid), mid == current_id))
	return f
