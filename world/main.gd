extends Node
## Runs the world: which planet you are on, what is near you, and which view is open.

var planet: Planet
var player: Player
var hud: Hud
var space: Space
var stage: Stage
var mode := ""
var near: Roamer
var open_card := false
var _drag := false
var sound: Sound
var driven := false
var _slow := 0.0
var _watched := 0.0
var _rest_failed := false
var _marks_dirty := true
var _last_panel := ""

func _ready() -> void:
	sound = Sound.new()
	add_child(sound)
	Sound.mute(not Lib.settings.sound)
	hud = Hud.new()
	add_child(hud)
	hud.act.connect(_do)
	hud.minimap.teleport.connect(func(at: Vector3) -> void:
		if planet and player:
			player.place(planet.on_ground(at) + Vector3.UP * 0.2, 0.0)
			hud.say(Lib.t("مشيتي للمنطقة", "Teleported to zone"), 1.5))
	Lib.picks_changed.connect(func() -> void: _marks_dirty = true)
	if hud.pad:
		hud.pad.jump.connect(func() -> void: if player: player.jump())
	# the lighter planet first where everything has to come over the network
	var first := "cartoon" if OS.has_feature("web") or OS.has_feature("mobile") else "realistic"
	var args := OS.get_cmdline_user_args()
	for a in args:
		if a.begins_with("--planet="):
			first = a.get_slice("=", 1)
	var land_near := ""
	if OS.has_feature("web"):
		var q: Variant = JavaScriptBridge.eval("new URLSearchParams(location.search).get('planet')", true)
		if q is String and Lib.planets.has(q):
			first = q
		var qm: Variant = JavaScriptBridge.eval("new URLSearchParams(location.search).get('model')", true)
		if qm is String and Lib.models.has(qm):
			land_near = qm
			for pid: String in Lib.planet_order:
				if Lib.lives_on(qm, Lib.planets[pid]):
					first = pid
					break
		if JavaScriptBridge.eval("location.hostname", true) == "localhost": # tests on our own machine
			var st: Variant = JavaScriptBridge.eval("new URLSearchParams(location.search).get('drive')", true)
			if st is String:
				args.append("--drive=" + st)
	if not Lib.planets.has(first):
		first = Lib.planet_order[0]
	for a in args:
		if a.begins_with("--drive="):
			driven = true
			var d: Node = load("res://world/driver.gd").new()
			d.main = self
			d.steps = a.substr(8)
			add_child(d)
	if not ResourceLoader.exists(Lib.scene_path(Lib.planets[first].start_as)): # only the code is here
		hud.shade(1.0, "الموديلات ناقصين. حل ملفات models-1 و models-2 فنفس الدوسي ديال البروجي، ومن بعد حل Godot من جديد", 0.0)
		return
	await go(first, land_near)

func go(id: String, land_near: String = "", as_model: String = "") -> void:
	mode = "loading"
	var t: Dictionary = Lib.theme_of(id)
	UiKit.accent = Color(String(t.accent))
	await hud.shade(1.0, "كنهبطو فـ %s" % t.name_ar, 0.25 if hud._shade.modulate.a < 0.9 else 0.0)
	_free_space()
	if planet:
		remove_child(planet)
		planet.free()
		planet = null
		player = null
		near = null
		Lib.forget_scenes()
	await get_tree().process_frame
	var here := await Lib.bring(id, func(k: float, all: float) -> void:
		hud._shade_text.text = "كنجيبو %s، %s  %d%%" % [t.name_ar, UiKit.ltr(Lib.mb(all)), int(k * 100)])
	if not here:
		hud.shade_retry("ما قدرناش نجيبو %s، شوف الكونيكسيون وعاود" % t.name_ar, func() -> void: go(id, land_near, as_model))
		return
	_rest_failed = false
	_marks_dirty = true
	hud._shade_text.text = "كنهبطو فـ %s" % t.name_ar
	planet = Planet.new()
	add_child(planet)
	var t0 := Time.get_ticks_msec()
	await planet.build(t, func(k: float) -> void:
		hud.loading(k)
		if OS.has_environment("KW_TIMES"):
			print("%.2f %d ms" % [k, Time.get_ticks_msec() - t0])
		await get_tree().process_frame)
	player = Player.new()
	planet.add_child(player)
	player.setup(as_model if as_model != "" else t.start_as, planet)
	player.sound = sound
	player.cam.make_current()
	if Lib.is_software() and not Lib.settings.chosen:
		Lib.settings.quality = 0
	planet.quality(Lib.settings.quality)
	planet.too_slow.connect(_lighter)
	if Lib.is_software() and not _soft_warned:
		_soft_warned = true
		hud.say(Lib.t("شغال بلا كارط كرافيك — تم تفعيل الوضع الخفيف تلقائياً", "Software GPU detected — Light Mode enabled"), 5.0)
	sound.air(t.air)
	_watched = 0.0
	player.place(planet.start.origin, planet.start.basis.get_euler().y)
	if not planet._later.is_empty():
		await planet.fetch_more(planet.start.origin, land_near, func(k: float, all: float) -> void:
			hud._shade_text.text = "كنجيبو الموديلات، %s  %d%%" % [UiKit.ltr(Lib.mb(all)), int(k * 100)])
		_rest(planet)
	mode = "planet"
	if land_near != "":
		beside(land_near)
	hud.minimap.bind(planet, player)
	hud.title(Lib.planet_title(t), planet.words())
	for i in 3:
		await get_tree().process_frame
	await hud.shade(0.0, "", 0.5)
	if planet:
		planet._calm = 2.5
	if not _told and not driven:
		_told = true
		hud.say("العصا على ليسر كتمشي، وجر الشاشة باش تدور" if hud.pad else "\u200f%s باش تمشى، %s باش تجري، والفأرة باش تدور. قرب من شي موديل" % [UiKit.ltr("WASD"), UiKit.ltr("Shift")], 7.0)

