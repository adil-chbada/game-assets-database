class_name LibraryInteractive
extends Node3D
## Reusable controller for Kawakib's animated interactive props (chests, levers, buttons, traps, cameras, platforms, destructibles).
## Call activate(), toggle(), or damage(amount), or walk into the Trigger Area3D.

signal triggered(state: bool)
signal destroyed

@export var auto_trigger := false
@export var one_shot := false
@export var max_hp := 50.0
@export var loop_clip := ""

var is_open := false
var hp := 50.0
var _ap: AnimationPlayer

func _ready() -> void:
	hp = max_hp
	var aps := find_children("*", "AnimationPlayer", true, false)
	if not aps.is_empty():
		_ap = aps[0] as AnimationPlayer
	if loop_clip != "" and _ap and _ap.has_animation(loop_clip):
		_ap.play(loop_clip)
	var area := get_node_or_null("Trigger") as Area3D
	if area:
		area.body_entered.connect(func(b: Node) -> void:
			if auto_trigger and b is CharacterBody3D:
				activate())

func activate() -> void:
	if one_shot and is_open:
		return
	toggle()

func toggle() -> void:
	is_open = not is_open
	if _ap:
		if is_open and _ap.has_animation("open"):
			_ap.play("open")
		elif not is_open and _ap.has_animation("close"):
			_ap.play("close")
		elif _ap.has_animation("active"):
			_ap.play("active")
	triggered.emit(is_open)

func damage(amount: float) -> void:
	if hp <= 0.0:
		return
	hp -= amount
	if hp <= 0.0:
		if _ap and _ap.has_animation("break"):
			_ap.play("break")
		for col: CollisionObject3D in find_children("*", "CollisionObject3D", true, false):
			col.collision_layer = 0
			col.collision_mask = 0
		destroyed.emit()
