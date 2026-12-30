extends Node
## The models database: what every model is, where it came from, what was picked and what was measured.

signal picks_changed

const ROOT := "res://model_library/"
const PICKS := "user://picks.json"
const PIECE_PICKS := "user://piece_picks.json"
const COLLECTIONS := "user://collections.json"
const MEASURES := "user://measures.json"
const LOOKS := "user://looks.json"
const SETTINGS := "user://settings.json"

const KIND_AR := {"people": "ناس", "animals": "حيوانات", "creatures": "كائنات", "machines": "روبويات", "nature": "شجر ونباتات", "props": "أثاث وقطع", "buildings": "بنايات", "vehicles": "مركبات", "places": "أماكن للماب", "kits": "أطقم ديال القطع"}
const KIND_EN := {"people": "People", "animals": "Animals", "creatures": "Creatures", "machines": "Robots", "nature": "Nature", "props": "Props", "buildings": "Buildings", "vehicles": "Vehicles", "places": "Places", "kits": "Modular Kits"}
const LIVING := ["people", "animals", "creatures", "machines", "nature"]
const STYLE_AR := {"realistic": "واقعي", "cartoon": "كرتون", "anime": "أنمي"}
const STYLE_EN := {"realistic": "Realistic", "cartoon": "Cartoon", "anime": "Anime"}
const ERA_AR := {"any": "كل زمان", "past": "الماضي", "present": "الحاضر", "future": "المستقبل"}
const ERA_EN := {"any": "Any Era", "past": "Past", "present": "Present", "future": "Future"}
const ORIGIN_AR := {
	"changed_from_ours": "خدينا واحد من المكتبة وبدلناه",
	"downloaded": "تيليشارجيناه",
	"downloaded_changed": "تيليشارجيناه وبدلنا فيه",
	"made": "صايبناه حنا",
	"assembled": "ركبناه حنا من قطع تيليشارجيناهم",
}

var models: Dictionary = {}
var order: Array[String] = []
var planets: Dictionary = {}
var planet_order: Array[String] = []
var picks: Dictionary = {}
var piece_picks: Dictionary = {}
var collections: Dictionary = {}
var measures: Dictionary = {}
var looks: Dictionary = {}
var settings := {"quality": 2, "sound": true, "fps": false, "chosen": false, "lang": "ar"}
var _cache: Dictionary = {}
var _lineage: Dictionary = {}
var _timeline: Dictionary = {}

func _enter_tree() -> void:
	# the untouched originals are heavy, so a build carries most of them in a file of their own
	if OS.has_feature("template") and not OS.has_feature("web") and not OS.has_feature("mobile"):
		for dir: String in [OS.get_executable_path().get_base_dir(), OS.get_user_data_dir()]:
			for f in DirAccess.get_files_at(dir):
				if (f.begins_with("originals") or f.begins_with("more")) and f.ends_with(".pck"): ProjectSettings.load_resource_pack(dir.path_join(f))
	if OS.has_feature("mobile"): # everything is inside, and still comes group by group so that the phone does not wait
		_man = _json("res://planets/groups.json", {})
	for path: String in _json(ROOT + "index.json", []):
		var d: Dictionary = _json(ROOT + path + "/model.json", {})
		if d.is_empty():
			continue
		d["path"] = path
		models[d.id] = d
		order.append(d.id)
	for name: String in _json("res://planets/index.json", []):
		var p: Dictionary = _json("res://planets/%s.json" % name, {})
		if not p.is_empty():
			planets[p.id] = p
			planet_order.append(p.id)
	picks = _json(PICKS, {})
	for id: String in picks.keys():
		if not models.has(id):
			picks.erase(id)
	piece_picks = _json(PIECE_PICKS, {})
	collections = _json(COLLECTIONS, {})
	measures = _json(MEASURES, {})
	looks = _json(LOOKS, {})
	if OS.has_feature("mobile"):
		settings.quality = 1
		Engine.max_fps = 60
	settings.merge(_json(SETTINGS, {}), true)
	if OS.has_feature("mobile") and not settings.chosen:
		settings.quality = 1
	settings.quality = int(settings.quality)