var _told := false
var _soft_warned := false

func beside(id: String) -> void:
	for r in planet.roamers:
		if r.id == id:
			var far := maxf(2.0, r.radius() + 1.7)
			var d := -Vector3(r.position.x, 0, r.position.z).normalized()
			player.place(planet.on_ground(r.position + d * far) + Vector3.UP * 0.1, atan2(-d.x, -d.z))
			player.yaw += 0.62
			player._camera(1.0, true)
			player.dist = clampf(float(Lib.models[id].height) * 2.3, 3.2, 9.0)

## In a browser: the other models come one group after the other, the nearest to you first.
func _rest(p: Planet) -> void:
	while is_instance_valid(p) and p == planet and p.waiting() > 0:
		if stage or player == null:
			await get_tree().create_timer(0.5).timeout
			continue
		if p.phone:
			await get_tree().create_timer(0.3).timeout
			if not is_instance_valid(p) or p != planet or stage or player == null:
				continue
		if not await p.fetch_more(player.position, _want, Callable()):
			_rest_failed = true
			if is_instance_valid(p) and p == planet: hud.say("ما قدرناش نجيبو باقي الموديلات، شوف الكونيكسيون", 4.0)
			return
		if is_instance_valid(p) and p == planet:
			_marks_dirty = true
			hud.title(p.theme.name_ar, p.words())

var _want := ""

func _free_space() -> void:
	if space:
		space.queue_free()
		space = null

func _process(delta: float) -> void:
	match mode:
		"planet":
			_find_near(delta)
			_watch(delta)
			player.input_on = hud.panel_name == ""
			if hud.panel_name != "look":
				player.look_at_one(null)
			if hud.pad:
				hud.pad.visible = player.input_on
				player.stick = hud.pad.value
				player.sprint_touch = hud.pad.value.length() > 0.97
			hud.card("" if hud.panel_name != "" or near == null else near.id, open_card)
			_planet_actions()
		"crowd":
			hud.crowd_live(stage as CrowdView)
		"compare":
			hud.compare_live(stage as CompareView)

## The first seconds on a machine decide how much it is asked to do, unless you chose it yourself.
func _watch(delta: float) -> void:
	if driven or planet.phone or Lib.settings.chosen or Lib.settings.quality == 0 or _watched > 7.0 or hud._shade.visible:
		return
	_watched += delta
	if _watched > 2.0:
		_slow = lerpf(_slow, delta, 0.05) if _slow > 0.0 else delta
	if _watched > 7.0:
		if _slow > 1.0 / 42.0:
			Lib.set_up("quality", int(Lib.settings.quality) - 1)
			planet.quality(Lib.settings.quality)
			hud.say("نقصنا الجودة شوية باش يخف، تقدر تبدلها من الإعدادات", 4.0)
			_watched = 0.0
		_slow = 0.0

## A phone that stays slow with the smaller picture gets the light quality, unless you chose one yourself.
func _lighter() -> void:
	if driven or Lib.settings.chosen or Lib.settings.quality == 0:
		return
	Lib.settings.quality = 0
	planet.quality(0)
	hud.say("نقصنا الجودة شوية باش يخف، تقدر تبدلها من الإعدادات", 4.0)

func _find_near(delta: float) -> void:
	var best: Roamer = null
	var gap := 3.4
	var f := Vector3(sin(player.actor.rotation.y), 0, cos(player.actor.rotation.y))
	for r in planet.roamers:
		var d := r.global_position - player.global_position
		d.y = 0.0
		var g := d.length() - r.radius() + (0.0 if d.length() < 0.1 else (1.0 - f.dot(d.normalized())) * 0.7)
		if r == near:
			g -= 0.5
		if g < gap:
			gap = g
			best = r
	var panel_changed := hud.panel_name != _last_panel
	_last_panel = hud.panel_name
	if best != near:
		if near:
			near.mark(false, Lib.is_picked(near.id))
		near = best
		open_card = false
		_marks_dirty = true
	if _marks_dirty or panel_changed:
		_marks_dirty = false
		for r in planet.roamers:
			var is_near := r == near
			r.mark(is_near and hud.panel_name != "look", Lib.is_picked(r.id))
			if is_near:
				r.named(hud.panel_name != "look")
	if near:
		near.attend(player.global_position, delta)

