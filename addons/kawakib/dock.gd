@tool
extends VBoxContainer
## Kawakib Editor Dock v2:
## Browse & filter 651+ tagged 3D models, inspect Model Tree & Cross-World/Era Swaps,
## view the Activity Timeline, import via take.py, and drop models directly into the active 3D scene!

const DEFAULT_ROOT := "/data/code/devit/kawakib"

var _root_edit: LineEdit
var _tabs: TabContainer
var _search: LineEdit
var _style_btn: OptionButton
var _kind_btn: OptionButton
var _tag_btn: OptionButton
var _list: ItemList
var _info: RichTextLabel
var _tl_list: ItemList
var _tl_filter: OptionButton
var _tree_info: RichTextLabel
var _swap_style: OptionButton
var _swap_era: OptionButton
var _swap_list: ItemList
var _status: Label

var _tags_data: Dictionary = {}
var _lineage_data: Dictionary = {}
var _timeline_data: Dictionary = {}
var _shown_ids: Array[String] = []
var _tl_ids: Array[String] = []
var _swap_ids: Array[String] = []

func _ready() -> void:
	add_theme_constant_override("separation", 6)
	var top := HBoxContainer.new()
	_root_edit = LineEdit.new()
	_root_edit.text = DEFAULT_ROOT
	_root_edit.placeholder_text = "Path to Kawakib repo"
	_root_edit.size_flags_horizontal = SIZE_EXPAND_FILL
	top.add_child(_root_edit)
	var reload_btn := Button.new()
	reload_btn.text = "Reload"
	reload_btn.pressed.connect(_load_all)
	top.add_child(reload_btn)
	add_child(top)

	_tabs = TabContainer.new()
	_tabs.size_flags_vertical = SIZE_EXPAND_FILL
	add_child(_tabs)

	# ---- Tab 1: Browse & Import ----
	var t_browse := VBoxContainer.new()
	t_browse.name = "Browse"
	t_browse.add_theme_constant_override("separation", 5)
	_search = LineEdit.new()
	_search.placeholder_text = "Search name, id, or tag (zombie, drivable, boss)..."
	_search.clear_button_enabled = true
	_search.text_changed.connect(func(_t: String) -> void: _refresh_browse())
	t_browse.add_child(_search)

	var filters := HBoxContainer.new()
	_style_btn = OptionButton.new()
	_style_btn.size_flags_horizontal = SIZE_EXPAND_FILL
	for s: String in ["All styles", "realistic", "cartoon", "anime"]:
		_style_btn.add_item(s)
	_style_btn.item_selected.connect(func(_i: int) -> void: _refresh_browse())
	filters.add_child(_style_btn)

	_kind_btn = OptionButton.new()
	_kind_btn.size_flags_horizontal = SIZE_EXPAND_FILL
	for k: String in ["All kinds", "people", "animals", "creatures", "machines", "vehicles", "props", "buildings", "nature", "kits", "places"]:
		_kind_btn.add_item(k)
	_kind_btn.item_selected.connect(func(_i: int) -> void: _refresh_browse())
	filters.add_child(_kind_btn)

	_tag_btn = OptionButton.new()
	_tag_btn.size_flags_horizontal = SIZE_EXPAND_FILL
	_tag_btn.add_item("All tags")
	_tag_btn.item_selected.connect(func(_i: int) -> void: _refresh_browse())
	filters.add_child(_tag_btn)
	t_browse.add_child(filters)

	_list = ItemList.new()
	_list.size_flags_vertical = SIZE_EXPAND_FILL
	_list.fixed_icon_size = Vector2i(36, 36)
	_list.item_selected.connect(_on_select_browse)
	t_browse.add_child(_list)

	_info = RichTextLabel.new()
	_info.custom_minimum_size.y = 78
	_info.bbcode_enabled = true
	t_browse.add_child(_info)
	_tabs.add_child(t_browse)

	# ---- Tab 2: Timeline ----
	var t_tl := VBoxContainer.new()
	t_tl.name = "Timeline"
	t_tl.add_theme_constant_override("separation", 5)
	_tl_filter = OptionButton.new()
	for opt: String in ["All events", "Updated only", "Added only"]:
		_tl_filter.add_item(opt)
	_tl_filter.item_selected.connect(func(_i: int) -> void: _refresh_timeline())
	t_tl.add_child(_tl_filter)
	_tl_list = ItemList.new()
	_tl_list.size_flags_vertical = SIZE_EXPAND_FILL
	_tl_list.item_selected.connect(func(i: int) -> void:
		if i < _tl_ids.size(): _inspect_in_tree(_tl_ids[i]))
	t_tl.add_child(_tl_list)
	_tabs.add_child(t_tl)

	# ---- Tab 3: Tree & Swap ----
	var t_tree := VBoxContainer.new()
	t_tree.name = "Tree & Swap"
	t_tree.add_theme_constant_override("separation", 5)
	_tree_info = RichTextLabel.new()
	_tree_info.custom_minimum_size.y = 115
	_tree_info.bbcode_enabled = true
	_tree_info.text = "Select a model in Browse or Timeline to inspect its Origin Line, Derived Children, and Cross-World Equivalents."
	t_tree.add_child(_tree_info)

	var sw_row := HBoxContainer.new()
	_swap_style = OptionButton.new()
	_swap_style.size_flags_horizontal = SIZE_EXPAND_FILL
	for s: String in ["Any style", "realistic", "cartoon", "anime"]:
		_swap_style.add_item(s)
	_swap_style.item_selected.connect(func(_i: int) -> void: _refresh_swaps(_current_id()))
	sw_row.add_child(_swap_style)
	_swap_era = OptionButton.new()
	_swap_era.size_flags_horizontal = SIZE_EXPAND_FILL
	for e: String in ["Any era", "past", "present", "future"]:
		_swap_era.add_item(e)
	_swap_era.item_selected.connect(func(_i: int) -> void: _refresh_swaps(_current_id()))
	sw_row.add_child(_swap_era)
	t_tree.add_child(sw_row)

	_swap_list = ItemList.new()
	_swap_list.size_flags_vertical = SIZE_EXPAND_FILL
	_swap_list.item_activated.connect(func(i: int) -> void:
		if i < _swap_ids.size(): _inspect_in_tree(_swap_ids[i]))
	t_tree.add_child(_swap_list)
	_tabs.add_child(t_tree)

	# ---- Shared Action Bar ----
	var actions := HBoxContainer.new()
	var imp := Button.new()
	imp.text = "Import"
	imp.size_flags_horizontal = SIZE_EXPAND_FILL
	imp.pressed.connect(func() -> void: _import_id(_current_id(), false))
	actions.add_child(imp)

	var drop := Button.new()
	drop.text = "Drop in 3D Scene"
	drop.size_flags_horizontal = SIZE_EXPAND_FILL
	drop.pressed.connect(func() -> void: _import_id(_current_id(), true))
	actions.add_child(drop)

	var cp := Button.new()
	cp.text = "Copy res://"
	cp.pressed.connect(_copy_path)
	actions.add_child(cp)
	add_child(actions)

	_status = Label.new()
	_status.text = "Ready"
	add_child(_status)

	_load_all()