func _json(path: String, other: Variant) -> Variant:
	if not FileAccess.file_exists(path):
		return other
	var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return other if v == null else v

func _save(path: String, v: Variant) -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(v, " "))

# ---- models

func find(filter: Dictionary) -> Array[String]:
	var out: Array[String] = []
	for id in order:
		var ok := true
		for k: String in filter:
			var want: Variant = filter[k]
			if want is Array:
				ok = ok and models[id].get(k) in want
			elif want != "":
				ok = ok and models[id].get(k) == want
		if ok:
			out.append(id)
	return out

func scene_path(id: String, version: int = 1) -> String:
	var d: Dictionary = models[id]
	if version <= 0: # 0 is the untouched original, -1 is our version before this one
		return (ROOT + d.path + "/" + d.versions[0 if version == 0 else -2].file).simplify_path()
	return ROOT + "%s/%s.tscn" % [d.path, id]

## Resolve any exact version index (0..versions.size()-1, or negative from end).
func scene_path_at(id: String, idx: int) -> String:
	var d: Dictionary = models[id]
	var vers: Array = d.versions
	if idx < 0:
		idx += vers.size()
	idx = clampi(idx, 0, vers.size() - 1)
	if idx == vers.size() - 1:
		return ROOT + "%s/%s.tscn" % [d.path, id]
	return (ROOT + d.path + "/" + String(vers[idx].file)).simplify_path()

func has_version_at(id: String, idx: int) -> bool:
	var vers: Array = models[id].versions
	if idx < 0:
		idx += vers.size()
	if idx < 0 or idx >= vers.size():
		return false
	return ResourceLoader.exists(scene_path_at(id, idx))

func version_at(id: String, idx: int) -> Dictionary:
	var vers: Array = models[id].versions
	if idx < 0:
		idx += vers.size()
	return vers[clampi(idx, 0, vers.size() - 1)]

func available_older_versions(id: String) -> Array[int]:
	var out: Array[int] = []
	var vers: Array = models[id].versions
	for i in range(0, vers.size() - 1):
		if has_version_at(id, i):
			out.append(i)
	return out

func has_original(id: String) -> bool:
	return models[id].versions.size() > 1 and ResourceLoader.exists(scene_path(id, 0))

## True when we changed it more than once, and the older file is here.
func has_older(id: String) -> bool:
	return models[id].versions.size() > 2 and ResourceLoader.exists(scene_path(id, -1))

func spawn(id: String, version: int = 1) -> Node3D:
	return _spawn_path(scene_path(id, version))

func spawn_at(id: String, idx: int) -> Node3D:
	return _spawn_path(scene_path_at(id, idx))

func _spawn_path(p: String) -> Node3D:
	if not _cache.has(p):
		if not ResourceLoader.exists(p):
			return null
		_cache[p] = load(p)
	var res: Variant = _cache[p]
	return (res as PackedScene).instantiate() if res is PackedScene else null

## Safely deletes an archived older version (never the latest active version) from disk and model.json.
func prune_version(id: String, idx: int) -> bool:
	if OS.has_feature("web") or OS.has_feature("mobile"):
		return false
	var d: Dictionary = models[id]
	var vers: Array = d.versions
	if idx < 0:
		idx += vers.size()
	if idx < 0 or idx >= vers.size() - 1:
		return false
	var rel := String(vers[idx].get("file", ""))
	if rel != "" and rel != "%s.glb" % id:
		var abs_path := ProjectSettings.globalize_path((ROOT + d.path + "/" + rel).simplify_path())
		if FileAccess.file_exists(abs_path):
			DirAccess.remove_absolute(abs_path)
		if FileAccess.file_exists(abs_path + ".import"):
			DirAccess.remove_absolute(abs_path + ".import")
	_cache.erase(scene_path_at(id, idx))
	vers.remove_at(idx)
	d.versions = vers
	var mj_path := ProjectSettings.globalize_path(ROOT + d.path + "/model.json")
	var out_d := d.duplicate()
	out_d.erase("path")
	var f := FileAccess.open(mj_path, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(out_d, " "))
		f.close()
	return true

