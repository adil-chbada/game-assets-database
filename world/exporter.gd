class_name Exporter
extends RefCounted
## Puts the picked models in a folder that drops into any Godot 4 project.
## Supports both local model_library/ copy and On-Demand Cloud Export (GitHub Raw) for Lite builds.

static func cloud_base() -> String:
	if FileAccess.file_exists("res://kawakib.config.json"):
		var cfg: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://kawakib.config.json"))
		if cfg is Dictionary and cfg.has("cdn_base"):
			return str(cfg["cdn_base"])
	return "https://raw.githubusercontent.com/adil-chbada/game-assets-database/main/model_library/"

static func raw_root() -> String:
	if OS.has_feature("editor") or not OS.has_feature("template"):
		return ProjectSettings.globalize_path("res://model_library")
	var beside := OS.get_executable_path().get_base_dir().path_join("model_library")
	return beside if DirAccess.dir_exists_absolute(beside) else ""

static func can_copy() -> bool:
	return not OS.has_feature("web")

static func is_cloud_mode() -> bool:
	return raw_root() == ""

static func has_originals() -> bool:
	var r := raw_root()
	if r == "":
		return false
	return Lib.picks.keys().any(func(id: String) -> bool: return DirAccess.dir_exists_absolute(r.path_join(Lib.models[id].path).path_join("original")))

static func default_folder() -> String:
	var d := OS.get_system_dir(OS.SYSTEM_DIR_DOCUMENTS)
	if d == "" or not DirAccess.dir_exists_absolute(d):
		d = OS.get_user_data_dir()
	return d.path_join("Kawakib")

## Returns {ok, folder, files, bytes, error}.
static func run(ids: Array, folder: String, with_originals: bool) -> Dictionary:
	var root := raw_root()
	var stamp := Time.get_datetime_string_from_system().replace(":", "").replace("T", "-").left(15)
	var base := folder.path_join("pack-" + stamp)
	var out := base.path_join("model_library")
	var sum := {"ok": true, "folder": base, "files": 0, "bytes": 0, "error": ""}
	if DirAccess.make_dir_recursive_absolute(out) != OK:
		return {"ok": false, "error": "ما قدرتش نكتب فـ " + folder}
	if root == "":
		return _run_cloud_export(ids, base, out, sum)
	_copy(root.path_join("shared"), out.path_join("shared"), sum, [])
	var index: Array = []
	# a place brings what it is built of: whole models and surfaces, and the pieces of the kits it uses
	var needs: Variant = JSON.parse_string(FileAccess.get_file_as_string(root.path_join("needs.json")))
	ids = ids.duplicate()
	var from_kits := {}
	for id: String in ids.duplicate():
		for n: String in (needs.get(Lib.models[id].path, []) if needs is Dictionary else []):
			if n.begins_with("kits/"):
				var kit_id := n.get_slice("/", 1)
				if kit_id in ids: continue
				from_kits[kit_id] = true
				for f: String in [n, n + ".import", "kits/" + kit_id + "/LICENSE.txt"]:
					if FileAccess.file_exists(root.path_join(f)):
						DirAccess.make_dir_recursive_absolute(out.path_join(f).get_base_dir())
						if DirAccess.copy_absolute(root.path_join(f), out.path_join(f)) == OK:
							sum.files += 1
							sum.bytes += FileAccess.get_size(root.path_join(f))
			elif n.begins_with("materials/"): _copy(root.path_join(n), out.path_join(n), sum, [])
			elif not n.get_file() in ids: ids.append(n.get_file())
	for id: String in ids: # the surfaces of the models that came along
		for n: String in (needs.get(Lib.models[id].path, []) if needs is Dictionary else []):
			if n.begins_with("materials/") and not DirAccess.dir_exists_absolute(out.path_join(n)): _copy(root.path_join(n), out.path_join(n), sum, [])
	for id: String in ids:
		var d: Dictionary = Lib.models[id]
		index.append(d.path)
		_copy(root.path_join(d.path), out.path_join(d.path), sum, [] if with_originals else ["original"])
	for id: String in ids:
		if Lib.looks.has(id):
			var l: Dictionary = Lib.look(id)
			var w: String = l.get("wear", "")
			if w != "" and not "wear" in ids:
				from_kits["wear"] = true
				_copy(root.path_join("kits/wear"), out.path_join("kits/wear"), sum, [])
			var h: String = l.get("hold", "")
			if h != "" and Lib.models.has(h) and not h in ids:
				ids.append(h)
				index.append(Lib.models[h].path)
				_copy(root.path_join(Lib.models[h].path), out.path_join(Lib.models[h].path), sum, [] if with_originals else ["original"])
			_write(out.path_join(Lib.models[id].path).path_join(id + "_mine.tscn"), mine(id), sum)
	var credit_ids := ids.duplicate()
	for k: String in from_kits:
		if Lib.models.has(k) and not k in credit_ids:
			credit_ids.append(k)
	_write(out.path_join("index.json"), JSON.stringify(index, " "), sum)
	_write(out.path_join("CREDITS.md"), credits(credit_ids), sum)
	_write(out.path_join("README.md"), readme(ids), sum)
	return sum

