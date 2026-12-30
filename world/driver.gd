extends Node
## Plays a written list of steps, for tests and pictures:
## godot --path . -- --planet=cartoon "--drive=wait 1;goto knight;key C;wait 1;shot /tmp/a.png;quit"
var main: Node
var steps := ""

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	while main.mode != "planet":
		await get_tree().process_frame
	var t0 := Time.get_ticks_msec()
	for s in steps.split(";", false):
		var p := s.strip_edges().split(" ", false)
		var a := p[1] if p.size() > 1 else ""
		match p[0]:
			"wait": await get_tree().create_timer(float(a)).timeout
			"frames":
				for i in int(a): await get_tree().process_frame
			"goto":
				main._do("goto", a)
				await _planet()
				for i in 3: await get_tree().process_frame
			"do":
				main._do(a, null if p.size() < 3 else (int(p[2]) if p[2].is_valid_int() else p[2]))
			"key": main._key(OS.find_keycode_from_string(a))
			"back": main.notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
			"tap":
				_touch(0, Vector2(float(a), float(p[2])), true)
				for i in 3: await get_tree().process_frame
				_touch(0, Vector2(float(a), float(p[2])), false)
			"swipe":
				# finger, from, to, seconds held at the end
				var n := int(a)
				var from := Vector2(float(p[2]), float(p[3]))
				var to := Vector2(float(p[4]), float(p[5]))
				_touch(n, from, true)
				for i in 8:
					await get_tree().process_frame
					var e := InputEventScreenDrag.new()
					e.index = n
					e.position = from.lerp(to, (i + 1) / 8.0)
					e.relative = (to - from) / 8.0
					e.screen_relative = e.relative
					Input.parse_input_event(e)
				await get_tree().create_timer(float(p[6])).timeout
				_touch(n, to, false)
			"where": print("at %.1f %.1f yaw %.2f dist %.1f mode %s panel %s near %s" % [main.player.position.x, main.player.position.z, main.player.yaw, main.player.dist, main.mode, main.hud.panel_name, main.near.id if main.near else "-"])
			"hold": _press(a, true)
			"free": _press(a, false)
			"yaw": main.player.yaw = deg_to_rad(float(a))
			"face": main.player.actor.rotation.y = deg_to_rad(float(a))
			"pitch": main.player.pitch = deg_to_rad(float(a))
			"dist": main.player.dist = float(a)
			"at": main.player.place(main.planet.on_ground(Vector3(float(a), 0, float(p[2]))) + Vector3.UP * 0.1, deg_to_rad(float(p[3])))
			"turn": main.stage.yaw = deg_to_rad(float(a)); main.stage.snap()
			"zoom": main.stage.dist = float(a); main.stage.snap()
			"planet": await _planet()
			"idle":
				while main.stage and main.stage.get("busy"): await get_tree().process_frame
			"shot":
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_png(a)
				print("shot %s at %.1fs" % [a, (Time.get_ticks_msec() - t0) / 1000.0])
			"cost":
				# what the camera sees here: draws, triangles, memory. The same on every machine.
				for i in 3: await RenderingServer.frame_post_draw
				print("%s %s: %d draws, %s triangles, %s video memory, %d nodes" % [main.planet.theme.id, a, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Lib.nice(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)), Lib.mb(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)), Performance.get_monitor(Performance.OBJECT_NODE_COUNT)])
			"roam": await _roam(float(a))
			"tour":
				# around all planets, to see that nothing stays behind in memory
				for i in int(a):
					for id: String in Lib.planet_order:
						await main.go(id)
						await get_tree().create_timer(1.0).timeout
						print("%s: %s memory, %s video, %d nodes, %d orphans, %d resources" % [id, Lib.mb(Performance.get_monitor(Performance.MEMORY_STATIC)), Lib.mb(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)), Performance.get_monitor(Performance.OBJECT_NODE_COUNT), Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT), Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT)])
			"wearall":
				# every person in both extremes, then as they were
				for id: String in Lib.order:
					var x := Actor.make(id)
					if x.can_shape():
						for k: float in [1.0, -1.0, 0.0]:
							x.wear({"build": k, "belly": k, "shoulders": k, "head": k, "height": 1.0 + k * 0.1})
					if x.can_change(): print("%s shape:%s hair:%s pieces:%d" % [id, x.can_shape(), x.has_hair(), x.pieces().size()])
					x.free()
			"exportall": print("export: ", Exporter.run(Lib.order, a, p.size() > 2))
			"type":
				for l: LineEdit in main.hud._panel.find_children("*", "LineEdit", true, false):
					l.text = " ".join(p.slice(1)); l.text_changed.emit(l.text)
			"measure":
				# both versions of a model, how much one copy costs here
				await main._measure_both(a)
				for v in 2: print("%s v%d %s" % [a, v, Lib.measured(a, v)])
			"mark": print("mark ", Engine.get_frames_drawn())
			"say": print(" ".join(p.slice(1)))
			"eval":
				var e := Expression.new()
				if e.parse(s.strip_edges().substr(5), ["main", "Lib"]) == OK:
					print("= ", e.execute([main, Lib], self))
				else:
					print("bad: ", e.get_error_text())
			"endmovie": get_tree().quit()
			"quit": OS.kill(OS.get_process_id())

## Walks around at random like someone who tries everything, and tells where it went wrong.
func _roam(secs: float) -> void:
	var p: Player = main.player
	var r := RandomNumberGenerator.new()
	r.seed = 4
	var t := 0.0
	var next := 0.0
	var far := 0.0
	var from := p.global_position
	var was := p.global_position
	var still := 0.0
	var bad := {"under": 0, "stuck": 0, "outside": 0, "high": 0}
	while t < secs:
		await get_tree().physics_frame
		var d := get_physics_process_delta_time()
		t += d
		next -= d
		if next <= 0.0:
			next = r.randf_range(0.6, 4.0)
			var a := r.randf() * TAU
			p.stick = Vector2(sin(a), cos(a)) * r.randf_range(0.6, 1.0)
			p.sprint_touch = r.randf() < 0.6
			if r.randf() < 0.25: p.jump()
			if r.randf() < 0.06:
				var ids: Array = main.planet.homes.keys()
				main.beside(ids[r.randi() % ids.size()])
				was = p.global_position

		var q := p.global_position
		var step := Vector2(q.x - was.x, q.z - was.z).length()
		far += step
		still = still + d if step < 0.2 * d else 0.0
		if still > 6.0:
			bad.stuck += 1
			print("stuck at ", q)
			still = 0.0
		var g: float = main.planet.height_at(q.x, q.z)
		if q.y < g - 0.35:
			bad.under += 1
			if bad.under < 4: print("under the ground at ", q, " ground ", g)
		if q.y > g + 6.0:
			bad.high += 1
			if bad.high < 4: print("too high at ", q, " ground ", g)
		if Vector2(q.x, q.z).length() > Planet.EDGE + 0.5: bad.outside += 1
		was = q
	p.stick = Vector2.ZERO
	print("%s: walked %d m in %d s, %s" % [main.planet.theme.id, far, secs, bad])

func _planet() -> void:
	while main.mode != "planet" or main.hud._shade.visible:
		await get_tree().process_frame

func _press(k: String, on: bool) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = OS.find_keycode_from_string(k)
	e.keycode = e.physical_keycode
	e.pressed = on
	Input.parse_input_event(e)

func _touch(n: int, at: Vector2, down: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = n
	e.position = at
	e.pressed = down
	Input.parse_input_event(e)
