extends Node3D
## Gives a person of this library another body and hair, without another file:
## the skin is told how thick each bone's part is, so it costs nothing per frame.
## Put this script on the root of a model's scene and set the values, or call apply() yourself.

@export_range(-2.0, 2.0) var build := 0.0
@export_range(-2.0, 2.0) var belly := 0.0
@export_range(-2.0, 2.0) var shoulders := 0.0
@export_range(-2.0, 2.0) var head := 0.0
@export_range(0.85, 1.15) var height := 1.0
## white keeps the hair as it is
@export var hair := Color(1, 1, 1)
## names of the pieces to hide (a hat, a cape, a shield)
@export var without: PackedStringArray
## piece id from kits/wear (e.g. head_turban, back_cape)
@export var wear := ""
## prop id held in the right hand (e.g. pistol, sword, axe)
@export var hold := ""

const LIMBS := ["UpperArm", "LowerArm", "UpperLeg", "LowerLeg"]
const GUN_WORDS := ["pistol", "gun", "rifle", "blaster", "revolver", "uzi", "sniper", "cannon"]

func _ready() -> void:
	apply(self, {"build": build, "belly": belly, "shoulders": shoulders, "head": head, "height": height, "hair": hair, "without": without, "wear": wear, "hold": hold})

## How much thicker the part of one bone gets: for the body x is sideways, y is up and z is front to back; an arm or a leg keeps its length (y).
static func size_of(bone: String, l: Dictionary) -> Vector3:
	var b: float = l.get("build", 0.0) * 1.25
	var w: float = l.get("belly", 0.0) * (1.3 if l.get("belly", 0.0) > 0.0 else 0.6)
	var s: float = l.get("shoulders", 0.0) * 1.25
	for part: String in LIMBS:
		if part in bone:
			var k := 1.0 + b * (0.17 if part.begins_with("Upper") else 0.12)
			return Vector3(k, 1, k)
	match bone:
		"Hips": return Vector3(1.0 + b * 0.12 + w * 0.10, 1, 1.0 + b * 0.12 + w * 0.24)
		"Spine": return Vector3(1.0 + b * 0.12 + w * 0.20, 1, 1.0 + b * 0.12 + w * 0.46)
		"Chest": return Vector3(1.0 + b * 0.12 + w * 0.12 + s * 0.12, 1, 1.0 + b * 0.12 + w * 0.26 + s * 0.09)
		"UpperChest": return Vector3(1.0 + b * 0.10 + s * 0.22, 1, 1.0 + b * 0.10 + s * 0.14)
		"LeftShoulder", "RightShoulder": return Vector3(1.0 + b * 0.10 + s * 0.22, 1.0, 1.0 + b * 0.10 + s * 0.22)
		"Neck": return Vector3(1.0 + b * 0.09, 1, 1.0 + b * 0.09)
	return Vector3.ONE

static func fits(body: Node) -> bool:
	for sk: Skeleton3D in body.find_children("*", "Skeleton3D", true, false):
		if sk.find_bone("Spine") >= 0 and sk.find_bone("LeftUpperLeg") >= 0:
			return true
	return false

static func hair_of(body: Node) -> Array:
	var out := []
	for mi: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		for s in mi.mesh.get_surface_count():
			var m := mi.get_surface_override_material(s) as ShaderMaterial
			if m and m.shader.resource_path.ends_with("hair.gdshader"):
				out.append([mi, s, m])
	return out

static func has_hair(body: Node) -> bool:
	return body.has_meta("hair_mask") or not hair_of(body).is_empty()

## White gives the hair its own colour back.
static func paint_hair(body: Node3D, c: Color) -> void:
	if body.has_meta("_last_hair") and (body.get_meta("_last_hair") as Color).is_equal_approx(c):
		return
	body.set_meta("_last_hair", c)
	var own := c.is_equal_approx(Color.WHITE)
	var dye := Color(c, 0.0 if own else 1.0)
	for h: Array in hair_of(body):
		var mi: MeshInstance3D = h[0]
		var s: int = h[1]
		var key := "hair_mat_%d" % s
		var m: ShaderMaterial
		if mi.has_meta(key):
			m = mi.get_meta(key)
		else:
			m = (h[2] as ShaderMaterial).duplicate()
			mi.set_meta(key, m)
			mi.set_surface_override_material(s, m)
		m.set_shader_parameter("dye", dye)
	if not body.has_meta("hair_mask"):
		return
	# the hair painted on the head's picture, under and between the strips
	for mi: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		if mi.skin == null:
			continue
		for s in mi.mesh.get_surface_count():
			var now := mi.get_active_material(s)
			var key := "own_%d" % s
			if not mi.has_meta(key):
				if now is ShaderMaterial and not now.shader.resource_path.ends_with("anime.gdshader"):
					continue
				mi.set_meta(key, now)
			var was: Material = mi.get_meta(key)
			if own:
				mi.set_surface_override_material(s, was)
				continue
			var dkey := "dyed_%d" % s
			var m: ShaderMaterial
			if mi.has_meta(dkey):
				m = mi.get_meta(dkey)
			elif was is ShaderMaterial:
				m = was.duplicate()
				mi.set_meta(dkey, m)
			else:
				var b := was as BaseMaterial3D
				m = ShaderMaterial.new()
				m.shader = preload("dyed.gdshader")
				m.set_shader_parameter("albedo_tex", b.albedo_texture)
				m.set_shader_parameter("albedo", b.albedo_color)
				m.set_shader_parameter("roughness", b.roughness)
				m.set_shader_parameter("metallic", b.metallic)
				if b.normal_enabled and b.normal_texture:
					m.set_shader_parameter("normal_tex", b.normal_texture)
				if b.roughness_texture:
					m.set_shader_parameter("orm_tex", b.roughness_texture)
				mi.set_meta(dkey, m)
			m.set_shader_parameter("hair_mask", body.get_meta("hair_mask"))
			m.set_shader_parameter("hair_level", body.get_meta("hair_level"))
			m.set_shader_parameter("dye", dye)
			mi.set_surface_override_material(s, m)