func _planet_actions() -> void:
	if hud.panel_name != "":
		hud.actions([])
		return
	var a := []
	if player and player.driving:
		a.append(["T", Lib.t("نزل منها", "Exit car"), "exit_car", true])
		a.append(["R", Lib.t("بدل اللون", "Paint"), "car_paint"])
	elif near:
		var d: Dictionary = near.actor.data
		a.append(["F", Lib.t("حيدو من المعزولين", "Unpick") if Lib.is_picked(near.id) else Lib.t("عزلو", "Pick"), "pick", not Lib.is_picked(near.id)])
		a.append(["E", Lib.t("سد القصة", "Close info") if open_card else Lib.t("القصة ديالو", "Details"), "card"])
		a.append(["Y", Lib.t("الشجرة والعوالم", "Tree / Family"), "lineage"])
		if d.versions.size() > 1 and not Lib.is_set(near.id):
			a.append(["C", Lib.t("قارن النسخ (%d)" % d.versions.size(), "Compare (%dv)" % d.versions.size()), "compare"])
		if d.kind == "places":
			a.append(["T", Lib.t("دخل ليه", "Enter"), "enter", true])
		elif d.kind == "kits":
			a.append(["T", Lib.t("تصفح القطع", "Browse kit"), "kit", true])
		elif d.kind == "vehicles" and d.get("paint") != null:
			a.append(["T", Lib.t("سوقها", "Drive"), "drive", true])
			a.append(["G", Lib.t("تجربة الضغط", "Crowd test"), "crowd"])
		else:
			a.append(["G", Lib.t("تجربة الضغط", "Crowd test"), "crowd"])
		if not d.clips.is_empty():
			a.append(["N", Lib.t("حركة خرى", "Next clip"), "clip"])
			if d.kind != "nature":
				a.append(["T", Lib.t("كون هو", "Become"), "become"])
		if near.actor.can_change():
			a.append(["R", Lib.t("بدل فيه", "Customize"), "look"])
	else:
		a.append(["N", Lib.t("حركة", "Clip"), "my_clip"])
		if player.actor.can_change():
			a.append(["R", Lib.t("بدل فراسي", "Customize"), "my_look"])
	if planet and planet.theme.has("place"):
		a.append(["H", Lib.t("حيد السقف", "Hide roof") if planet.roof_shown else Lib.t("رد السقف", "Show roof"), "place_roof"])
		a.append(["K", Lib.t("حيد الأعداء", "Clear foes") if planet.test_foes_on else Lib.t("جرب الأعداء", "Test foes"), "place_foes"])
		a.append(["B", Lib.t("خبي النقاط", "Hide spots") if planet.spots_shown else Lib.t("نقاط اللعب", "Spawn spots"), "place_spots"])
		a.append(["X", Lib.t("حط موديل", "Drop prop"), "sandbox_drop"])
		if not planet.sandbox_items.is_empty():
			a.append(["Z", Lib.t("تراجع", "Undo"), "sandbox_undo"])
			a.append(["P", Lib.t("حفظ الماب", "Save .tscn"), "sandbox_save", true])
	a.append(["V", Lib.t("من الور", "3rd person") if player.top_view else Lib.t("من الفوق", "Top view"), "camera"])
	if planet and not planet.theme.has("place"):
		a.append(["Tab", Lib.t("خريطة", "Map"), "minimap"])
	a.append(["L", Lib.t("المكتبة", "Library"), "library"])
	a.append(["U", Lib.t("الخط الزمني", "Timeline"), "timeline"])
	a.append(["M", Lib.t("السفر", "Planets"), "travel"])
	a.append(["O", Lib.t("الإعدادات", "Settings"), "settings"])
	hud.actions(a)