var _focused_id := ""

func _current_id() -> String:
	if _tabs.current_tab == 0:
		var sel := _list.get_selected_items()
		if not sel.is_empty() and sel[0] < _shown_ids.size():
			return _shown_ids[sel[0]]
	elif _tabs.current_tab == 1:
		var sel := _tl_list.get_selected_items()
		if not sel.is_empty() and sel[0] < _tl_ids.size():
			return _tl_ids[sel[0]]
	elif _tabs.current_tab == 2:
		var sel := _swap_list.get_selected_items()
		if not sel.is_empty() and sel[0] < _swap_ids.size():
			return _swap_ids[sel[0]]
	return _focused_id

func _read_json(rel: String) -> Dictionary:
	var p := _root_edit.text.strip_edges().path_join(rel)
	if not FileAccess.file_exists(p):
		return {}
	var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(p))
	return v if v is Dictionary else {}

func _load_all() -> void:
	_tags_data = _read_json("model_library/tags.json")
	_lineage_data = _read_json("model_library/lineage.json")
	_timeline_data = _read_json("model_library/timeline.json")
	if _tags_data.is_empty():
		_status.text = "tags.json not found at " + _root_edit.text
		return
	_tag_btn.clear()
	_tag_btn.add_item("All tags")
	var tax: Dictionary = _tags_data.get("taxonomy", {})
	for cat: String in ["genre", "role", "biome", "capability"]:
		for tg: String in tax.get(cat, []):
			_tag_btn.add_item(tg)
	_refresh_browse()
	_refresh_timeline()
	_status.text = "Kawakib v%s: %d models · %d events" % [
		String(_tags_data.get("version", "1.5")),
		int(_tags_data.get("model_count", 0)),
		int(_timeline_data.get("event_count", 0)),
	]