static func pieces_of(body: Node) -> Array:
	var out := []
	for mi: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		if mi.get_parent() is BoneAttachment3D or (mi.skin != null and not mi.name.to_lower().begins_with("body")):
			out.append(mi)
	return out

static func can_wear(body: Node) -> bool:
	for sk: Skeleton3D in body.find_children("*", "Skeleton3D", true, false):
		for b: String in ["Head", "head", "UpperChest", "Chest", "Spine"]:
			if sk.find_bone(b) >= 0:
				return true
	return false

static func can_hold(body: Node) -> bool:
	for sk: Skeleton3D in body.find_children("*", "Skeleton3D", true, false):
		if sk.find_bone("RightHand") >= 0 or sk.find_bone("Fist.R") >= 0:
			return true
	return false

static func _is_gun(id: String) -> bool:
	for w: String in GUN_WORDS:
		if w in id:
			return true
	return false

static func apply_gear(body: Node3D, wear_id: String, hold_id: String) -> void:
	if body.get_meta("_last_wear", "") != wear_id:
		body.set_meta("_last_wear", wear_id)
		for old: Node in body.find_children("Worn*", "BoneAttachment3D", true, false):
			old.get_parent().remove_child(old)
			old.free()
		if wear_id != "":
			var wp := "res://model_library/kits/wear/pieces/%s.scn" % wear_id
			if ResourceLoader.exists(wp):
				LibraryHold.wear(body, load(wp) as PackedScene)
	if body.get_meta("_last_hold", "") != hold_id:
		body.set_meta("_last_hold", hold_id)
		for old: Node in body.find_children("Held*", "BoneAttachment3D", true, false):
			old.get_parent().remove_child(old)
			old.free()
		if hold_id != "":
			var hp := "res://model_library/props/%s/%s.tscn" % [hold_id, hold_id]
			if ResourceLoader.exists(hp):
				var ps := load(hp) as PackedScene
				if _is_gun(hold_id):
					var aps := body.find_children("*", "AnimationPlayer", true, false)
					if not aps.is_empty() and (aps[0] as AnimationPlayer).has_animation("pistol_aim"):
						LibraryHold.gun(body, ps)
					else:
						LibraryHold.tool(body, ps)
				else:
					LibraryHold.tool(body, ps)

static func apply(body: Node3D, l: Dictionary) -> void:
	for sk: Skeleton3D in body.find_children("*", "Skeleton3D", true, false):
		if sk.find_bone("Spine") < 0:
			continue
		var top := sk.find_bone("Head")
		var under := {}
		for i in sk.get_bone_count():
			var p := i
			while p >= 0 and p != top:
				p = sk.get_bone_parent(p)
			if p == top and top >= 0:
				under[i] = true
		for mi: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
			if mi.skin == null:
				continue
			# one skin of its own per mesh, changed in place: a new one at every step would lose the pose for a moment
			if not mi.has_meta("own_skin"):
				mi.set_meta("own_skin", mi.skin)
				mi.skin = mi.skin.duplicate()
			var from: Skin = mi.get_meta("own_skin")
			var to: Skin = mi.skin
			var where := Transform3D()
			for j in from.get_bind_count():
				var n := from.get_bind_name(j)
				if (n if n != &"" else StringName(sk.get_bone_name(from.get_bind_bone(j)))) == &"Head":
					where = from.get_bind_pose(j).affine_inverse()
			for j in from.get_bind_count():
				var n := String(from.get_bind_name(j))
				var i := sk.find_bone(n) if n != "" else from.get_bind_bone(j)
				var pose := from.get_bind_pose(j)
				if under.has(i):
					var k := 1.0 + float(l.get("head", 0.0)) * 0.12
					to.set_bind_pose(j, pose * where * Transform3D(Basis.from_scale(Vector3.ONE * k), Vector3.ZERO) * where.affine_inverse())
				else:
					var name_ := sk.get_bone_name(i)
					var k := size_of(name_, l)
					# seen from the person, not from the bone: every library turns its bones another way
					var at := pose.affine_inverse().origin
					var b := Basis.from_scale(k)
					for part: String in LIMBS:
						if part in name_:
							var next := sk.find_bone(name_.replace("Upper", "Lower") if part.begins_with("Upper") else name_.replace("LowerArm", "Hand").replace("LowerLeg", "Foot"))
							if next >= 0:
								var d := (sk.get_bone_global_rest(next).origin - sk.get_bone_global_rest(i).origin).normalized()
								var m := 1.0 - k.x
								b = Basis(Vector3(k.x + m * d.x * d.x, m * d.x * d.y, m * d.x * d.z), Vector3(m * d.y * d.x, k.x + m * d.y * d.y, m * d.y * d.z), Vector3(m * d.z * d.x, m * d.z * d.y, k.x + m * d.z * d.z))
					to.set_bind_pose(j, pose * Transform3D(b, at - b * at))
	var root := body.get_node_or_null("Model") as Node3D
	if root:
		if not root.has_meta("own_scale"):
			root.set_meta("own_scale", root.scale)
		root.scale = (root.get_meta("own_scale") as Vector3) * float(l.get("height", 1.0))
	paint_hair(body, l.get("hair", Color.WHITE))
	var off: Array = Array(l.get("without", []))
	for p: MeshInstance3D in pieces_of(body):
		p.visible = not String(p.name) in off
	apply_gear(body, String(l.get("wear", "")), String(l.get("hold", "")))