## Reads the scenes of these models beside the game, so that walking stays smooth.
func warm(ids: Array) -> void:
	var l := []
	for id: String in ids:
		var p := scene_path(id)
		if not is_set(id) and not _cache.has(p) and ResourceLoader.exists(p) and ResourceLoader.load_threaded_request(p) == OK:
			l.append(p)
	for p: String in l:
		while ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			await get_tree().process_frame
		_cache[p] = ResourceLoader.load_threaded_get(p)

## Lets go of what the last planet loaded, so only one planet stays in memory.
func forget_scenes() -> void:
	_cache.clear()

func version(id: String, v: int) -> Dictionary:
	var list: Array = models[id].versions
	return list[0] if v == 0 else list[-2 if v < 0 else -1]

## A kit or a place: many models in one, shown by a board.
func is_set(id: String) -> bool:
	return models[id].kind in ["kits", "places"]

func moves(id: String) -> Array:
	return models[id].clips.keys()

# ---- in a browser each planet comes on its own, the first time you land there

var _here := {}
var _man := {}
var _busy := false

## a planet's models come in groups, so that you land first and the rest arrives while you walk
func groups(planet: String) -> Array:
	return _man.get("groups", {}).get(planet, [])

## what: a planet, a place, "loose", or a group of a planet such as "realistic:3"
func bring(what: String, tell: Callable) -> bool:
	if not OS.has_feature("web"):
		return true
	while _busy:
		await get_tree().process_frame
	_busy = true
	var ok := await _bring(what, tell)
	_busy = false
	return ok

func _bring(what: String, tell: Callable) -> bool:
	if _man.is_empty():
		var m: Variant = await _get_file("planets.json", Callable())
		if m == null:
			return false
		_man = JSON.parse_string((m as PackedByteArray).get_string_from_utf8())
	var want: Array = _man.use.get(what, []).filter(func(p: String) -> bool: return not _here.has(p))
	var all := 0.0
	for k: String in want:
		for p: Dictionary in _man.packs[k]:
			all += p.bytes
	var got := 0.0
	for k: String in want:
		var path := "/tmp/%s.pck" % k.replace(":", "_g")
		var tight := PackedByteArray()
		for p: Dictionary in _man.packs[k]:
			var before := got
			var b: Variant = await _get_file(p.file, func(n: int) -> void:
				if tell.is_valid(): tell.call((before + n) / all, all))
			if b == null:
				return false
			tight.append_array(b)
			got += p.bytes
		var f := FileAccess.open(path, FileAccess.WRITE)
		f.store_buffer(tight.decompress(int(_man.packs[k][0].raw), FileAccess.COMPRESSION_ZSTD))
		f.close()
		if not ProjectSettings.load_resource_pack(path):
			return false
		_here[k] = true
	return true

func _get_file(file: String, tell: Callable) -> Variant:
	var base: String = JavaScriptBridge.eval("window.KAWAKIB_PACK_BASE || new URL('.', document.baseURI).href", true)
	for attempt in 3:
		var h := HTTPRequest.new()
		h.use_threads = false
		h.download_chunk_size = 1048576
		add_child(h)
		var out := []
		h.request_completed.connect(func(r: int, code: int, _hd: PackedStringArray, body: PackedByteArray) -> void: out.append([r, code, body]))
		if h.request(base + file) == OK:
			while out.is_empty():
				if tell.is_valid():
					tell.call(h.get_downloaded_bytes())
				await get_tree().process_frame
		h.queue_free()
		if not out.is_empty() and out[0][0] == HTTPRequest.RESULT_SUCCESS and out[0][1] == 200:
			return out[0][2]
	return null

