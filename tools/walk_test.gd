extends Node
## Measures how much the feet slide: the model walks at the speed written in its data file while its soles are watched.
## godot --path . res://tools/walk_test.tscn -- [ids]   (works headless)
func _ready() -> void:
	var only := OS.get_cmdline_user_args()
	var worst := []
	for id in Lib.order:
		if only.size() > 0 and not id in only:
			continue
		var d: Dictionary = Lib.models[id]
		for c: String in ["walk", "walk_fast", "trot", "run", "sprint"]:
			if not d.clips.has(c):
				continue
			var a := Actor.make(id)
			add_child(a)
			a.set_process(false)
			var sk: Skeleton3D = a.body.find_children("*", "Skeleton3D", true, false)[0]
			var feet := []
			for i in sk.get_bone_count():
				var n := sk.get_bone_name(i).to_lower()
				if sk.get_bone_children(i).is_empty() and ("foot" in n or "toe" in n or "leg" in n or "hoof" in n or "paw" in n):
					feet.append(i)
			if feet.is_empty():
				a.free()
				continue
			a.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
			a.play(c, 0.0)
			var n := 48
			var step: float = a.ap.get_animation(c).length / n
			var track := []
			for k in n + 1:
				a.ap.seek(fmod(k * step, a.ap.get_animation(c).length), true)
				var row := []
				for f: int in feet:
					row.append(sk.global_transform * sk.get_bone_global_pose(f).origin)
				track.append(row)
			var low := INF
			for r: Array in track:
				for p: Vector3 in r:
					low = minf(low, p.y)
			var v := []
			for k in n:
				for f in feet.size():
					var p: Vector3 = track[k][f]
					var q: Vector3 = track[k + 1][f]
					if p.y < low + d.height * 0.02 and q.y < low + d.height * 0.02:
						v.append(-(q.z - p.z) / step)
			if v.size() > 4:
				v.sort()
				var real: float = v[v.size() / 2]
				var said: float = d.clips[c].speed
				worst.append([absf(real - said) / maxf(real, 0.2), id, c, said, real])
			a.free()
	worst.sort_custom(func(x: Array, y: Array) -> bool: return x[0] > y[0])
	for w: Array in worst:
		if w[0] > 0.12:
			print("%-20s %-10s data %.2f m/s, feet %.2f m/s, off by %d%%" % [w[1], w[2], w[3], w[4], int(w[0] * 100)])
	print("walk test: ", worst.size(), " gaits, ", worst.filter(func(w: Array) -> bool: return w[0] > 0.12).size(), " off by more than 12%")
	get_tree().quit()
