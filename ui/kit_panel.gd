class_name KitPanel
extends RefCounted
## Modular UI builder for KitView & Grid-Snap Prefab Composer (extracted from ui/hud.gd).

static func build(v: VBoxContainer, view: KitView, emit_act: Callable) -> void:
	var sr := LineEdit.new()
	sr.placeholder_text = Lib.t("قلب على قطعة وسط الطقم", "Search pieces in kit")
	sr.text = view.filter_text
	sr.clear_button_enabled = true
	sr.text_submitted.connect(func(s: String) -> void:
		emit_act.call("kit_filter", s)
		sr.release_focus())
	v.add_child(sr)
	var nav := UiKit.row(6)
	nav.add_child(UiKit.button("‹", func() -> void: emit_act.call("kit_step", -1)))
	var sel := OptionButton.new()
	sel.focus_mode = Control.FOCUS_NONE
	sel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for i in view.filtered.size():
		sel.add_item(UiKit.ltr("%d. %s" % [i + 1, str(view.filtered[i].id)]))
	if not view.filtered.is_empty():
		sel.select(view.at)
	sel.item_selected.connect(func(i: int) -> void: emit_act.call("kit_pick_idx", i))
	nav.add_child(sel)
	nav.add_child(UiKit.button("›", func() -> void: emit_act.call("kit_step", 1)))
	v.add_child(nav)
	var p := view.current_piece()
	if not p.is_empty():
		var sz: Array = p.get("size", [0, 0, 0])
		v.add_child(UiKit.figure(Lib.t("القطعة", "Piece"), UiKit.ltr(view.current_spec())))
		v.add_child(UiKit.figure(Lib.t("القياس (متر)", "Size (m)"), UiKit.ltr("%.2f × %.2f × %.2f" % [float(sz[0]), float(sz[1]), float(sz[2])])))
		v.add_child(UiKit.figure(Lib.t("العدد", "Index"), UiKit.ltr("%d / %d" % [view.at + 1, view.filtered.size()])))
		var picked := Lib.is_piece_picked(view.current_spec())
		var ah := UiKit.row(6)
		var pb := UiKit.button(Lib.t("معزولة", "Picked") if picked else Lib.t("عزل القطعة", "Pick piece"), func() -> void: emit_act.call("kit_pick_piece", null), not picked)
		pb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ah.add_child(pb)
		ah.add_child(UiKit.button("take.py", func() -> void: emit_act.call("kit_copy_piece", null)))
		v.add_child(ah)
	else:
		v.add_child(UiKit.wrap(Lib.t("ما كاين حتى قطعة بهاد السمية", "No matching piece")))
	v.add_child(UiKit.rule())
	var dbg := UiKit.row(4)
	for i in Stage.LIGHTS.size():
		var lb := UiKit.button(Stage.LIGHTS[i], func() -> void: emit_act.call("stage_light", i), view.light_mode == i)
		lb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		dbg.add_child(lb)
	v.add_child(dbg)
	var ov := UiKit.row(6)
	var wb := UiKit.button(Lib.t("شبكة", "Wire"), func() -> void: emit_act.call("stage_wire", null), view.wireframe)
	wb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ov.add_child(wb)
	var bb := UiKit.button(Lib.t("مقياس ومربع", "Bounds"), func() -> void: emit_act.call("stage_bounds", null), view.show_bounds)
	bb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ov.add_child(bb)
	v.add_child(ov)
	v.add_child(UiKit.rule())
	v.add_child(UiKit.button(Lib.t("🧱 مركب البنايات (%d قطع)" % view.placed_pieces.size(), "🧱 Prefab Composer (%d)" % view.placed_pieces.size()), func() -> void: emit_act.call("kit_composer", null), view.composer_on))
	if view.composer_on:
		v.add_child(UiKit.label(UiKit.ltr("Grid: (%d, %d, %d) · Rot %d°" % [view.grid_cell.x, view.grid_cell.y, view.grid_cell.z, view.piece_yaw_steps * 90]), 12, UiKit.accent))
		var mv1 := UiKit.row(4)
		for pair: Array in [["X-", Vector3i(-1, 0, 0)], ["X+", Vector3i(1, 0, 0)], ["Z-", Vector3i(0, 0, -1)], ["Z+", Vector3i(0, 0, 1)], ["Y+", Vector3i(0, 1, 0)], ["Y-", Vector3i(0, -1, 0)]]:
			var mb := UiKit.button(pair[0], func() -> void: emit_act.call("kit_move", pair[1]))
			mb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			mv1.add_child(mb)
		v.add_child(mv1)
		var ca := UiKit.row(4)
		var stb := UiKit.button(Lib.t("حط (Enter)", "Stamp"), func() -> void: emit_act.call("kit_stamp", null), true)
		stb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ca.add_child(stb)
		ca.add_child(UiKit.button("↻ 90° (R)", func() -> void: emit_act.call("kit_rot", null)))
		ca.add_child(UiKit.button(Lib.t("تراجع", "Undo"), func() -> void: emit_act.call("kit_undo", null)))
		v.add_child(ca)
		if not view.placed_pieces.is_empty():
			var ce := UiKit.row(4)
			var sv := UiKit.button(Lib.t("حفظ Prefab (.tscn)", "Save Prefab (.tscn)"), func() -> void: emit_act.call("kit_save_prefab", null), true)
			sv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			ce.add_child(sv)
			ce.add_child(UiKit.button(Lib.t("مسح", "Clear"), func() -> void: emit_act.call("kit_clear", null)))
			v.add_child(ce)
	v.add_child(UiKit.button(Lib.t("عزل الطقم كامل", "Pick whole kit"), func() -> void: emit_act.call("pick_id", view.id)))