static func take_command(ids: Array) -> String:
	var all := PackedStringArray(ids)
	for sp: String in Lib.piece_picks.keys():
		all.append(sp)
	return "python3 library_tools/take.py /path/to/godot_project " + " ".join(all)

## The person as you changed them: the same model with the look written on top.
static func mine(id: String) -> String:
	var l: Dictionary = Lib.look(id)
	var s := "[gd_scene format=3]\n\n[ext_resource type=\"PackedScene\" path=\"res://model_library/%s/%s.tscn\" id=\"1\"]\n" % [Lib.models[id].path, id]
	s += "[ext_resource type=\"Script\" path=\"res://model_library/shared/look.gd\" id=\"2\"]\n\n"
	s += "[node name=\"%s\" instance=ExtResource(\"1\")]\nscript = ExtResource(\"2\")\n" % (id.to_pascal_case() + "Mine")
	for k: String in l:
		s += "%s = %s\n" % [k, var_to_str(PackedStringArray(l[k])) if k == "without" else var_to_str(l[k])]
	return s

static func _copy(from: String, to: String, sum: Dictionary, skip: Array) -> void:
	DirAccess.make_dir_recursive_absolute(to)
	var d := DirAccess.open(from)
	if d == null:
		sum.ok = false
		sum.error = "ما لقيتش " + from.get_file()
		return
	for f in d.get_files():
		if d.copy(from.path_join(f), to.path_join(f)) == OK:
			sum.files += 1
			sum.bytes += FileAccess.get_size(from.path_join(f))
		else:
			sum.ok = false
			sum.error = "ما تكوبياش " + f
	for s in d.get_directories():
		if not s in skip:
			_copy(from.path_join(s), to.path_join(s), sum, [])

static func _write(path: String, text: String, sum: Dictionary) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		sum.ok = false
		sum.error = "ما تكتبش " + path.get_file()
		return
	f.store_string(text)
	sum.files += 1

static func credits(ids: Array) -> String:
	var s := "# Where these models come from\n\n"
	for id: String in ids:
		var d: Dictionary = Lib.models[id]
		s += "## %s (%s)\n\n" % [d.name_en, id]
		s += "- Author: %s\n- Source: %s, %s\n- Licence: %s, %s\n- Credit required: %s\n" % [d.author, d.source, d.source_page, d.licence, d.licence_url, "yes" if d.credit_required else "no"]
		if d.credit_required:
			s += "- Credit line: %s\n" % d.credit_text
		if not d.moves_from.is_empty():
			s += "- Moves: %s\n" % "; ".join(PackedStringArray(d.moves_from))
		s += "\n"
	return s