## Does this model answer the word? Names in both languages, kind, group, what games it is for, its moves, and the pieces inside a kit.
var _hay := {}
func answers(id: String, t: String) -> bool:
	if t.strip_edges() == "":
		return true
	if not _hay.has(id):
		var d: Dictionary = models[id]
		var w := PackedStringArray([d.name_ar, d.name_en, d.id, d.kind, KIND_AR[d.kind], ERA_AR[d.era], STYLE_AR[d.style], d.style, "robot" if d.kind == "machines" else "", d.author, d.get("group", ""), d.get("games", ""), " ".join(PackedStringArray(d.clips.keys())), " ".join(PackedStringArray(d.get("tags", [])))])
		if d.kind == "kits":
			var k: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://model_library/kits/%s/kit.json" % id))
			if k is Dictionary:
				for p: Dictionary in k.pieces: w.append(p.id)
		_hay[id] = " ".join(w).to_lower()
	for word in t.to_lower().split(" ", false):
		if not word in _hay[id]:
			return false
	return true

## A planet takes every model of its style and eras, or only the ones its file names.
func lives_on(id: String, t: Dictionary) -> bool:
	if t.has("only"):
		return id in t.only
	if t.has("only_kinds"):
		return models[id].kind in t.only_kinds
	var d: Dictionary = models[id]
	if d.style != t.style or not d.kind in t.get("kinds", LIVING):
		return false
	if id in t.get("not_ids", []):
		return false
	var g: String = d.get("group", "")
	if t.has("groups"):
		return g in t.groups
	if g in t.get("not_groups", []):
		return false
	return d.era in t.eras or d.era == "any" and "present" in t.eras

## A place as a world of its own: the sky and light of its style, the place in the middle.
func theme_of(id: String) -> Dictionary:
	if planets.has(id):
		return planets[id]
	var d: Dictionary = models[id]
	var t: Dictionary = planets[d.get("under", "realistic" if d.style == "realistic" else "cartoon")].duplicate(true)
	t.merge({"id": id, "place": id, "name_ar": d.name_ar, "name_en": d.name_en, "about": "مكان كامل كتقدر تستعملو ماب"}, true)
	for k: String in ["petals", "pillars", "lamps"]:
		t.erase(k)
	return t

func bring_for(id: String) -> String:
	for p in planet_order:
		if lives_on(id, planets[p]):
			return p
	return ""

# ---- your own version of a person: build, hair, height

func look(id: String) -> Dictionary:
	var l: Dictionary = looks.get(id, {}).duplicate()
	if l.has("hair"):
		l.hair = Color(l.hair[0], l.hair[1], l.hair[2])
	return l

func keep_look(id: String, l: Dictionary) -> void:
	var s := l.duplicate()
	if s.has("hair"):
		var c: Color = s.hair
		s.hair = [c.r, c.g, c.b]
	if s.is_empty():
		looks.erase(id)
	else:
		looks[id] = s
	_save(LOOKS, looks)

func set_up(k: String, v: Variant) -> void:
	settings[k] = v
	_save(SETTINGS, settings)

# ---- picks

func toggle_pick(id: String) -> bool:
	if not models.has(id):
		return false
	if picks.has(id):
		picks.erase(id)
	else:
		picks[id] = {"picked": Time.get_datetime_string_from_system(false, true)}
	_save(PICKS, picks)
	picks_changed.emit()
	return picks.has(id)

func is_picked(id: String) -> bool:
	return picks.has(id)

func toggle_piece_pick(spec: String) -> bool:
	if piece_picks.has(spec):
		piece_picks.erase(spec)
	else:
		piece_picks[spec] = true
	_save(PIECE_PICKS, piece_picks)
	picks_changed.emit()
	return piece_picks.has(spec)