func _do(what: String, arg: Variant) -> void:
	match what:
		"pick":
			if near:
				_pick(near.id)
		"pick_id":
			_pick(arg)
		"card":
			open_card = not open_card
		"clip":
			if near:
				hud.say(near.show_clip(1), 1.4)
		"my_clip":
			hud.say(player.show_clip(1), 1.4)
		"look":
			if near and near.actor.can_change():
				_free_mouse()
				player.look_at_one(near.actor)
				hud.look_panel(near.actor, near.id)
		"my_look":
			_free_mouse()
			player.look_at_one(player.actor)
			hud.look_panel(player.actor, player.actor.id)
		"wear":
			_wear(arg[0], arg[1], arg[2] if arg.size() > 2 else true)
		"save_look":
			Lib.keep_look(arg[0], arg[1])
		"settings":
			_free_mouse()
			hud.settings_panel()
		"set":
			Lib.set_up(arg[0], arg[1])
			if arg[0] == "quality":
				Lib.set_up("chosen", true)
				if planet: planet.quality(arg[1])
			elif arg[0] == "lang":
				hud.apply_language()
				if planet:
					hud.title(Lib.planet_title(planet.theme), planet.words())
			Sound.mute(not Lib.settings.sound)
			hud.settings_panel()
		"enter":
			go(arg if arg else near.id)
		"kit":
			if near and near.actor.data.kind == "kits":
				_open_kit(near.id)
		"kit_step":
			if stage is KitView:
				(stage as KitView).step(int(arg))
				hud.kit_panel(stage as KitView)
		"kit_prev":
			_do("kit_step", -1)
		"kit_next":
			_do("kit_step", 1)
		"kit_pick_idx":
			if stage is KitView:
				(stage as KitView).show_piece(int(arg))
				hud.kit_panel(stage as KitView)
		"kit_filter":
			if stage is KitView:
				(stage as KitView).set_filter(String(arg))
				hud.kit_panel(stage as KitView, false)
		"kit_pick_piece":
			if stage is KitView:
				var sp := (stage as KitView).current_spec()
				if sp != "":
					var on := Lib.toggle_piece_pick(sp)
					sound.play("pick" if on else "unpick")
					hud.say(Lib.t("تزاد %s" % sp, "Picked %s" % sp) if on else Lib.t("تحيد %s" % sp, "Removed %s" % sp))
					hud.kit_panel(stage as KitView)
		"kit_copy_piece":
			if stage is KitView:
				var sp := (stage as KitView).current_spec()
				if sp != "":
					DisplayServer.clipboard_set("python3 library_tools/take.py /path/to/godot_project " + sp)
					hud.say(Lib.t("تكوبا أمر القطعة", "Copied take.py command"))
		"kit_composer":
			if stage is KitView:
				(stage as KitView).toggle_composer()
				hud.kit_panel(stage as KitView)
		"kit_move":
			if stage is KitView:
				(stage as KitView).move_cursor(arg)
				hud.kit_panel(stage as KitView)
		"kit_rot":
			if stage is KitView:
				(stage as KitView).rotate_piece()
				hud.kit_panel(stage as KitView)
		"kit_stamp":
			if stage is KitView and (stage as KitView).stamp_piece():
				sound.play("pick")
				hud.kit_panel(stage as KitView)
		"kit_undo":
			if stage is KitView and (stage as KitView).undo_stamp():
				sound.play("unpick")
				hud.kit_panel(stage as KitView)
		"kit_clear":
			if stage is KitView:
				(stage as KitView).clear_prefab()
				hud.kit_panel(stage as KitView)
		"kit_save_prefab":
			if stage is KitView:
				var saved := (stage as KitView).export_prefab_tscn()
				if saved != "":
					hud.say(Lib.t("تحفظ البناية فـ prefabs/", "Saved prefab: " + saved.get_file()), 3.2)
		"drive":
			if near and near.actor.data.kind == "vehicles" and near.actor.data.get("paint") != null:
				if player.enter_car(near.id, near.global_position, near.rotation.y):
					hud.say(Lib.t("سوق بـ WASD، و R باش تبدل اللون", "Drive with WASD, press R to paint, T to exit"), 3.2)
		"exit_car":
			if player and player.driving:
				player.exit_car()
		"car_paint":
			if player and player.driving:
				var pn := player.cycle_car_paint()
				if pn != "":
					hud.say(pn, 1.4)
		"place_roof":
			if planet and planet.theme.has("place"):
				var on := planet.toggle_roof()
				hud.say(Lib.t("السقف باين" if on else "السقف مخبي", "Roof shown" if on else "Roof hidden"), 1.6)
		"place_spots":
			if planet and planet.theme.has("place"):
				var on := planet.toggle_spots()
				hud.say(Lib.t("نقاط اللعب باينين" if on else "نقاط اللعب مخبيين", "Spawn spots visible" if on else "Spawn spots hidden"), 1.6)
		"place_foes":
			if planet and planet.theme.has("place"):
				var n := planet.toggle_test_foes()
				hud.say(Lib.t("نزلو %d أعداء للتجربة" % n, "Spawned %d test foes" % n) if n > 0 else Lib.t("تحيدو الأعداء", "Cleared test foes"), 1.8)
		"pick_pack":
			var ids: Array[String] = Lib.pack_ids(String(arg[0]), String(arg[1]))
			var added := 0
			for pid: String in ids:
				if not Lib.is_picked(pid):
					Lib.toggle_pick(pid)
					added += 1
			sound.play("pick")
			hud.say(Lib.t("تزادو %d موديل من باك %s" % [added, arg[0]], "Picked %d models for %s pack" % [added, arg[0]]), 3.0)
			if hud.panel_name == "library":
				hud.library()
		"become":
			if player and player.driving:
				player.exit_car()
			elif near and near.actor.data.kind == "places":
				go(near.id)
			elif near and near.actor.data.kind == "kits":
				_open_kit(near.id)
			elif near and near.actor.data.kind == "vehicles" and near.actor.data.get("paint") != null:
				_do("drive", null)
			elif near and Lib.moves(near.id).size() > 0:
				player.become(near.id)
				hud.say(Lib.t("دابا نتا %s" % Lib.display_name(player.actor.id), "Now playing as %s" % Lib.display_name(player.actor.id)))
		"camera":
			player.top_view = not player.top_view
		"library":
			_free_mouse()
			hud.library()
		"close":
			var was_lineage := hud.panel_name == "lineage"
			hud.close_panel()
			if was_lineage and stage is CompareView:
				hud.compare(stage as CompareView)
			elif stage:
				_leave_stage()
		"goto":
			hud.close_panel()
			if stage:
				_leave_stage()
			var id: String = arg
			var home := Lib.bring_for(id)
			if planet and planet.homes.has(id):
				_want = id
				if not planet.has_node(NodePath(id)):
					hud.busy("كنجيبو %s" % Lib.models[id].name_ar)
					while planet.waiting() > 0 and not _rest_failed and not planet.has_node(NodePath(id)):
						await get_tree().process_frame
					hud.busy("")
				beside(id)
			elif home != "":
				go(home, id)
			elif Lib.models[id].versions.size() > 1: # too big for a planet, or only a part: shown by itself
				if OS.has_feature("web"):
					hud.busy("كنجيبو %s" % Lib.models[id].name_ar)
					await Lib.bring("loose", Callable())
					hud.busy("")
				_open_compare(id)
		"compare":
			if near and near.actor.data.versions.size() > 1 and not Lib.is_set(near.id):
				_open_compare(near.id, -2, Lib.available_older_versions(near.id).size() >= 2)
		"compare_id":
			var cid := String(arg[0]) if arg is Array else String(arg)
			var widx := int(arg[1]) if arg is Array and arg.size() > 1 else -2
			var thw := bool(arg[2]) if arg is Array and arg.size() > 2 else (Lib.available_older_versions(cid).size() >= 2)
			if Lib.models.has(cid) and Lib.models[cid].versions.size() > 1 and not Lib.is_set(cid):
				hud.close_panel()
				_open_compare(cid, widx, thw)
		"compare_with":
			_open_compare((stage as CompareView).id, int(arg), false)
		"compare_three":
			var cv := stage as CompareView
			_open_compare(cv.id, cv.against, not cv.three_way)
		"compare_prune":
			var cv := stage as CompareView
			var cid := cv.id
			var pidx := int(arg)
			if Lib.prune_version(cid, pidx):
				hud.say(Lib.t("تمحات النسخة القديمة من التاريخ", "Deleted archived version"), 2.4)
				if Lib.models[cid].versions.size() > 1:
					_open_compare(cid, -2, false)
				else:
					_do("close", null)
		"stage_clip":
			(stage as CompareView).step_clip(1)
			hud.compare_sync(stage as CompareView)
			hud.say((stage as CompareView).clip, 1.4)
		"stage_pick_clip":
			(stage as CompareView).set_clip(String(arg))
			hud.compare_sync(stage as CompareView)
		"stage_speed":
			(stage as CompareView).speed = float(arg)
		"stage_scrub":
			(stage as CompareView).scrub(float(arg))
		"stage_light":
			if stage:
				stage.set_light(int(arg))
				if stage is CompareView: hud.compare(stage as CompareView)
				elif stage is CrowdView: hud.crowd(stage as CrowdView)
				elif stage is KitView: hud.kit_panel(stage as KitView)
				elif stage is LineupView: hud.lineup_panel(stage as LineupView)
		"stage_wire":
			if stage:
				stage.set_wireframe(not stage.wireframe)
				if stage is CompareView: hud.compare(stage as CompareView)
				elif stage is CrowdView: hud.crowd(stage as CrowdView)
				elif stage is KitView: hud.kit_panel(stage as KitView)
				elif stage is LineupView: hud.lineup_panel(stage as LineupView)
		"stage_bounds":
			if stage is CompareView:
				var cv := stage as CompareView
				cv.set_bounds(not cv.show_bounds, cv.actors_list())
				hud.compare(cv)
			elif stage is KitView:
				var kv := stage as KitView
				kv.show_bounds = not kv.show_bounds
				kv.refresh_bounds()
				hud.kit_panel(kv)
			elif stage is LineupView:
				var lv := stage as LineupView
				lv.set_bounds(not lv.show_bounds, lv.actors)
				hud.lineup_panel(lv)
		"stage_draws":
			if stage is CompareView:
				var cv := stage as CompareView
				cv.set_draw_highlight(not cv.draw_highlight, cv.actors_list())
				hud.compare(cv)
			elif stage is KitView:
				var kv := stage as KitView
				kv.set_draw_highlight(not kv.draw_highlight, [kv.current])
				hud.kit_panel(kv)
			elif stage is LineupView:
				var lv := stage as LineupView
				lv.set_draw_highlight(not lv.draw_highlight, lv.actors)
				hud.lineup_panel(lv)
		"stage_uv":
			if stage is CompareView:
				var cv := stage as CompareView
				cv.set_uv_check(not cv.uv_check, cv.actors_list())
				hud.compare(cv)
		"stage_skel":
			if stage is CompareView:
				var cv := stage as CompareView
				cv.set_skeleton_xray(not cv.show_skeleton, cv.actors_list())
				hud.compare(cv)
		"stage_turntable":
			if stage is CompareView:
				var cv := stage as CompareView
				hud.say(Lib.t("كنصورو شريط 360° (8 زوايا)...", "Capturing 360° turntable strip..."), 2.0)
				var saved := await cv.capture_turntable(cv.id, 8)
				if saved != "":
					hud.say(Lib.t("تحفظ شريط 360° فـ photos/", "Saved 360° strip: " + saved.get_file()), 3.5)
		"stage_treadmill":
			if stage is CompareView:
				var cv := stage as CompareView
				cv.treadmill = not cv.treadmill
				if not cv.treadmill: cv.set_floor_scroll(0.0)
				hud.compare(cv)
		"stage_sequence":
			if stage is CompareView:
				var cv := stage as CompareView
				var on := cv.toggle_sequence()
				hud.say(Lib.t("تسلسل الحركات شغال" if on else "تسلسل الحركات وقف", "Clip sequence ON" if on else "Clip sequence OFF"), 1.6)
				hud.compare(cv)
		"stage_photo":
			if stage:
				var tag := (stage as CompareView).id if stage is CompareView else ((stage as KitView).id if stage is KitView else ("lineup" if stage is LineupView else "stage"))
				var saved := stage.capture_photo(tag)
				if saved != "":
					hud.say(Lib.t("تصورة تحفظات فـ photos/", "Saved PNG: " + saved.get_file()), 3.0)
		"lineup":
			hud.close_panel()
			_open_lineup()
		"lineup_ids":
			hud.close_panel()
			_open_lineup(arg[0], String(arg[1]))
		"lineage":
			_free_mouse()
			var tid := near.id if near else (player.actor.id if player and player.actor else "")
			hud.lineage_panel(tid, "tree")
		"lineage_id":
			_free_mouse()
			hud.lineage_panel(String(arg), "tree")
		"multiverse":
			_free_mouse()
			var tid := near.id if near else (player.actor.id if player and player.actor else "")
			hud.lineage_panel(tid, "matrix")
		"timeline":
			_free_mouse()
			hud.timeline_panel("all")
		"collections":
			_free_mouse()
			hud.collections_panel()
		"sandbox_drop":
			if planet and player and planet.theme.has("place"):
				var pool := Lib.picks.keys().filter(func(x: String) -> bool: return Lib.models.has(x) and not Lib.is_set(x))
				if pool.is_empty():
					pool = ["medina_stall", "brass_lantern", "crate_military"]
				var sid: String = String(pool[planet.sandbox_items.size() % pool.size()])
				var fwd := Vector3(sin(player.actor.rotation.y), 0, cos(player.actor.rotation.y))
				if planet.sandbox_place(sid, player.global_position + fwd * 2.6, player.actor.rotation.y + PI):
					sound.play("pick")
					hud.say(Lib.t("تحط %s (%d فالماب)" % [Lib.display_name(sid), planet.sandbox_items.size()], "Placed %s (%d total)" % [Lib.display_name(sid), planet.sandbox_items.size()]), 2.0)
		"sandbox_undo":
			if planet and planet.sandbox_undo():
				sound.play("unpick")
				hud.say(Lib.t("تراجعنا على آخر قطعة", "Removed last placed prop"), 1.6)
		"sandbox_save":
			if planet and planet.theme.has("place"):
				var saved := planet.sandbox_export_tscn()
				if saved != "":
					hud.say(Lib.t("تحفظات الماب فـ sandbox/", "Saved level: " + saved.get_file()), 3.2)
		"lineup_pause":
			if stage is LineupView:
				(stage as LineupView).toggle_play()
				hud.lineup_panel(stage as LineupView)
		"minimap":
			if hud and hud.minimap and planet and not planet.theme.has("place"):
				hud.minimap.visible = not hud.minimap.visible
				if hud.minimap.visible:
					hud.minimap.bind(planet, player)
		"stage_pause":
			(stage as CompareView).pause()
		"stage_measure":
			_measure_both((stage as CompareView).id)
		"crowd":
			if near and not Lib.is_set(near.id):
				_open_crowd(near.id)
		"crowd_n":
			if not (stage as CrowdView).busy:
				(stage as CrowdView).fill(arg)
		"crowd_v":
			var c := stage as CrowdView
			if not c.busy:
				c.set_version(1 - c.version)
				hud.crowd(c)
		"crowd_move":
			var c := stage as CrowdView
			if not c.busy:
				c.moving = not c.moving
				c.refresh()
				hud.crowd(c)
		"crowd_shadow":
			var c := stage as CrowdView
			if not c.busy:
				c.shadows = not c.shadows
				c.refresh()
				hud.crowd(c)
		"crowd_limit":
			_limit()
		"travel":
			travel()
		"space_next":
			space.step(1)
		"space_prev":
			space.step(-1)
		"space_land":
			space.land()
		"space_back":
			_leave_space()
		"export":
			hud.export_panel()
		"do_export":
			hud.exported(Exporter.run(Lib.picks.keys(), arg[0], arg[1]))
		"save_list":
			_save_list()
		"copy_list":
			DisplayServer.clipboard_set("\n".join(PackedStringArray(Lib.picks.keys())))
			hud.say("تكوبات اللائحة")
		"copy_take":
			DisplayServer.clipboard_set(Exporter.take_command(Lib.picks.keys()))
			hud.say("تكوبا أمر take.py")