func _refresh_browse() -> void:
	_list.clear()
	_shown_ids.clear()
	var models: Dictionary = _tags_data.get("models", {})
	var q := _search.text.strip_edges().to_lower()
	var want_style := "" if _style_btn.selected <= 0 else _style_btn.get_item_text(_style_btn.selected)
	var want_kind := "" if _kind_btn.selected <= 0 else _kind_btn.get_item_text(_kind_btn.selected)
	var want_tag := "" if _tag_btn.selected <= 0 else _tag_btn.get_item_text(_tag_btn.selected)
	var ids := models.keys()
	ids.sort()
	var root_dir := _root_edit.text.strip_edges()
	for id: String in ids:
		var d: Dictionary = models[id]
		if want_style != "" and d.style != want_style: continue
		if want_kind != "" and d.kind != want_kind: continue
		if want_tag != "" and not want_tag in d.tags: continue
		if q != "":
			var hay := ("%s %s %s %s" % [id, d.name_en, d.name_ar, " ".join(PackedStringArray(d.tags))]).to_lower()
			var ok := true
			for word in q.split(" ", false):
				if not word in hay:
					ok = false
					break
			if not ok: continue
		_shown_ids.append(id)
		var icon: Texture2D = null
		var tp := root_dir.path_join("ui/thumbs/%s.webp" % id)
		if FileAccess.file_exists(tp) and _shown_ids.size() <= 100:
			var img := Image.load_from_file(tp)
			if img:
				icon = ImageTexture.create_from_image(img)
		_list.add_item("%s  [%s · %s · %.1f MB]" % [id, d.style, d.kind, float(d.vram_mb)], icon)

func _refresh_timeline() -> void:
	_tl_list.clear()
	_tl_ids.clear()
	var mode := _tl_filter.selected # 0 all, 1 updated, 2 added
	for ev: Dictionary in _timeline_data.get("events", []):
		if mode == 1 and ev.type != "updated": continue
		if mode == 2 and ev.type != "added": continue
		_tl_ids.append(String(ev.id))
		var tag := "UPD v%d" % int(ev.version) if ev.type == "updated" else "NEW v%d" % int(ev.version)
		_tl_list.add_item("[%s] %s · %s (%s/%s)" % [String(ev.date), tag, String(ev.id), String(ev.style), String(ev.era)])
		if _tl_ids.size() >= 150:
			break

func _on_select_browse(_idx: int) -> void:
	var id := _current_id()
	if id == "":
		return
	_focused_id = id
	var d: Dictionary = _tags_data.models[id]
	var clips: Array = d.get("clips", [])
	_info.text = "[b]%s[/b] (%s)\n%d tris · %.2f MB VRAM · %.2f m · %s\nClips (%d): %s" % [
		d.name_en, id, int(d.tris), float(d.vram_mb), float(d.height), d.licence,
		clips.size(), ", ".join(PackedStringArray(clips.slice(0, 8))),
	]
	_inspect_in_tree(id)