func is_piece_picked(spec: String) -> bool:
	return piece_picks.has(spec)

func is_en() -> bool:
	return String(settings.get("lang", "ar")) == "en"

func t(ar: String, en: String) -> String:
	return en if is_en() else ar

func display_name(id: String) -> String:
	var d: Dictionary = models[id]
	return String(d.name_en) if is_en() else String(d.name_ar)

func planet_title(th: Dictionary) -> String:
	return String(th.get("name_en", th.name_ar)) if is_en() else String(th.name_ar)

func kind_map() -> Dictionary:
	return KIND_EN if is_en() else KIND_AR

func style_map() -> Dictionary:
	return STYLE_EN if is_en() else STYLE_AR

func era_map() -> Dictionary:
	return ERA_EN if is_en() else ERA_AR

func has_tag(id: String, tag: String) -> bool:
	return tag in models[id].get("tags", [])

# ---- model lineage & multiverse graph

func lineage_data() -> Dictionary:
	if _lineage.is_empty():
		_lineage = _json(ROOT + "lineage.json", {})
	return _lineage

func timeline_data() -> Dictionary:
	if _timeline.is_empty():
		_timeline = _json(ROOT + "timeline.json", {})
	return _timeline

func latest_activity(id: String) -> Dictionary:
	return timeline_data().get("latest_by_model", {}).get(id, {})

func is_recent_model(id: String) -> bool:
	var latest_dt := String(timeline_data().get("latest_date", ""))
	if latest_dt == "":
		return false
	return String(latest_activity(id).get("date", "")) == latest_dt

# ---- named collections & live VRAM/disk budget meter

func picks_budget() -> Dictionary:
	var tris := 0
	var vram := 0.0
	var disk := 0.0
	for id: String in picks:
		if not models.has(id): continue
		var v: Dictionary = models[id].versions[-1]
		tris += int(v.get("tris", 0))
		vram += float(v.get("vram", {}).get("total", 0))
		disk += float(v.get("bytes", 0))
	return {"count": picks.size(), "tris": tris, "vram": vram, "disk": disk}

func save_collection(col_name: String) -> bool:
	var nm := col_name.strip_edges()
	if nm == "" or picks.is_empty():
		return false
	collections[nm] = {"ids": picks.keys(), "date": Time.get_date_string_from_system()}
	_save(COLLECTIONS, collections)
	return true

func load_collection(col_name: String, replace := true) -> int:
	if not collections.has(col_name):
		return 0
	if replace:
		picks.clear()
	var added := 0
	for id: Variant in collections[col_name].get("ids", []):
		var sid := String(id)
		if models.has(sid) and not picks.has(sid):
			picks[sid] = true
			added += 1
	_save(PICKS, picks)
	picks_changed.emit()
	return added

func delete_collection(col_name: String) -> void:
	collections.erase(col_name)
	_save(COLLECTIONS, collections)

func lineage_of(id: String) -> Dictionary:
	return lineage_data().get("nodes", {}).get(id, {})

func line_info(line_id: String) -> Dictionary:
	return lineage_data().get("lines", {}).get(line_id, {})

func concept_info(cid: String) -> Dictionary:
	return lineage_data().get("concepts", {}).get(cid, {})

func relation_label(rel: String) -> String:
	var r: Dictionary = lineage_data().get("relations", {}).get(rel, {})
	if r.is_empty():
		return rel
	return String(r.en) if is_en() else String(r.ar)

