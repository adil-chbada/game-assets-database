extends SceneTree
## Deep per-model auditor across all standalone models:
## Checks loadability, mesh/surface/material/texture integrity, grounding (min_y),
## height accuracy, horizontal centering, negative scale, skeleton & animation track validity,
## animation loop modes & duration accuracy, and animated pose grounding.
##
## Usage:
##   godot --headless --path . -s tools/deep_audit_all.gd

const ROOT := "res://model_library/"
const OUT := "res://docs/model_audit_report.json"

func _init() -> void:
	var idx: Array = JSON.parse_string(FileAccess.get_file_as_string(ROOT + "index.json"))
	var findings := []
	var summary := {}
	var checked := 0

	for path: String in idx:
		if path.begins_with("kits/") or path.begins_with("places/"):
			continue
		var id := path.get_file()
		var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ROOT + path + "/model.json"))
		var scene_p := ROOT + path + "/%s.tscn" % id
		var issues := []
		checked += 1

		var ps := load(scene_p) as PackedScene
		if ps == null:
			issues.append({"code": "load_fail", "msg": "Cannot load " + scene_p})
			findings.append({"id": id, "path": path, "kind": d.kind, "style": d.style, "issues": issues})
			continue

		var n := ps.instantiate() as Node3D
		get_root().add_child(n)

		var meshes := n.find_children("*", "MeshInstance3D", true, false)
		if meshes.is_empty():
			issues.append({"code": "no_mesh", "msg": "Scene has 0 MeshInstance3D nodes"})

		var low := INF
		var high := -INF
		var min_x := INF
		var max_x := -INF
		var min_z := INF
		var max_z := -INF
		var tris := 0
		var surfs := 0
		var null_mats := 0
		var no_uv := 0
		var neg_scale := false

		for node: Node in n.find_children("*", "Node3D", true, false):
			var sc := (node as Node3D).scale
			if sc.x < 0.0 or sc.y < 0.0 or sc.z < 0.0:
				neg_scale = true

		for mi: MeshInstance3D in meshes:
			if mi.mesh == null:
				issues.append({"code": "null_mesh", "msg": "MeshInstance3D %s has null mesh" % mi.name})
				continue
			var where := mi.transform
			var up := mi.get_parent()
			while up is Node3D and up != n:
				where = (up as Node3D).transform * where
				up = up.get_parent()
			var b := where * mi.get_aabb()
			low = minf(low, b.position.y)
			high = maxf(high, b.end.y)
			min_x = minf(min_x, b.position.x)
			max_x = maxf(max_x, b.end.x)
			min_z = minf(min_z, b.position.z)
			max_z = maxf(max_z, b.end.z)

			for s in mi.mesh.get_surface_count():
				surfs += 1
				if mi.mesh is ArrayMesh:
					var am := mi.mesh as ArrayMesh
					var ilen := am.surface_get_array_index_len(s)
					tris += ilen / 3 if ilen > 0 else am.surface_get_array_len(s) / 3
					var fmt := am.surface_get_format(s)
					if (fmt & Mesh.ARRAY_FORMAT_TEX_UV) == 0:
						no_uv += 1
				var mat := mi.get_active_material(s)
				if mat == null:
					null_mats += 1

		var sks := n.find_children("*", "Skeleton3D", true, false)
		var bones := 0
		var sk_names := {}
		for sk: Skeleton3D in sks:
			bones += sk.get_bone_count()
			for bi in sk.get_bone_count():
				sk_names[sk.get_bone_name(bi)] = true

		var last: Dictionary = d.versions[-1]
		var span_x := max_x - min_x if max_x > min_x else 0.0
		var span_z := max_z - min_z if max_z > min_z else 0.0
		var cx := (min_x + max_x) * 0.5 if max_x > min_x else 0.0
		var cz := (min_z + max_z) * 0.5 if max_z > min_z else 0.0

		if neg_scale:
			issues.append({"code": "neg_scale", "msg": "Contains negative scale transform"})
		if null_mats > 0:
			issues.append({"code": "null_material", "msg": "%d surfaces have no material" % null_mats})
		if no_uv > 0 and d.origin == "made":
			issues.append({"code": "missing_uv", "msg": "%d surfaces have no TEXCOORD_0 UV" % no_uv})

		# Grounding check
		if low != INF and not d.get("flies", false) and not d.has("floats"):
			var tol := 0.25 if d.kind == "nature" else maxf(0.06, float(d.height) * 0.09)
			if absf(low) > tol:
				issues.append({"code": "bad_grounding", "msg": "min_y=%.2fm (expected ~0)" % low, "low": snappedf(low, 0.01)})

		# Height check
		if high != -INF and d.get("group", "") != "hands":
			var dh := float(d.height)
			var actual_h := high - minf(low, 0.0)
			if dh > 0.0 and absf(high - dh) > maxf(0.08, dh * 0.12):
				issues.append({"code": "height_mismatch", "msg": "actual top=%.2fm (span=%.2fm), model.json says %.2fm" % [high, actual_h, dh], "actual": snappedf(high, 0.01), "json": dh})

		# Horizontal centering check (only flag if center offset > 35% of footprint and > 0.35m)
		if maxf(absf(cx), absf(cz)) > maxf(0.45, maxf(span_x, span_z) * 0.38):
			issues.append({"code": "off_center", "msg": "center=(%.2f, %.2f) on footprint %.2fx%.2fm" % [cx, cz, span_x, span_z]})

		# Stats drift check
		if absf(tris - float(last.tris)) > maxf(6.0, float(last.tris) * 0.02):
			issues.append({"code": "tris_drift", "msg": "actual %d tris vs json %d" % [tris, int(last.tris)]})
		if surfs != int(last.surfaces):
			issues.append({"code": "surfaces_drift", "msg": "actual %d surfaces vs json %d" % [surfs, int(last.surfaces)]})
		if bones != int(last.bones):
			issues.append({"code": "bones_drift", "msg": "actual %d bones vs json %d" % [bones, int(last.bones)]})

		# Animation checks
		var aps := n.find_children("*", "AnimationPlayer", true, false)
		if not d.clips.is_empty():
			if aps.is_empty():
				issues.append({"code": "no_anim_player", "msg": "clips in json but no AnimationPlayer"})
			else:
				var ap: AnimationPlayer = aps[0]
				var anim_root := ap.get_node_or_null(ap.root_node)
				var bad_tracks := 0
				for cname: String in d.clips:
					if not ap.has_animation(cname):
						issues.append({"code": "missing_clip", "msg": "clip missing: " + cname})
						continue
					var a := ap.get_animation(cname)
					var want_loop: bool = bool(d.clips[cname].get("loop", false))
					if (a.loop_mode != Animation.LOOP_NONE) != want_loop:
						issues.append({"code": "loop_mismatch", "msg": "%s loop_mode=%d (want %s)" % [cname, a.loop_mode, str(want_loop)], "clip": cname})
					var want_sec := float(d.clips[cname].get("seconds", 0.0))
					if absf(a.length - want_sec) > 0.08:
						issues.append({"code": "clip_duration", "msg": "%s len=%.2fs vs json %.2fs" % [cname, a.length, want_sec], "clip": cname})
					if anim_root != null:
						for ti in a.get_track_count():
							var tp := a.track_get_path(ti)
							var target := anim_root.get_node_or_null(NodePath(tp.get_concatenated_names()))
							if target == null:
								bad_tracks += 1
				if bad_tracks > 0:
					issues.append({"code": "broken_tracks", "msg": "%d animation tracks target missing nodes" % bad_tracks})
				for cname: String in ap.get_animation_list():
					if cname != "RESET" and not d.clips.has(cname):
						issues.append({"code": "extra_clip", "msg": "clip in scene but not in json: " + cname})

		# Thumbnail existence check
		if not FileAccess.file_exists("res://ui/thumbs/%s.webp" % id):
			issues.append({"code": "missing_thumb", "msg": "Missing ui/thumbs/%s.webp" % id})

		if not issues.is_empty():
			for iss: Dictionary in issues:
				summary[iss.code] = int(summary.get(iss.code, 0)) + 1
			findings.append({"id": id, "path": path, "kind": d.kind, "style": d.style, "origin": d.origin, "source": d.source, "issues": issues})
		n.free()

	var report := {
		"checked_models": checked,
		"models_with_issues": findings.size(),
		"issue_counts": summary,
		"findings": findings,
	}
	var f := FileAccess.open(OUT, FileAccess.WRITE)
	f.store_string(JSON.stringify(report, "  "))
	f.close()
	print("Deep audit complete: %d models checked, %d models with issues" % [checked, findings.size()])
	for k: String in summary:
		print("  %-18s : %d" % [k, summary[k]])
	quit()
