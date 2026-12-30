extends SceneTree
## For the browser: one pack per planet, one per place and one for the models without a planet, each cut in parts and
## fetched the first time it is needed. A pack holds the scenes of its models and all that those scenes use.
## godot --headless --path . -s tools/pack_planets.gd -- <folder> <part size in MB>
const ROOT := "res://model_library/"
var _done := {}
var _deps := {}
var models := {}
var out := ""
var part := 0

func _json(p: String) -> Variant:
	return JSON.parse_string(FileAccess.get_file_as_string(p))

## the same rule as Lib.lives_on
func _lives(d: Dictionary, t: Dictionary) -> bool:
	if t.has("only"): return d.id in t.only
	if t.has("only_kinds"): return d.kind in t.only_kinds
	if d.style != t.style or not d.kind in t.get("kinds", ["people", "animals", "creatures", "machines", "nature"]): return false
	if d.id in t.get("not_ids", []): return false
	var g: String = d.get("group", "")
	if t.has("groups"): return g in t.groups
	if g in t.get("not_groups", []): return false
	return d.era in t.eras or d.era == "any" and "present" in t.eras

var takers := {} # who needs what: "realistic", "realistic:3", "place_souk" -> {file: true}
var groups := {} # "realistic" -> [[ids], [ids]]
const GROUP := 9 * 1048576 # a planet's models come in groups about this big, the nearest first

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	out = a[0]
	part = int(a[1]) * 1048576
	for path: String in _json(ROOT + "index.json"):
		var d: Dictionary = _json(ROOT + path + "/model.json")
		d["path"] = path
		models[d.id] = d
	var housed := {}
	var themes := {}
	for name: String in _json("res://planets/index.json"):
		var t: Dictionary = _json("res://planets/%s.json" % name)
		themes[name] = t
		var ids := []
		for id: String in models:
			if _lives(models[id], t):
				ids.append(id)
				housed[id] = true
		_core(name, t)
		_groups(name, ids)
	for id: String in models:
		if models[id].kind == "places":
			_core(id, themes[models[id].get("under", "realistic" if models[id].style == "realistic" else "cartoon")], id)
	_done = {}
	for i: String in models:
		if not housed.has(i) and models[i].versions.size() > 1: _model(i)
	takers["loose"] = _done
	_write()
	quit()

## what a planet or a place cannot start without
func _core(name: String, t: Dictionary, place := "") -> void:
	_done = {}
	_model(t.start_as)
	if place == "":
		for s: Dictionary in t.scatter: _model(s.id)
		if int(t.grass.count) > 0: _model(t.grass.id)
		if t.ground.has("folder"): _folder(t.ground.folder)
	else:
		_whole(ROOT + models[place].path + "/%s.tscn" % place)
	if t.sky.has("file"): _whole(t.sky.file)
	_add("res://.godot/uid_cache.bin")
	takers[name] = _done

func _groups(name: String, ids: Array) -> void:
	var core: Dictionary = takers[name]
	groups[name] = []
	_done = core.duplicate()
	var now := []
	var bytes := 0
	for id: String in ids:
		var before := _done.size()
		_model(id)
		for f: String in _done.keys().slice(before): bytes += _size(f)
		now.append(id)
		if bytes > GROUP or id == ids[-1]:
			var own := {}
			for f: String in _done:
				if not core.has(f): own[f] = true
			takers["%s:%d" % [name, groups[name].size()]] = own
			groups[name].append(now)
			now = []
			bytes = 0
			_done = core.duplicate()

func _size(f: String) -> int:
	return FileAccess.get_file_as_bytes(f).size() if not _sizes.has(f) else _sizes[f]
var _sizes := {}

## A file that several need goes once, in a pack they share; small leftovers are simply repeated.
func _write() -> void:
	var who := {}
	for k: String in takers:
		for f: String in takers[k]:
			if FileAccess.file_exists(f):
				if not who.has(f): who[f] = []
				who[f].append(k)
	var bags := {}
	var bytes := {}
	for f: String in who:
		if not _sizes.has(f): _sizes[f] = _size(f)
		var sig := "|".join(who[f])
		if not bags.has(sig): bags[sig] = []; bytes[sig] = 0
		bags[sig].append(f)
		bytes[sig] += _sizes[f]
	var use := {}
	var packs := {}
	for k: String in takers:
		use[k] = [k]
		packs[k] = []
	var n := 0
	for sig: String in bags:
		var ks := sig.split("|")
		if ks.size() == 1 or bytes[sig] * (ks.size() - 1) < 80000:
			for k in ks: packs[k].append_array(bags[sig])
		else:
			var s := "shared_%d" % n
			n += 1
			packs[s] = bags[sig]
			for k in ks: use[k].append(s)
	var files := {}
	var total := 0
	for k: String in packs:
		if packs[k].is_empty():
			for u: String in use: use[u].erase(k)
			continue
		files[k] = _pack(k.replace(":", "_g"), packs[k])
		for x: Dictionary in files[k]: total += x.bytes
	FileAccess.open(out + "/planets.json", FileAccess.WRITE).store_string(JSON.stringify({"use": use, "packs": files, "groups": groups}))
	var once := 0
	var most := {}
	for f: String in who:
		var z := _size(_light(f))
		once += z
		most[f.get_extension()] = most.get(f.get_extension(), 0) + z
	print("%d packs, %d shared, %.0f MB, unsqueezed and once %.0f MB" % [files.size(), n, total / 1048576.0, once / 1048576.0], most)
	for k: String in use:
		if not ":" in k:
			var b := 0
			for u: String in use[k]:
				for x: Dictionary in files[u]: b += x.bytes
			print("%-16s first %5.1f MB, then %d groups" % [k, b / 1048576.0, groups.get(k, []).size()])

