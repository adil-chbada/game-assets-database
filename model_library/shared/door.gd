extends Node3D
class_name LibraryDoor
## A door that opens when someone comes near and closes behind them. Put any door, gate or grid under it.
## Enemies walk through too: the way they walk (Walk) does not stop at these doors.
## `locked` keeps it shut until your game says open(true), for instance when the player has the key.

@export_enum("swing", "sink", "rise", "slide") var how := "swing"
## how near someone must come, in metres
@export var reach := 2.4
@export var seconds := 0.45
@export var locked := false
## swing: where the hinge is, seen from the door's own middle
@export var hinge := Vector3.ZERO
var is_open := false
var _shut: Array[Transform3D] = []
var _size := Vector3.ONE
var _near := 0

func _ready() -> void:
	var box := AABB()
	var first := true
	for m: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		var b := global_transform.affine_inverse() * m.global_transform * m.get_aabb()
		box = b if first else box.merge(b)
		first = false
	_size = box.size
	for c: Node3D in get_children(): _shut.append(c.transform)
	var a := Area3D.new()
	var s := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(maxf(_size.x, reach * 2.0), 3.0, maxf(_size.z, reach * 2.0))
	s.shape = shape
	a.add_child(s)
	a.position = Vector3(box.get_center().x, box.position.y + 1.5, box.get_center().z)
	a.collision_mask = 3
	a.monitorable = false
	add_child(a)
	a.body_entered.connect(func(b: Node3D) -> void:
		if b is CharacterBody3D or b is RigidBody3D:
			_near += 1
			if not locked: open(true))
	a.body_exited.connect(func(b: Node3D) -> void:
		if b is CharacterBody3D or b is RigidBody3D:
			_near -= 1
			if _near <= 0 and is_open: open(false))

func open(yes: bool) -> void:
	if yes == is_open: return
	is_open = yes
	if yes: locked = false
	var t := create_tween().set_parallel().set_trans(Tween.TRANS_SINE)
	for i in _shut.size():
		var c: Node3D = get_child(i)
		var to := _shut[i]
		if yes:
			match how:
				"sink": to.origin.y -= _size.y * 1.01
				"rise": to.origin.y += _size.y * 0.94
				"slide": to.origin.x += _size.x * 0.94
				"swing": to = Transform3D(Basis(), hinge) * Transform3D(Basis(Vector3.UP, 1.5), Vector3.ZERO) * Transform3D(Basis(), -hinge) * to
		t.tween_property(c, "transform", to, seconds)