func _inspect_in_tree(id: String) -> void:
	_focused_id = id
	var n: Dictionary = _lineage_data.get("nodes", {}).get(id, {})
	if n.is_empty():
		return
	var li: Dictionary = _lineage_data.get("lines", {}).get(String(n.get("line", "")), {})
	var lines_txt := PackedStringArray([
		"[b]%s[/b] · Origin: %s%s" % [id, String(li.get("name_en", "")), " (Shared Rig ✓)" if bool(li.get("rig_shared", false)) else ""],
	])
	if String(n.get("parent", "")) != "":
		lines_txt.append("Parent: %s (%s)" % [n.parent, n.parent_rel])
	var chs: Array = n.get("children", [])
	if not chs.is_empty():
		lines_txt.append("Derived: " + ", ".join(PackedStringArray(chs.map(func(c: Dictionary) -> String: return "%s[%s]" % [c.id, c.rel]))))
	var cs: Dictionary = n.get("cross_style", {})
	if not cs.is_empty():
		lines_txt.append("Other Worlds: " + ", ".join(PackedStringArray(cs.keys())))
	var ce: Dictionary = n.get("cross_era", {})
	if not ce.is_empty():
		lines_txt.append("Other Eras: " + ", ".join(PackedStringArray(ce.keys())))
	_tree_info.text = "\n".join(lines_txt)
	_refresh_swaps(id)

func _refresh_swaps(id: String) -> void:
	_swap_list.clear()
	_swap_ids.clear()
	if id == "":
		return
	var n: Dictionary = _lineage_data.get("nodes", {}).get(id, {})
	var models: Dictionary = _tags_data.get("models", {})
	var want_st := "" if _swap_style.selected <= 0 else _swap_style.get_item_text(_swap_style.selected)
	var want_er := "" if _swap_era.selected <= 0 else _swap_era.get_item_text(_swap_era.selected)
	var cand := {}
	for c: String in n.get("concepts", []):
		for x: String in _lineage_data.get("concepts", {}).get(c, {}).get("members", []):
			cand[x] = true
	for x: String in n.get("same_line", []):
		cand[x] = true
	cand.erase(id)
	for x: String in cand.keys():
		if not models.has(x): continue
		var d: Dictionary = models[x]
		if want_st != "" and d.style != want_st: continue
		if want_er != "" and d.era != want_er: continue
		_swap_ids.append(x)
		_swap_list.add_item("%s  [%s · %s · %s]" % [x, d.style, d.era, d.kind])

func _copy_path() -> void:
	var id := _current_id()
	if id == "" or not _tags_data.get("models", {}).has(id):
		return
	var d: Dictionary = _tags_data.models[id]
	var p := "res://model_library/%s/%s.tscn" % [d.path, id] if d.kind != "kits" else "res://model_library/%s/pieces/" % d.path
	DisplayServer.clipboard_set(p)
	_status.text = "Copied " + p

func _import_id(id: String, drop_into_scene: bool) -> void:
	if id == "" or not _tags_data.get("models", {}).has(id):
		return
	var d: Dictionary = _tags_data.models[id]
	var scene_res := "res://model_library/%s/%s.tscn" % [d.path, id]
	if not ResourceLoader.exists(scene_res):
		var take_py := _root_edit.text.strip_edges().path_join("library_tools/take.py")
		var proj := ProjectSettings.globalize_path("res://")
		var out := []
		var rc := OS.execute("python3", [take_py, proj, id], out, true)
		if rc != 0:
			_status.text = "Import failed (rc=%d)" % rc
			return
		if Engine.is_editor_hint():
			EditorInterface.get_resource_filesystem().scan()
	_status.text = "Imported '%s'" % id
	if drop_into_scene and d.kind != "kits" and Engine.is_editor_hint() and ResourceLoader.exists(scene_res):
		var root := EditorInterface.get_edited_scene_root()
		if root == null:
			_status.text = "Open a 3D scene first to drop '%s'" % id
			return
		var ps := load(scene_res) as PackedScene
		if ps:
			var inst := ps.instantiate()
			root.add_child(inst)
			inst.owner = root
			_status.text = "Dropped '%s' into %s!" % [id, root.name]