func _pick(id: String) -> void:
	if not Lib.models.has(id):
		return
	var on := Lib.toggle_pick(id)
	sound.play("pick" if on else "unpick")
	hud.say("%s تعزل، ولاو %d" % [Lib.models[id].name_ar, Lib.picks.size()] if on else "%s تحيد" % Lib.models[id].name_ar)

## Dresses everyone of this model on the planet at once, and optionally remembers it.
func _wear(id: String, l: Dictionary, save_now := true) -> void:
	if save_now:
		Lib.keep_look(id, l)
	for r in planet.roamers:
		if r.id == id:
			r.actor.wear(l)
	if player.actor.id == id:
		player.actor.wear(l)

func _save_list() -> void:
	var list := []
	for id: String in Lib.picks:
		var d: Dictionary = Lib.models[id]
		list.append({"id": id, "path": d.path, "name_en": d.name_en, "licence": d.licence, "source_page": d.source_page})
	var s := JSON.stringify({"picked": list}, " ").to_utf8_buffer()
	if OS.has_feature("web"):
		JavaScriptBridge.download_buffer(s, "kawakib-picks.json", "application/json")

# ---- stages

func _enter_stage(s: Stage, name_: String) -> void:
	_free_mouse()
	if stage:
		remove_child(stage)
		stage.free()
	elif planet.is_inside_tree():
		remove_child(planet)
	stage = s
	mode = name_
	add_child(s)
	s.cam.make_current()

