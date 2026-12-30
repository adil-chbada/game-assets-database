extends Node
## Looks for the weak models, by numbers: weight, far versions, loops that jump, feet under the ground, limbs that snap.
## godot --headless --path . res://tools/audit.tscn -- [ids]      writes docs/audit.json
## the realistic dead carry real pictures, and the anime people carry six face shapes, so each has a target of its own
const BUDGET := {
	"creatures/realistic": [6000, 2.8], "people/anime": [13500, 7.5],
	"people": [10000, 5.5], "animals": [4000, 2.0], "creatures": [6000, 1.0],
	"machines": [8500, 2.0], "nature": [8000, 3.5],
	"props": [6000, 3.5], "buildings": [15000, 9.0], "vehicles": [18000, 6.5],
}
var out := {}
var id := ""

func note(kind: String, text: String, weight: float) -> void:
	if not out.has(id):
		out[id] = []
	out[id].append([kind, text, snappedf(weight, 0.01)])

func _ready() -> void:
	var only := OS.get_cmdline_user_args()
	for i in Lib.order:
		if only.size() == 0 or i in only:
			id = i
			_one(Lib.models[i])
	var list := out.keys()
	var sum := func(k: String) -> float: return out[k].reduce(func(a: float, x: Array) -> float: return a + x[2], 0.0)
	list.sort_custom(func(a: String, b: String) -> bool: return sum.call(a) > sum.call(b))
	for k: String in list:
		print("%5.1f %s" % [sum.call(k), k])
		for x: Array in out[k]:
			print("        ", x[0], ": ", x[1])
	print("audit: ", Lib.order.size() if only.is_empty() else only.size(), " models, ", list.size(), " with notes")
	var f := FileAccess.open("res://docs/audit.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(out, " "))
	get_tree().quit()

func _one(d: Dictionary) -> void:
	if d.kind in ["kits", "places"]:
		return
	var v: Dictionary = d.versions[-1]
	var b: Array = BUDGET.get(d.kind + "/" + d.style, BUDGET.get(d.kind, [10000, 5.0]))
	if v.tris > b[0]: note("weight", "%d triangles, target %d" % [v.tris, b[0]], v.tris / b[0] - 1.0)
	var mb: float = v.get("vram", {}).get("total", 0) / 1048576.0
	if mb > b[1]: note("memory", "%.1f MB, target %.1f" % [mb, b[1]], mb / b[1] - 1.0)
	var n := Lib.spawn(id)
	add_child(n)
	var far := 0
	var all := 0
	var levels := 99
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			var q := RenderingServer.mesh_get_surface(mi.mesh.get_rid(), s)
			var lods: Array = q.get("lods", [])
			var full: int = q.get("index_count", 0) / 3
			all += full
			levels = mini(levels, lods.size())
			far += full if lods.is_empty() else (lods[-1].index_data as PackedByteArray).size() / (2 if q.vertex_count <= 65535 else 4) / 3
	if all > 400 and far > all * 0.35:
		note("far", "%d of %d triangles are still drawn far away" % [far, all], 0.6 * far / all * minf(all / 4000.0, 1.5))
	var ap := Lib.anim_of(n)
	if ap:
		_moves(d, n, ap)
	n.free()

var _soles := []

## The points that touch the ground at rest, with the bones that carry them.
func _find_soles(n: Node3D, h: float) -> void:
	_soles.clear()
	for mi: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if mi.skin == null or mi.name in ["Cape", "Sword", "Shield", "Staff", "Axe", "Knife", "Book"]: continue # what hangs or is held may touch the ground
		var sk: Skeleton3D = mi.get_node(mi.skeleton)
		for s in mi.mesh.get_surface_count():
			var a := mi.mesh.surface_get_arrays(s)
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var bo: PackedInt32Array = a[Mesh.ARRAY_BONES]
			var we: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
			var per := bo.size() / v.size()
			var got := []
			for i in v.size():
				var rest := Vector3.ZERO
				var l := []
				for k in per:
					var w := we[i * per + k]
					if w > 0.01:
						var j := bo[i * per + k]
						var bn := mi.skin.get_bind_name(j)
						var idx := sk.find_bone(bn) if bn != &"" else mi.skin.get_bind_bone(j)
						var q: Vector3 = mi.skin.get_bind_pose(j) * v[i]
						l.append([idx, w, q])
						rest += w * (sk.global_transform * sk.get_bone_global_rest(idx) * q)
				if rest.y < h * 0.05: got.append(l)
			var every := maxi(1, got.size() / 120)
			for i in range(0, got.size(), every): _soles.append([sk, got[i]])

func _low() -> float:
	var y := INF
	for e: Array in _soles:
		var p := 0.0
		for w: Array in e[1]: p += w[1] * (e[0].global_transform * e[0].get_bone_global_pose(w[0]) * w[2]).y
		y = minf(y, p)
	return y

func _moves(d: Dictionary, n: Node3D, ap: AnimationPlayer) -> void:
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var sks := n.find_children("*", "Skeleton3D", true, false)
	if sks.is_empty():
		return
	var sk: Skeleton3D = sks[0]
	var h: float = d.height
	_find_soles(n, h)
	var pose := func() -> Array:
		var r := []
		for i in sk.get_bone_count():
			r.append((sk.global_transform * sk.get_bone_global_pose(i)).origin)
		return r
	if d.kind == "people" or d.kind == "animals":
		for c: String in ["idle", "walk", "run"]:
			if not d.clips.has(c): note("moves", "no " + c, 1.0)
	if d.clips.size() < 3: note("moves", "only %d clips" % d.clips.size(), 1.5)
	for c: String in d.clips:
		var a := ap.get_animation(c)
		ap.play(c, 0.0)
		var step := 1.0 / 30.0
		var k := int(a.length / step)
		if k < 2: continue
		var track := []
		for i in k + 1:
			ap.seek(minf(i * step, a.length - 0.001), true)
			track.append(pose.call())
		# a loop that does not close
		if a.loop_mode != Animation.LOOP_NONE:
			var gap := 0.0
			for i in sk.get_bone_count(): gap = maxf(gap, (track[0][i] - track[-1][i]).length())
			var usual := 0.0
			for t in range(1, track.size()):
				for i in sk.get_bone_count(): usual = maxf(usual, (track[t][i] - track[t - 1][i]).length())
			if gap > maxf(usual * 1.6, h * 0.02): note("loop", "%s jumps %.0f cm where it starts again" % [c, gap * 100], gap / h * 6.0)
		# a limb that snaps in one frame
		var worst := 0.0
		var who := 0
		var when := 0.0
		for t in range(1, track.size() - 1):
			for i in sk.get_bone_count():
				var j: float = (track[t + 1][i] - 2.0 * track[t][i] + track[t - 1][i]).length()
				if j > worst: worst = j; who = i; when = t * step
		if worst > h * 0.16: note("snap", "%s: %s snaps %.0f cm at %.2f s" % [c, sk.get_bone_name(who), worst * 100, when], worst / h * 2.0)
		# feet under the ground or in the air
		if not _soles.is_empty() and not d.get("flies", false) and not c in ["death", "spawn",  "jump_air", "jump_start", "jump_land", "jump", "roll", "sit", "lie", "swim", "climb"]:
			var lo := INF
			var hi := -INF
			for i in 6:
				ap.seek(a.length * i / 6.0, true)
				var y := _low()
				lo = minf(lo, y)
				hi = maxf(hi, y)
			if lo < -h * 0.035: note("ground", "%s goes %.0f cm under the ground" % [c, -lo * 100], -lo / h * 5.0)
			if lo > h * 0.03: note("ground", "%s floats %.0f cm" % [c, lo * 100], lo / h * 5.0)
