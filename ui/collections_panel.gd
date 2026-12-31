class_name CollectionsPanel
extends RefCounted
## Modular UI builder for Named Collections & VRAM/Disk Budget Meter (extracted from ui/hud.gd).

static func build(v: VBoxContainer, on_say: Callable, on_refresh: Callable) -> void:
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
			on_say.call(Lib.t("تحفظات المجموعة", "Saved collection"), 2.0)
			on_refresh.call()
		else:
			on_say.call(Lib.t("عزل شي موديلات وكتب سمية", "Pick models and enter a name"), 2.0), true))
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
				on_say.call(Lib.t("تحملات المجموعة", "Loaded " + cname), 2.0)
				on_refresh.call()))
			row.add_child(UiKit.button("Three.js", func() -> void:
				DisplayServer.clipboard_set("python3 library_tools/take.py ./assets --format threejs " + " ".join(PackedStringArray(c.get("ids", []))))
				on_say.call(Lib.t("تكوبا أمر Three.js", "Copied Three.js command"), 2.0)))
			row.add_child(UiKit.button("🗑", func() -> void:
				Lib.delete_collection(cname)
				on_refresh.call()))
			box.add_child(row)
	sc.add_child(box)
	v.add_child(sc)