func _leave_stage() -> void:
	if stage is CrowdView and (stage as CrowdView).busy:
		(stage as CrowdView).stop = true
		return
	remove_child(stage)
	stage.free()
	stage = null
	add_child(planet)
	player.cam.make_current()
	mode = "planet"
	hud._names = ["?"]
	hud.title(planet.theme.name_ar, planet.words())

func _open_crowd(id: String) -> void:
	_enter_stage(CrowdView.open(id, planet.theme), "crowd")
	(stage as CrowdView).fill(10)
	hud.crowd(stage as CrowdView)
	hud.title("تجربة الضغط", "شحال من نسخة كتهز الماشينة: " + UiKit.ltr(Lib.machine()))
	hud.actions([["Esc", "رجوع", "close"]])

func _limit() -> void:
	var c := stage as CrowdView
	if c.busy:
		c.stop = true
		return
	c.progress.connect(hud.busy)
	await c.find_limit()
	c.progress.disconnect(hud.busy)
	hud.busy("")
	hud.crowd_result(c)

func _measure_both(id: String) -> void:
	hud.say("كنقيسو بجوج، تسنى شوية")
	_open_crowd(id)
	var c := stage as CrowdView
	c.progress.connect(hud.busy)
	for v: int in ([0, 1] if Lib.has_original(id) else [1]):
		c.set_version(v)
		hud.crowd(c)
		var r := await c.find_limit()
		if r.is_empty():
			break
	hud.busy("")
	if c.stop:
		c.stop = false
		return
	_open_compare(id)