static func readme(ids: Array) -> String:
	var s := "# Model pack from Kawakib\n\n"
	s += "1. Copy the `model_library` folder to the root of your Godot 4 project, so its path is `res://model_library`.\n"
	s += "2. Open the project once so Godot imports the files.\n"
	s += "3. Drag a scene into your level, or load it:\n\n```gdscript\n"
	var first: Dictionary = Lib.models[ids[0]] if ids.size() > 0 else {}
	if not first.is_empty():
		s += "var it = load(\"res://model_library/%s/%s.tscn\").instantiate()\nadd_child(it)\n" % [first.path, first.id]
		if not first.clips.is_empty():
			s += "it.find_children(\"*\", \"AnimationPlayer\", true, false)[0].play(\"%s\")\n" % ("walk" if first.clips.has("walk") else first.clips.keys()[0])
	s += "```\n\nModels face +Z and are in metres. `model.json` beside each one holds its clips, the speed of each walk (so feet do not slide), its history and its licence. Credits you must show are in `CREDITS.md`.\n\n"
	var own := PackedStringArray()
	for id: String in ids:
		if Lib.looks.has(id):
			own.append("`%s_mine.tscn`" % id)
	if own.size() > 0:
		s += "People you changed (body, hair, height) are ready as scenes of their own: %s. Click the root node to change them further.\n\n" % ", ".join(own)
	s += "| id | name | triangles | clips |\n|---|---|---|---|\n"
	for id: String in ids:
		var d: Dictionary = Lib.models[id]
		s += "| %s | %s | %d | %s |\n" % [id, d.name_en, d.versions[-1].tris, ", ".join(PackedStringArray(d.clips.keys()))]
	return s

## Cloud export fallback when local model_library/ is not bundled beside Kawakib.exe (Lite build).
static func _run_cloud_export(ids: Array, base: String, out: String, sum: Dictionary) -> Dictionary:
	var cbase := cloud_base()
	var ps := "# Kawakib Cloud Export Script (Windows PowerShell)\n"
	var sh := "#!/bin/bash\n# Kawakib Cloud Export Script (Linux/macOS)\nset -e\n"
	var manifest := []
	for id: String in ids:
		if not Lib.models.has(id):
			continue
		var d: Dictionary = Lib.models[id]
		var rel: String = d.path
		var dst_dir := out.path_join(rel)
		DirAccess.make_dir_recursive_absolute(dst_dir)
		var url_glb := cbase + rel + "/" + id + ".glb"
		var url_json := cbase + rel + "/model.json"
		var url_tscn := cbase + rel + "/" + id + ".tscn"
		manifest.append({"id": id, "path": rel, "glb_url": url_glb, "tscn_url": url_tscn, "json_url": url_json})
		ps += "New-Item -ItemType Directory -Force -Path \"model_library/%s\" | Out-Null\n" % rel
		ps += "Invoke-WebRequest -Uri \"%s\" -OutFile \"model_library/%s/%s.glb\"\n" % [url_glb, rel, id]
		ps += "Invoke-WebRequest -Uri \"%s\" -OutFile \"model_library/%s/model.json\"\n" % [url_json, rel]
		sh += "mkdir -p \"model_library/%s\"\n" % rel
		sh += "curl -fsSL \"%s\" -o \"model_library/%s/%s.glb\"\n" % [url_glb, rel, id]
		sh += "curl -fsSL \"%s\" -o \"model_library/%s/model.json\"\n" % [url_json, rel]
	_write(base.path_join("download_from_github.ps1"), ps, sum)
	_write(base.path_join("download_from_github.sh"), sh, sum)
	_write(out.path_join("cloud_manifest.json"), JSON.stringify({"cloud_base": cbase, "models": manifest}, " "), sum)
	_write(out.path_join("CREDITS.md"), credits(ids), sum)
	_write(out.path_join("README.md"), readme(ids) + "\n> Lite Build Cloud Mode: run `download_from_github.ps1` (Windows) or `bash download_from_github.sh` (Linux/macOS) to download the selected `.glb` files from GitHub.\n", sum)
	return sum
