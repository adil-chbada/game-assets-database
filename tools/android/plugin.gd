@tool
extends EditorPlugin
var _e: Phone

func _enter_tree() -> void:
	_e = Phone.new()
	add_export_plugin(_e)

func _exit_tree() -> void:
	remove_export_plugin(_e)

class Phone extends EditorExportPlugin:
	func _get_name() -> String: return "PhoneContent"
	func _export_begin(_f: PackedStringArray, _d: bool, _p: String, _g: int) -> void:
		var n := _all(OS.get_environment("KW_CONTENT"), "")
		print("PHONE CONTENT %d files" % n)
	func _all(root: String, at: String) -> int:
		var n := 0
		var d := DirAccess.open(root + "/" + at)
		d.include_hidden = true
		for f in d.get_files():
			add_file("res://" + at + f, FileAccess.get_file_as_bytes(root + "/" + at + f), false)
			n += 1
		for s in d.get_directories(): n += _all(root, at + s + "/")
		return n