func _open_compare(id: String, with: int = -2, show_three: bool = false) -> void:
	var c := CompareView.open(id, planet.theme, with, show_three)
	_enter_stage(c, "compare")
	hud.compare(c)
	var sub_txt := "%s  |  %s  |  %s" % [c.left_name(), c.mid_name(), c.right_name()] if c.mid != null else ("%s ← %s" % [c.left_name(), c.right_name()] if c.left else "")
	hud.title("%s (%dv)" % [Lib.display_name(id), Lib.models[id].versions.size()], sub_txt)
	hud._names = ["?"]
	hud.actions([["N", Lib.t("حركة خرى", "Next clip"), "stage_clip"], ["B", Lib.t("وقف وكمل", "Pause"), "stage_pause"], ["G", Lib.t("قيس بجوج", "Benchmark"), "stage_measure"], ["P", Lib.t("لقطة", "Photo"), "stage_photo"], ["Esc", Lib.t("رجوع", "Back"), "close"]])

func _open_kit(id: String) -> void:
	var k := KitView.open(id, planet.theme)
	_enter_stage(k, "kit")
	hud.kit_panel(k)
	hud.title(Lib.display_name(id), Lib.t("%d قطعة فهاد الطقم" % k.pieces.size(), "%d pieces in this kit" % k.pieces.size()))
	hud._names = ["?"]
	hud.actions([["→", Lib.t("السابقة", "Prev"), "kit_prev"], ["←", Lib.t("الجاية", "Next"), "kit_next"], ["F", Lib.t("عزل القطعة", "Pick piece"), "kit_pick_piece", true], ["P", Lib.t("لقطة", "Photo"), "stage_photo"], ["Esc", Lib.t("رجوع", "Back"), "close"]])

func _open_lineup(custom_ids: Array = [], custom_title: String = "") -> void:
	var use_ids: Array = custom_ids if not custom_ids.is_empty() else Lib.picks.keys()
	var lv := LineupView.open(use_ids, planet.theme)
	_enter_stage(lv, "lineup")
	hud.lineup_panel(lv)
	hud.title(custom_title if custom_title != "" else Lib.t("مقارنة الحجم 1:1", "1:1 Scale Lineup"), Lib.t("%d موديلات حدا بعضياتهم بالمتر" % lv.actors.size(), "%d models side by side in metres" % lv.actors.size()))
	hud._names = ["?"]
	hud.actions([["B", Lib.t("وقف وكمل", "Play/Pause"), "lineup_pause"], ["P", Lib.t("لقطة", "Photo"), "stage_photo"], ["Esc", Lib.t("رجوع", "Back"), "close"]])

# ---- travel

func travel() -> void:
	mode = "loading"
	sound.air([["space", -14.0]])
	_free_mouse()
	hud.card("", false)
	hud.actions([])
	await hud.shade(1.0, "", 0.3)
	remove_child(planet)
	space = Space.new()
	add_child(space)
	space.setup(planet.theme.id)
	space.chosen.connect(_land)
	mode = "space"
	hud.title("الكواكب", "ختار فين تنزل")
	hud.actions([["→", "", "space_prev"], ["Enter", "انزل هنا", "space_land", true], ["←", "", "space_next"], ["Esc", "رجوع", "space_back"]])
	await hud.shade(0.0, "", 0.4)

func _land(id: String) -> void:
	if id == planet.theme.id:
		_leave_space()
		return
	sound.play("fly")
	planet.free()
	planet = null
	player = null
	near = null
	Lib.forget_scenes()
	hud.actions([])
	go(id)