## The browser gets big pictures at half the size: the first and largest of the sizes stored in the file is left out.
const WIDE := 512
var _less := {} # things and plants: smaller still
var _lit := {}
var _home := {} # the picture that an imported file was made from
func _light(f: String) -> String:
	if not f.ends_with(".ctex") or _lit.has(f): return _lit.get(f, f)
	_lit[f] = f
	var b := FileAccess.get_file_as_bytes(f)
	if b.size() < 60 or b.decode_u32(36) != 0: return f # only the kinds the graphics card reads directly
	var w := b.decode_u16(40)
	var h := b.decode_u16(42)
	var mips := b.decode_u32(44)
	var bs := 0
	match b.decode_u32(48):
		Image.FORMAT_DXT1, Image.FORMAT_RGTC_R, Image.FORMAT_ETC, Image.FORMAT_ETC2_R11, Image.FORMAT_ETC2_RGB8: bs = 8
		Image.FORMAT_DXT5, Image.FORMAT_DXT3, Image.FORMAT_RGTC_RG, Image.FORMAT_BPTC_RGBA, Image.FORMAT_ETC2_RG11, Image.FORMAT_ETC2_RGBA8, Image.FORMAT_ETC2_RA_AS_RG, Image.FORMAT_DXT5_RA_AS_RG: bs = 16
	if bs == 0: return f
	var skip := 0
	var top := WIDE / 2 if _less.has(f) else WIDE
	var n := f.get_file().get_slice(".", 0).to_lower()
	var wide := top / 2 if RegEx.create_from_string("(_n|_nor|normal|_orm|_r|_rough|roughness|metal)[a-z0-9_]*$").search(n) else top # the relief and the shine lose more than the colour
	while maxi(w, h) > wide and mips > 2 and mini(w, h) >= 16 and w % 8 == 0 and h % 8 == 0:
		skip += ((w + 3) / 4) * ((h + 3) / 4) * bs
		w /= 2
		h /= 2
		mips -= 1
	if skip == 0: return f
	var o := b.slice(0, 52)
	o.encode_u32(8, w)
	o.encode_u32(12, h)
	o.encode_u16(40, w)
	o.encode_u16(42, h)
	o.encode_u32(44, mips)
	o.append_array(b.slice(52 + skip))
	var t := "/tmp/light/" + f.get_file()
	DirAccess.make_dir_recursive_absolute("/tmp/light")
	FileAccess.open(t, FileAccess.WRITE).store_buffer(o)
	_lit[f] = t
	return t

var _count := 0
func _pack(name: String, l: Array) -> Array:
	var p := PCKPacker.new()
	var tmp := out + "/%s.pck" % name
	p.pck_start(tmp)
	for f: String in l:
		p.add_file(f, _light(f))
	p.flush()
	# squeezed whole, then cut: the page puts it together again
	var raw := FileAccess.get_file_as_bytes(tmp)
	var tight := raw.compress(FileAccess.COMPRESSION_ZSTD)
	var n := 0
	var list := []
	for at in range(0, tight.size(), part):
		var b := tight.slice(at, at + part)
		_count += 1
		var pn := "p%d.bin" % _count
		FileAccess.open(out + "/" + pn, FileAccess.WRITE).store_buffer(b)
		list.append({"file": pn, "bytes": b.size(), "raw": raw.size()})
		n += 1
	DirAccess.remove_absolute(tmp)
	return list

func _model(id: String) -> void:
	if not models.has(id): return
	var d: Dictionary = models[id]
	var dir: String = ROOT + d.path + "/"
	if d.kind in ["kits", "places"]:
		_whole(dir + "card.jpg")
		for s: Dictionary in d.get("show", []): _whole(dir + "pieces/%s.scn" % s.id)
		return
	for f in DirAccess.get_files_at(dir):
		if f.get_extension() == "tscn": _whole(dir + f)

func _folder(dir: String) -> void:
	for f in DirAccess.get_files_at(dir):
		if not f.ends_with(".import"): _whole(dir + f)

## the file and everything it uses
func _whole(f: String) -> void:
	if _done.has(f) or _done.has(f + ".import") or not FileAccess.file_exists(f) and not FileAccess.file_exists(f + ".import"): return
	if f.contains("/original/") or f.ends_with(".gd") or f.ends_with(".gdshader"): return
	if FileAccess.file_exists(f + ".import"):
		_add(f + ".import")
		var c := ConfigFile.new()
		c.load(f + ".import")
		for q: String in c.get_value("deps", "dest_files", []):
			_add(q)
			_home[q] = f
			for k: String in ["/props/", "/nature/", "/kits/", "/vehicles/", "/buildings/", "/machines/"]:
				if k in f and not f.ends_with("card.jpg"): _less[q] = true
	else:
		_add(f)
	if not _deps.has(f):
		var l := []
		for d in ResourceLoader.get_dependencies(f):
			var r := d.get_slice("::", 2) if d.contains("::") else d
			if r == "" and d.contains("::"): r = d.get_slice("::", 0)
			if r.begins_with("uid://"): r = ResourceUID.get_id_path(ResourceUID.text_to_id(r))
			if r.begins_with("res://"): l.append(r)
		_deps[f] = l
	for r: String in _deps[f]: _whole(r)

func _add(f: String) -> void:
	_done[f] = true
