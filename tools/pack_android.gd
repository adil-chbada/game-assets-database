extends "res://tools/pack_planets.gd"
## For a phone: every file the planets need goes loose in a folder, with pictures in the form phone graphics chips read (ETC2).
## godot --headless --path . -s tools/pack_android.gd -- <folder> 1
const PHONE := 1024 # things and plants get half of this, relief and shine half again
const PEOPLE := 1024 # faces are looked at from close by

var _jobs: Array = []
var _kinds := {}
var _bytes := 0
var _lock := Mutex.new()

func _write() -> void:
	var all := {}
	for k: String in takers:
		for f: String in takers[k]:
			if FileAccess.file_exists(f) and not f.ends_with("uid_cache.bin"): all[f] = true
	_jobs = all.keys()
	for f: String in _jobs:
		DirAccess.make_dir_recursive_absolute(out + "/" + f.trim_prefix("res://").get_base_dir())
	WorkerThreadPool.wait_for_group_task_completion(WorkerThreadPool.add_group_task(_one, _jobs.size(), 4))
	FileAccess.open(out + "/planets/groups.json", FileAccess.WRITE).store_string(JSON.stringify({"groups": groups}))
	print("%d files, %.0f MB  " % [_jobs.size(), _bytes / 1048576.0], _kinds)

func _one(i: int) -> void:
	var f: String = _jobs[i]
	var b := FileAccess.get_file_as_bytes(f)
	var note := ""
	if f.ends_with(".import"):
		var t := b.get_string_from_utf8()
		t = RegEx.create_from_string("path\\.(s3tc|bptc)=").sub(t, "path=", true)
		b = t.to_utf8_buffer()
	elif f.ends_with(".ctex"):
		var r := _phone(f, b)
		b = r[0]
		note = r[1]
	FileAccess.open(out + "/" + f.trim_prefix("res://"), FileAccess.WRITE).store_buffer(b)
	_lock.lock()
	_bytes += b.size()
	if note != "": _kinds[note] = _kinds.get(note, 0) + 1
	_lock.unlock()

func _phone(f: String, b: PackedByteArray) -> Array:
	if b.size() < 60 or b.decode_u32(36) != 0: return [b, "as it was"]
	var w := b.decode_u16(40)
	var h := b.decode_u16(42)
	var mips := b.decode_u32(44)
	var fmt := b.decode_u32(48) as Image.Format
	if not fmt in [Image.FORMAT_DXT1, Image.FORMAT_DXT3, Image.FORMAT_DXT5, Image.FORMAT_RGTC_R, Image.FORMAT_RGTC_RG, Image.FORMAT_BPTC_RGBA, Image.FORMAT_DXT5_RA_AS_RG]: return [b, "plain %d" % fmt]
	var im := Image.create_from_data(w, h, mips > 1, fmt, b.slice(52))
	if im == null or im.is_empty() or im.decompress() != OK: return [b, "FAILED %d" % fmt]
	var n := f.get_file().get_slice(".", 0).to_lower()
	var top := PEOPLE if "/people/" in _home.get(f, "") else PHONE / 2 if _less.has(f) else PHONE
	if RegEx.create_from_string("(_n|_nor|normal|_orm|_r|_rough|roughness|metal)[a-z0-9_]*$").search(n): top /= 2
	while maxi(im.get_width(), im.get_height()) > top and mini(im.get_width(), im.get_height()) >= 8:
		im.resize(im.get_width() / 2, im.get_height() / 2, Image.INTERPOLATE_BILINEAR)
	if mips > 1 and not im.has_mipmaps(): im.generate_mipmaps()
	var src := Image.COMPRESS_SOURCE_GENERIC
	if fmt in [Image.FORMAT_RGTC_RG, Image.FORMAT_DXT5_RA_AS_RG]: src = Image.COMPRESS_SOURCE_NORMAL
	if im.compress(Image.COMPRESS_ETC2, src) != OK: return [b, "FAILED to ETC2"]
	var o := b.slice(0, 52)
	o.encode_u32(8, im.get_width())
	o.encode_u32(12, im.get_height())
	o.encode_u16(40, im.get_width())
	o.encode_u16(42, im.get_height())
	o.encode_u32(44, im.get_mipmap_count())
	o.encode_u32(48, im.get_format())
	o.append_array(im.get_data())
	return [o, "%d to %d" % [fmt, im.get_format()]]