func _leave_space() -> void:
	mode = "loading"
	hud.actions([])
	await hud.shade(1.0, "", 0.25)
	_free_space()
	add_child(planet)
	sound.air(planet.theme.air)
	player.cam.make_current()
	mode = "planet"
	_marks_dirty = true
	hud.title(planet.theme.name_ar, planet.words())
	await hud.shade(0.0, "", 0.35)

# ---- keys and mouse

func _free_mouse() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_drag = false

const KEYS := {KEY_F: "pick", KEY_E: "card", KEY_Y: "lineage", KEY_U: "timeline", KEY_C: "compare", KEY_G: "crowd", KEY_T: "become", KEY_V: "camera", KEY_L: "library", KEY_M: "travel", KEY_O: "settings"}

var _fingers := {}

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventScreenTouch or e is InputEventScreenDrag:
		_finger(e)
		return
	if e is InputEventMouse and e.device == InputEvent.DEVICE_ID_EMULATION and mode != "space":
		return
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT:
			_drag = e.pressed
			if e.pressed and mode == "space":
				var i := space.pick_at(e.position)
				if i >= 0:
					if i == space.at:
						space.land()
					space.at = i
			elif e.pressed and mode == "planet" and hud.panel_name == "" and not DisplayServer.is_touchscreen_available():
				Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		elif e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN] and e.pressed:
			var d := -0.1 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 0.1
			if mode == "planet":
				player.zoom(d)
			elif stage:
				stage.zoom(d)
	elif e is InputEventMouseMotion:
		var v: Vector2 = e.screen_relative * 0.0032
		if mode == "planet" and (Input.mouse_mode == Input.MOUSE_MODE_CAPTURED or _drag):
			player.turn(v)
		elif stage and _drag:
			stage.turn(v)
	elif e is InputEventKey and e.pressed and not e.echo:
		_key(e.keycode)

## The back button of a phone closes what is open, and never the whole program by surprise.
func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and hud:
		_key(KEY_ESCAPE)

func _finger(e: InputEvent) -> void:
	if mode == "planet" and hud.pad and hud.pad.visible and hud.pad.finger(e):
		return
	if e is InputEventScreenTouch:
		if e.pressed:
			_fingers[e.index] = e.position
		else:
			_fingers.erase(e.index)
		return
	if not _fingers.has(e.index):
		return
	if _fingers.size() == 2:
		var other: Vector2 = _fingers.values()[1 if _fingers.keys()[0] == e.index else 0]
		var was: float = other.distance_to(_fingers[e.index])
		var z := (was - other.distance_to(e.position)) / 260.0
		if mode == "planet":
			player.zoom(z)
		elif stage:
			stage.zoom(z)
	else:
		var v: Vector2 = e.relative * 0.006
		if mode == "planet":
			player.turn(v)
		elif stage:
			stage.turn(v)
	_fingers[e.index] = e.position

func _key(k: int) -> void:
	if k == KEY_ESCAPE:
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			_free_mouse()
		elif mode == "space":
			_leave_space()
		elif hud.panel_name != "":
			_do("close", null)
		elif mode == "planet":
			_do("settings", null)
		return
	match mode:
		"planet":
			if hud.panel_name != "":
				if k in [KEY_L, KEY_O, KEY_Y, KEY_U]:
					hud.close_panel()
				return
			if k == KEY_N:
				_do("clip" if near else "my_clip", null)
			elif k == KEY_R:
				if player and player.driving: _do("car_paint", null)
				else: _do("look" if near else "my_look", null)
			elif k == KEY_H and planet and planet.theme.has("place"):
				_do("place_roof", null)
			elif k == KEY_K and planet and planet.theme.has("place"):
				_do("place_foes", null)
			elif k == KEY_B and planet and planet.theme.has("place"):
				_do("place_spots", null)
			elif k == KEY_X and planet and planet.theme.has("place"):
				_do("sandbox_drop", null)
			elif k == KEY_Z and planet and planet.theme.has("place"):
				_do("sandbox_undo", null)
			elif k == KEY_P and planet and planet.theme.has("place"):
				_do("sandbox_save", null)
			elif k == KEY_TAB:
				_do("minimap", null)
			elif KEYS.has(k):
				_do(KEYS[k], null)
		"compare":
			if k == KEY_N: _do("stage_clip", null)
			elif k == KEY_B: _do("stage_pause", null)
			elif k == KEY_G: _do("stage_measure", null)
			elif k == KEY_P: _do("stage_photo", null)
		"kit":
			if k in [KEY_RIGHT, KEY_D, KEY_N]: _do("kit_step", 1)
			elif k in [KEY_LEFT, KEY_A, KEY_Q]: _do("kit_step", -1)
			elif k == KEY_F: _do("kit_pick_piece", null)
			elif k == KEY_R: _do("kit_rot", null)
			elif k in [KEY_ENTER, KEY_KP_ENTER]: _do("kit_stamp", null)
			elif k == KEY_Z: _do("kit_undo", null)
			elif k == KEY_P: _do("stage_photo", null)
		"lineup":
			if k == KEY_B: _do("lineup_pause", null)
			elif k == KEY_P: _do("stage_photo", null)
		"space":
			if k in [KEY_LEFT, KEY_A, KEY_Q]: space.step(1)
			elif k in [KEY_RIGHT, KEY_D]: space.step(-1)
			elif k in [KEY_ENTER, KEY_SPACE, KEY_KP_ENTER]: space.land()