## Returns up to 6 model IDs for 1:1 Lineup comparison:
## mode "family" = parent + self + derived children + cross-style twins
## mode "worlds" = self + cross-style twins (Realistic / Cartoon / Anime)
## mode "eras"   = self + cross-era evolutions (Past / Present / Future)
func family_lineup_ids(id: String, mode_: String = "family") -> Array[String]:
	var out: Array[String] = []
	var push := func(x: String) -> void:
		if x != "" and models.has(x) and not is_set(x) and not x in out and out.size() < 6:
			out.append(x)
	var n := lineage_of(id)
	push.call(id)
	if mode_ == "family":
		if String(n.get("parent", "")) != "":
			push.call(String(n.parent))
		for ch: Dictionary in n.get("children", []):
			push.call(String(ch.id))
		for st: String in n.get("cross_style", {}):
			for x: String in n.cross_style[st]:
				push.call(x)
				break
		for s: String in n.get("same_line", []):
			push.call(s)
	elif mode_ == "worlds":
		for st: String in ["realistic", "cartoon", "anime"]:
			for x: String in n.get("cross_style", {}).get(st, []):
				push.call(x)
				if out.size() >= 6:
					break
	elif mode_ == "eras":
		for er: String in ["past", "present", "future"]:
			for x: String in n.get("cross_era", {}).get(er, []):
				push.call(x)
				if out.size() >= 6:
					break
	return out

func pack_ids(genre: String, style: String = "") -> Array[String]:
	var out: Array[String] = []
	var pick_one := func(kinds: Array, want_tag: String, extra_tag: String, limit: int) -> void:
		var hits: Array[String] = []
		for id in order:
			var d: Dictionary = models[id]
			if not d.kind in kinds:
				continue
			if style != "" and d.style != style:
				continue
			var ts: Array = d.get("tags", [])
			if want_tag != "" and not want_tag in ts:
				continue
			if extra_tag != "" and not extra_tag in ts:
				continue
			hits.append(id)
		hits.sort_custom(func(a: String, b: String) -> bool: return models[a].versions[-1].get("vram", {}).get("total", 0) < models[b].versions[-1].get("vram", {}).get("total", 0))
		for i in mini(limit, hits.size()):
			if not hits[i] in out:
				out.append(hits[i])
	pick_one.call(["places"], genre, "", 1)
	pick_one.call(["people"], genre, "hero", 2)
	pick_one.call(["creatures", "machines"], genre, "enemy", 3)
	if genre in ["racing", "driving", "open_world", "city"]:
		pick_one.call(["vehicles"], "drivable", "", 2)
	pick_one.call(["props"], genre, "weapon", 2)
	pick_one.call(["kits"], genre, "", 2)
	if not "effects" in out and models.has("effects"):
		out.append("effects")
	return out

# ---- what was measured on this machine

func machine() -> String:
	var n := RenderingServer.get_video_adapter_name()
	return n if n != "" else "?"

func is_software() -> bool:
	var n := machine().to_lower()
	return "llvmpipe" in n or "swiftshader" in n or "software" in n or "lavapipe" in n

func store_measure(id: String, v: int, d: Dictionary) -> void:
	var m := machine()
	if not measures.has(m):
		measures[m] = {}
	d["date"] = Time.get_date_string_from_system()
	d["method"] = RenderingServer.get_current_rendering_method()
	measures[m]["%s/v%d" % [id, v]] = d
	_save(MEASURES, measures)

func measured(id: String, v: int) -> Dictionary:
	return measures.get(machine(), {}).get("%s/v%d" % [id, v], {})

# ---- small helpers shared by the scenes

func anim_of(n: Node) -> AnimationPlayer:
	var a := n.find_children("*", "AnimationPlayer", true, false)
	return a[0] if a.size() > 0 else null

static func nice(n: float) -> String:
	if n >= 1.0e6:
		return "%.2f M" % (n / 1.0e6)
	var s := str(int(n))
	var out := ""
	while s.length() > 3:
		out = "," + s.right(3) + out
		s = s.left(s.length() - 3)
	return s + out

static func cost(us: float) -> String:
	return "%.1f ms" % (us / 1000.0) if us >= 1000.0 else "%.1f µs" % us

static func mb(bytes: float) -> String:
	if bytes < 1048576.0 * 0.1:
		return "%d KB" % int(ceil(bytes / 1024.0))
	return "%.1f MB" % (bytes / 1048576.0)
