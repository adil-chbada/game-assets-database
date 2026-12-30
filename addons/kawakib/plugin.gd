@tool
extends EditorPlugin

const DockScript := preload("res://addons/kawakib/dock.gd")
var _dock: Control

func _enter_tree() -> void:
	_dock = DockScript.new()
	_dock.name = "Kawakib"
	add_control_to_dock(DOCK_SLOT_LEFT_BR, _dock)

func _exit_tree() -> void:
	if _dock:
		remove_control_from_docks(_dock)
		_dock.queue_free()
		_dock = null
