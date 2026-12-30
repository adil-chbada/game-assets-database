extends SceneTree
## The kit of effects, made here from nothing: godot --headless --path . -s tools/make_effects.gd
const OUT := "res://model_library/kits/effects/"
const FX := "res://model_library/shared/fx/"
var mats := {}

func mat(pic: String, add: bool, stretch := false) -> StandardMaterial3D:
	var k := pic + ("_add" if add else "") + ("_long" if stretch else "")
	if not mats.has(k):
		var m := StandardMaterial3D.new()
		m.resource_name = "fx_" + k
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if add else BaseMaterial3D.BLEND_MODE_MIX
		m.billboard_mode = BaseMaterial3D.BILLBOARD_DISABLED if stretch else BaseMaterial3D.BILLBOARD_PARTICLES
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		m.vertex_color_use_as_albedo = true
		m.albedo_texture = load(FX + pic + ".png")
		m.disable_receive_shadows = true
		DirAccess.make_dir_recursive_absolute(OUT + "materials")
		ResourceSaver.save(m, OUT + "materials/%s.tres" % k)
		mats[k] = load(OUT + "materials/%s.tres" % k)
	return mats[k]

func ramp(c: Array) -> Gradient:
	var g := Gradient.new()
	var o := PackedFloat32Array()
	var q := PackedColorArray()
	for i in c.size():
		o.append(float(i) / maxf(1.0, c.size() - 1))
		q.append(Color(String(c[i])))
	g.offsets = o
	g.colors = q
	return g

func curve(v: Array) -> Curve:
	var c := Curve.new()
	c.max_value = 4.0
	for i in v.size(): c.add_point(Vector2(float(i) / (v.size() - 1), v[i]))
	return c

## n: how many; t: seconds each lives; size, v (speed low, high), dir, spread, g (gravity), from (radius or box), c (colours over life), grow (size over life)
func puff(root: Node3D, name_: String, pic: String, add: bool, o: Dictionary) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.name = name_
	p.amount = o.n
	p.lifetime = o.t
	p.one_shot = o.get("once", false)
	p.explosiveness = o.get("burst", 1.0 if p.one_shot else 0.0)
	p.preprocess = 0.0 if p.one_shot else o.t
	var q := QuadMesh.new()
	var s: Variant = o.get("size", 0.3)
	q.size = s if s is Vector2 else Vector2(s, s)
	var long: bool = o.get("long", false)
	q.material = mat(pic, add, long)
	p.mesh = q
	p.particle_flag_align_y = long
	p.direction = o.get("dir", Vector3.UP)
	p.spread = o.get("spread", 20.0)
	p.gravity = o.get("g", Vector3.ZERO)
	var v: Array = o.get("v", [0.5, 1.0])
	p.initial_velocity_min = v[0]
	p.initial_velocity_max = v[1]
	p.damping_min = o.get("damp", 0.0)
	p.damping_max = o.get("damp", 0.0)
	var f: Variant = o.get("from", 0.0)
	if f is Vector3:
		p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		p.emission_box_extents = f
	elif f > 0.0:
		p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		p.emission_sphere_radius = f
	if o.has("ring"):
		p.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING
		p.emission_ring_axis = Vector3.UP
		p.emission_ring_radius = o.ring
		p.emission_ring_inner_radius = o.ring * 0.92
		p.emission_ring_height = 0.05
	p.color_ramp = ramp(o.c)
	p.scale_amount_curve = curve(o.get("grow", [1.0, 1.0]))
	p.scale_amount_min = o.get("least", 0.7)
	p.scale_amount_max = 1.2
	if not long:
		p.angle_min = -180.0 if not o.has("still") else 0.0
		p.angle_max = 180.0 if not o.has("still") else 0.0
		p.angular_velocity_min = -float(o.get("spin", 20.0))
		p.angular_velocity_max = float(o.get("spin", 20.0))
	if o.has("hue"):
		p.color_initial_ramp = ramp(o.hue)
	p.tangential_accel_min = o.get("swirl", 0.0)
	p.tangential_accel_max = o.get("swirl", 0.0)
	p.position = o.get("at", Vector3.ZERO)
	p.local_coords = o.get("local", false)
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_aabb = AABB(Vector3(-1, -1, -1) * o.get("reach", 3.0), Vector3(2, 2, 2) * o.get("reach", 3.0))
	root.add_child(p)
	p.owner = root
	return p

func light(root: Node3D, c: String, e: float, r: float, y: float) -> void:
	var l := OmniLight3D.new()
	l.name = "Light"
	l.light_color = Color(c)
	l.light_energy = e
	l.set_meta("top", e)
	l.omni_range = r
	l.position.y = y
	root.add_child(l)
	l.owner = root

var list := []
func fx(id: String, ar: String, lasts: bool, seconds: float, size: Vector3, make: Callable) -> void:
	var root := Node3D.new()
	root.name = id.to_pascal_case()
	root.set_script(load("res://model_library/shared/effect.gd"))
	root.set("lasts", lasts)
	root.set("seconds", seconds)
	make.call(root)
	var ps := PackedScene.new()
	ps.pack(root)
	DirAccess.make_dir_recursive_absolute(OUT + "pieces")
	ResourceSaver.save(ps, OUT + "pieces/%s.scn" % id, ResourceSaver.FLAG_COMPRESS)
	var n := 0
	for p in root.find_children("*", "CPUParticles3D", true, false): n += p.amount
	list.append({"id": id, "ar": ar, "lasts": lasts, "seconds": seconds, "size": [size.x, size.y, size.z], "low": 0.0, "at": [0.0, 0.0], "parts": n * 2})
	root.free()

func _init() -> void:
	var fire := ["#ffe0a000", "#ffc65a88", "#ff8a2499", "#e8401866", "#5a1a1000"]
	var smoke := ["#9a958f00", "#8f8a8488", "#8a868266", "#80808000"]
	var black := ["#2a262400", "#2a2624bb", "#3a363488", "#4a464400"]
	fx("fire", "نار", true, 0, Vector3(1.0, 1.8, 1.0), func(r: Node3D) -> void:
		puff(r, "Smoke", "puff", false, {"n": 12, "t": 2.4, "size": 0.7, "v": [0.7, 1.1], "spread": 14, "c": black, "grow": [0.5, 1.0, 1.9], "at": Vector3(0, 0.7, 0), "from": 0.12})
		puff(r, "Flames", "flame", true, {"n": 26, "t": 0.8, "size": 0.62, "v": [0.9, 1.5], "spread": 9, "c": fire, "grow": [0.7, 1.1, 0.35], "from": 0.17, "at": Vector3(0, 0.2, 0), "still": 1, "spin": 0})
		puff(r, "Sparks", "dot", true, {"n": 10, "t": 1.3, "size": 0.035, "v": [1.2, 2.2], "spread": 25, "g": Vector3(0, 0.4, 0), "c": ["#ffd070ff", "#ff7a20ff", "#ff400000"], "from": 0.15, "at": Vector3(0, 0.3, 0)})
		light(r, "#ff9a45", 2.2, 8.0, 0.8))
	fx("fire_big", "نار كبيرة", true, 0, Vector3(3.0, 5.0, 3.0), func(r: Node3D) -> void:
		puff(r, "Smoke", "puff", false, {"n": 20, "t": 3.6, "size": 2.0, "v": [1.6, 2.4], "spread": 12, "c": black, "grow": [0.5, 1.1, 2.0], "at": Vector3(0, 2.0, 0), "from": 0.5, "reach": 9.0})
		puff(r, "Flames", "flame", true, {"n": 44, "t": 1.1, "size": 1.7, "v": [2.0, 3.2], "spread": 8, "c": fire, "grow": [0.7, 1.1, 0.35], "from": Vector3(0.85, 0.05, 0.85), "at": Vector3(0, 0.6, 0), "still": 1, "spin": 0, "reach": 6.0})
		puff(r, "Sparks", "dot", true, {"n": 26, "t": 2.0, "size": 0.06, "v": [2.2, 4.2], "spread": 22, "g": Vector3(0, 0.5, 0), "c": ["#ffd070ff", "#ff7a20ff", "#ff400000"], "from": 0.7, "at": Vector3(0, 0.6, 0), "reach": 9.0})
		light(r, "#ff9040", 4.5, 18.0, 2.0))
	fx("torch_flame", "شعلة", true, 0, Vector3(0.25, 0.5, 0.25), func(r: Node3D) -> void:
		puff(r, "Flames", "flame", true, {"n": 14, "t": 0.5, "size": 0.24, "v": [0.5, 0.9], "spread": 7, "c": fire, "grow": [0.7, 1.0, 0.3], "from": 0.04, "at": Vector3(0, 0.08, 0), "still": 1, "spin": 0, "reach": 1.0})
		light(r, "#ffa050", 1.4, 6.0, 0.25))
	fx("smoke", "دخان", true, 0, Vector3(1.4, 3.0, 1.4), func(r: Node3D) -> void:
		puff(r, "Smoke", "puff", false, {"n": 22, "t": 3.2, "size": 0.8, "v": [0.7, 1.1], "spread": 12, "c": smoke, "grow": [0.4, 1.0, 2.0], "from": 0.12, "reach": 5.0}))
	fx("smoke_black", "دخان كحل", true, 0, Vector3(2.6, 6.0, 2.6), func(r: Node3D) -> void:
		puff(r, "Smoke", "puff", false, {"n": 30, "t": 4.2, "size": 1.5, "v": [1.3, 1.9], "spread": 10, "c": black, "grow": [0.4, 1.1, 2.3], "from": 0.3, "g": Vector3(0.12, 0, 0), "reach": 10.0}))
	fx("steam", "بخار", true, 0, Vector3(0.6, 1.2, 0.6), func(r: Node3D) -> void:
		puff(r, "Steam", "puff", false, {"n": 16, "t": 1.2, "size": 0.35, "v": [0.9, 1.5], "spread": 8, "c": ["#ffffff00", "#ffffff70", "#ffffff00"], "grow": [0.4, 1.0, 1.8], "from": 0.03}))
	var boom := func(r: Node3D, k: float) -> void:
		puff(r, "Smoke", "puff", false, {"n": 22, "t": 1.7, "size": 1.5 * k, "v": [1.5 * k, 3.6 * k], "spread": 180, "c": ["#6a5a4a00", "#4a4038dd", "#5a545088", "#6a666400"], "grow": [0.5, 1.1, 1.8], "damp": 3.0 * k, "g": Vector3(0, 0.8 * k, 0), "once": true, "from": 0.2 * k, "at": Vector3(0, 0.6 * k, 0), "reach": 7.0 * k})
		puff(r, "Fire", "puff", true, {"n": 22, "t": 0.55, "size": 1.35 * k, "v": [2.0 * k, 5.0 * k], "spread": 180, "c": ["#fffbe0ff", "#ffc24aff", "#ff6a1aaa", "#a0200000"], "grow": [0.4, 1.2, 1.4], "damp": 9.0 * k, "once": true, "from": 0.1 * k, "at": Vector3(0, 0.6 * k, 0), "reach": 5.0 * k})
		puff(r, "Flash", "dot", true, {"n": 1, "t": 0.16, "size": 5.0 * k, "v": [0, 0], "c": ["#fff4d0ff", "#ffb04000"], "once": true, "at": Vector3(0, 0.6 * k, 0), "still": 1, "least": 1.0})
		puff(r, "Sparks", "spark", true, {"n": 34, "t": 0.9, "size": Vector2(0.07, 0.55) * k, "v": [5.0 * k, 11.0 * k], "spread": 80, "g": Vector3(0, -9.8, 0), "c": ["#fff0b0ff", "#ffa030ff", "#ff400000"], "once": true, "long": true, "at": Vector3(0, 0.5 * k, 0), "reach": 12.0 * k})
		light(r, "#ffb060", 7.0 * k, 11.0 * k, 1.0 * k)
	fx("explosion", "انفجار", false, 1.8, Vector3(3.0, 3.0, 3.0), func(r: Node3D) -> void: boom.call(r, 1.0))
	fx("explosion_big", "انفجار كبير", false, 2.2, Vector3(6.5, 6.5, 6.5), func(r: Node3D) -> void: boom.call(r, 2.2))
	fx("sparks", "شرار", false, 0.7, Vector3(1.0, 1.0, 1.0), func(r: Node3D) -> void:
		puff(r, "Sparks", "spark", true, {"n": 24, "t": 0.5, "size": Vector2(0.06, 0.30), "v": [2.5, 5.5], "spread": 60, "g": Vector3(0, -9.8, 0), "c": ["#fffbe0ff", "#ffc24aff", "#ff5a1000"], "once": true, "long": true})
		puff(r, "Flash", "star", true, {"n": 1, "t": 0.1, "size": 0.6, "v": [0, 0], "c": ["#fff4d0ff", "#ffb04000"], "once": true, "least": 1.0}))
	fx("muzzle_flash", "نار السلاح", false, 0.15, Vector3(0.4, 0.4, 0.8), func(r: Node3D) -> void:
		puff(r, "Flash", "star", true, {"n": 2, "t": 0.07, "size": 0.5, "v": [0, 0], "c": ["#fff6d0ff", "#ffb040ff"], "once": true, "least": 0.7, "at": Vector3(0, 0, 0.12)})
		puff(r, "Jet", "spark", true, {"n": 5, "t": 0.07, "size": Vector2(0.12, 0.5), "v": [3.0, 5.0], "spread": 9, "dir": Vector3(0, 0, 1), "c": ["#fff2c0ff", "#ff9a30aa"], "once": true, "long": true, "at": Vector3(0, 0, 0.18)})
		puff(r, "Smoke", "puff", false, {"n": 4, "t": 0.5, "size": 0.2, "v": [0.4, 1.0], "spread": 12, "dir": Vector3(0, 0.2, 1), "c": ["#c0bcb800", "#c0bcb855", "#c0bcb800"], "grow": [0.5, 1.8], "once": true, "at": Vector3(0, 0, 0.2)})
		light(r, "#ffc070", 3.0, 5.0, 0.0))
	fx("blood_hit", "دم ديال الضربة", false, 0.8, Vector3(0.8, 0.8, 0.8), func(r: Node3D) -> void:
		puff(r, "Drops", "drop", false, {"n": 22, "t": 0.6, "size": 0.05, "v": [1.2, 3.4], "spread": 50, "g": Vector3(0, -9.8, 0), "c": ["#7a0a08ff", "#5a0604ff", "#4a040400"], "once": true})
		puff(r, "Mist", "splat", false, {"n": 4, "t": 0.28, "size": 0.32, "v": [0.3, 0.9], "spread": 60, "c": ["#8a0c0acc", "#6a080600"], "grow": [0.5, 1.4], "once": true}))
	fx("slime_hit", "ضربة خضرا", false, 0.8, Vector3(0.8, 0.8, 0.8), func(r: Node3D) -> void:
		puff(r, "Drops", "drop", false, {"n": 22, "t": 0.6, "size": 0.07, "v": [1.2, 3.4], "spread": 50, "g": Vector3(0, -9.8, 0), "c": ["#8ee04aff", "#5ab020ff", "#4a902000"], "once": true})
		puff(r, "Mist", "splat", false, {"n": 4, "t": 0.28, "size": 0.32, "v": [0.3, 0.9], "spread": 60, "c": ["#9af050cc", "#6ac03000"], "grow": [0.5, 1.4], "once": true}))
	fx("dust_step", "غبار ديال الخطوة", false, 0.6, Vector3(0.5, 0.3, 0.5), func(r: Node3D) -> void:
		puff(r, "Dust", "puff", false, {"n": 5, "t": 0.5, "size": 0.2, "v": [0.3, 0.7], "spread": 70, "c": ["#cbb99a00", "#cbb99a77", "#cbb99a00"], "grow": [0.5, 1.7], "once": true}))
	fx("dust_landing", "غبار ديال النزلة", false, 0.9, Vector3(2.0, 0.5, 2.0), func(r: Node3D) -> void:
		puff(r, "Dust", "puff", false, {"n": 20, "t": 0.7, "size": 0.45, "v": [0.2, 0.5], "spread": 40, "ring": 0.55, "c": ["#cbb99a00", "#cbb99a99", "#cbb99a00"], "grow": [0.5, 1.8], "once": true, "at": Vector3(0, 0.1, 0)}).radial_accel_min = 2.5)
	fx("tyre_smoke", "دخان الروايد", true, 0, Vector3(1.0, 0.8, 1.4), func(r: Node3D) -> void:
		puff(r, "Dust", "puff", false, {"n": 24, "t": 1.0, "size": 0.55, "v": [0.6, 1.4], "spread": 28, "dir": Vector3(0, 0.5, 1), "c": ["#dedad400", "#dedad488", "#dedad400"], "grow": [0.4, 1.0, 2.0], "from": 0.1}))
	fx("water_splash", "طشة ديال الما", false, 1.0, Vector3(1.4, 1.4, 1.4), func(r: Node3D) -> void:
		puff(r, "Drops", "drop", false, {"n": 36, "t": 0.8, "size": 0.07, "v": [2.2, 4.4], "spread": 26, "g": Vector3(0, -9.8, 0), "c": ["#e8f8ffff", "#b8e0f4dd", "#b8e0f400"], "once": true, "from": 0.15})
		puff(r, "Foam", "puff", false, {"n": 12, "t": 0.7, "size": 0.45, "v": [0.2, 0.4], "spread": 60, "ring": 0.3, "c": ["#ffffffaa", "#ffffff00"], "grow": [0.4, 1.8], "once": true}))
	fx("rain", "شتا", true, 0, Vector3(16, 9, 16), func(r: Node3D) -> void:
		puff(r, "Drops", "spark", false, {"n": 420, "t": 0.7, "size": Vector2(0.014, 0.55), "v": [13.0, 15.0], "spread": 2, "dir": Vector3(0.06, -1, 0), "c": ["#cfe0ee66", "#cfe0ee66"], "from": Vector3(8, 0.5, 8), "at": Vector3(0, 9, 0), "long": true, "reach": 14.0})
		puff(r, "Splashes", "ring", false, {"n": 90, "t": 0.25, "size": Vector2(0.09, 0.05), "v": [0, 0], "c": ["#dfeefa88", "#dfeefa00"], "grow": [0.3, 1.6], "from": Vector3(8, 0.01, 8), "at": Vector3(0, 0.03, 0), "still": 1, "spin": 0, "reach": 14.0}))
	fx("snowfall", "ثلج كيطيح", true, 0, Vector3(16, 8, 16), func(r: Node3D) -> void:
		puff(r, "Flakes", "dot", false, {"n": 380, "t": 7.0, "size": 0.07, "v": [0.9, 1.4], "spread": 14, "dir": Vector3(0.15, -1, 0), "c": ["#ffffff00", "#ffffffee", "#ffffffee", "#ffffff00"], "from": Vector3(8, 0.5, 8), "at": Vector3(0, 8, 0), "reach": 14.0, "swirl": 0.12}))
	fx("leaves_falling", "وراق كيطيحو", true, 0, Vector3(8, 5, 8), func(r: Node3D) -> void:
		puff(r, "Leaves", "leaf", false, {"n": 36, "t": 5.0, "size": 0.13, "v": [0.6, 1.1], "spread": 25, "dir": Vector3(0.5, -1, 0.1), "c": ["#ffffff00", "#ffffffff", "#ffffffff", "#ffffff00"], "hue": ["#c8742a", "#d8a83a", "#8f3a1e", "#7a8a34"], "from": Vector3(4, 0.4, 4), "at": Vector3(0, 5, 0), "spin": 160, "reach": 8.0}))
	fx("fireflies", "ذباب كيضوي", true, 0, Vector3(6, 2.5, 6), func(r: Node3D) -> void:
		puff(r, "Dots", "dot", true, {"n": 26, "t": 4.0, "size": 0.09, "v": [0.1, 0.35], "spread": 180, "c": ["#d8ff7000", "#d8ff70ff", "#d8ff7020", "#d8ff70ff", "#d8ff7000"], "from": Vector3(3, 1.0, 3), "at": Vector3(0, 1.2, 0), "swirl": 0.2, "reach": 5.0}))
	fx("magic_cast", "سحر", false, 1.1, Vector3(2, 2.2, 2), func(r: Node3D) -> void:
		puff(r, "Ring", "ring", true, {"n": 1, "t": 0.5, "size": 1.3, "v": [0, 0], "c": ["#b48cffff", "#6a4aff00"], "grow": [0.2, 1.6], "once": true, "still": 1, "least": 1.0, "at": Vector3(0, 0.9, 0)})
		puff(r, "Stars", "star", true, {"n": 26, "t": 0.9, "size": 0.2, "v": [1.0, 2.6], "spread": 180, "c": ["#ffffffff", "#b48cffff", "#5a3aff00"], "damp": 2.0, "once": true, "from": 0.2, "at": Vector3(0, 0.9, 0), "spin": 200, "swirl": 3.0})
		light(r, "#a080ff", 3.0, 6.0, 0.9))
	fx("ice_cast", "سحر ديال الثلج", false, 1.1, Vector3(2, 2, 2), func(r: Node3D) -> void:
		puff(r, "Mist", "puff", false, {"n": 12, "t": 0.9, "size": 0.7, "v": [0.6, 1.4], "spread": 180, "c": ["#e8f8ffaa", "#c8ecff00"], "grow": [0.5, 1.7], "damp": 1.5, "once": true, "at": Vector3(0, 0.9, 0)})
		puff(r, "Shards", "spark", true, {"n": 28, "t": 0.6, "size": Vector2(0.06, 0.32), "v": [2.0, 4.0], "spread": 180, "c": ["#ffffffff", "#8ad8ffff", "#3a90ff00"], "damp": 3.0, "once": true, "long": true, "at": Vector3(0, 0.9, 0)})
		light(r, "#90d8ff", 3.0, 6.0, 0.9))
	fx("heal", "شفا", false, 1.6, Vector3(1.4, 2.2, 1.4), func(r: Node3D) -> void:
		puff(r, "Stars", "star", true, {"n": 24, "t": 1.3, "size": 0.18, "v": [0.8, 1.6], "spread": 6, "ring": 0.55, "c": ["#d8ffd000", "#a0ff8aff", "#40d86000"], "once": true, "burst": 0.5, "swirl": 1.6})
		puff(r, "Ring", "dot", true, {"n": 10, "t": 1.0, "size": 0.7, "v": [0.5, 0.9], "spread": 5, "ring": 0.4, "c": ["#80ff7000", "#60e86055", "#40d86000"], "once": true, "burst": 0.6})
		light(r, "#90ff80", 1.8, 5.0, 1.0))
	fx("level_up", "طلع مستوى", false, 1.9, Vector3(1.6, 3.0, 1.6), func(r: Node3D) -> void:
		puff(r, "Rays", "spark", true, {"n": 26, "t": 1.0, "size": Vector2(0.10, 1.5), "v": [1.6, 2.6], "spread": 0.5, "ring": 0.6, "c": ["#fff0a000", "#ffe070cc", "#ffb02000"], "once": true, "burst": 0.6, "long": true, "at": Vector3(0, 0.4, 0)})
		puff(r, "Stars", "star", true, {"n": 26, "t": 1.4, "size": 0.2, "v": [1.4, 2.8], "spread": 28, "g": Vector3(0, -1.2, 0), "c": ["#ffffffff", "#ffd850ff", "#ffa02000"], "once": true, "burst": 0.7, "from": 0.3, "spin": 200})
		light(r, "#ffe080", 3.0, 7.0, 1.0))
	fx("portal", "باب سحري", true, 0, Vector3(2.0, 2.4, 0.5), func(r: Node3D) -> void:
		var p := puff(r, "Ring", "dot", true, {"n": 90, "t": 0.9, "size": 0.34, "v": [0.0, 0.05], "c": ["#ffffff00", "#8ad0ffff", "#5a5affcc", "#3a20c000"], "ring": 1.0, "swirl": 0.0, "grow": [1.2, 0.4], "at": Vector3(0, 1.15, 0)})
		p.emission_ring_axis = Vector3(0, 0, 1)
		p.orbit_velocity_min = 0.0
		p.radial_accel_min = -1.8
		p.radial_accel_max = -0.8
		puff(r, "Core", "puff", true, {"n": 8, "t": 1.6, "size": 1.9, "v": [0, 0], "c": ["#2040c000", "#3a50ff66", "#2040c000"], "spin": 60, "at": Vector3(0, 1.15, 0), "least": 0.9})
		light(r, "#7090ff", 2.4, 7.0, 1.15))
	fx("shield_bubble", "درع سحري", true, 0, Vector3(2.0, 2.0, 2.0), func(r: Node3D) -> void:
		puff(r, "Bubble", "ring", true, {"n": 3, "t": 1.5, "size": 2.3, "v": [0, 0], "c": ["#60c8ff00", "#60c8ffbb", "#60c8ff00"], "grow": [0.92, 1.0, 1.05], "at": Vector3(0, 0.95, 0), "least": 0.98, "spin": 30, "local": true})
		puff(r, "Dots", "dot", true, {"n": 16, "t": 1.4, "size": 0.09, "v": [0.05, 0.2], "spread": 180, "c": ["#a0e8ff00", "#a0e8ffff", "#a0e8ff00"], "from": 0.95, "at": Vector3(0, 0.95, 0), "local": true}))
	fx("poison_cloud", "سم", true, 0, Vector3(3.0, 1.4, 3.0), func(r: Node3D) -> void:
		puff(r, "Cloud", "puff", false, {"n": 24, "t": 3.0, "size": 1.3, "v": [0.1, 0.3], "spread": 90, "c": ["#7aa02000", "#7aa02088", "#6a902000"], "grow": [0.6, 1.0, 1.5], "from": Vector3(0.9, 0.15, 0.9), "at": Vector3(0, 0.45, 0)})
		puff(r, "Bubbles", "ring", false, {"n": 12, "t": 1.2, "size": 0.14, "v": [0.2, 0.5], "spread": 10, "c": ["#c8f04000", "#c8f040ff", "#c8f04000"], "from": Vector3(0.9, 0.05, 0.9), "at": Vector3(0, 0.1, 0)}))
	fx("coin_pickup", "خديتي حاجة", false, 0.6, Vector3(0.9, 0.9, 0.9), func(r: Node3D) -> void:
		puff(r, "Stars", "star", true, {"n": 10, "t": 0.45, "size": 0.24, "v": [1.2, 2.2], "spread": 180, "c": ["#ffffffff", "#ffd850ff", "#ffb02000"], "damp": 3.0, "once": true, "spin": 200, "at": Vector3(0, 0.3, 0)})
		puff(r, "Ring", "ring", true, {"n": 1, "t": 0.3, "size": 0.7, "v": [0, 0], "c": ["#fff0a0ff", "#ffc04000"], "grow": [0.2, 1.4], "once": true, "still": 1, "least": 1.0, "at": Vector3(0, 0.3, 0)}))
	fx("hit_star", "ضربة كرتون", false, 0.4, Vector3(0.9, 0.9, 0.9), func(r: Node3D) -> void:
		puff(r, "Star", "star", true, {"n": 1, "t": 0.18, "size": 1.3, "v": [0, 0], "c": ["#ffffffff", "#ffe04000"], "grow": [0.4, 1.2], "once": true, "least": 1.0})
		puff(r, "Lines", "spark", true, {"n": 9, "t": 0.22, "size": Vector2(0.06, 0.4), "v": [2.4, 3.6], "spread": 180, "c": ["#ffffffff", "#ffe07000"], "damp": 6.0, "once": true, "long": true}))
	fx("confetti", "كونفيتي", false, 3.0, Vector3(3.0, 3.5, 3.0), func(r: Node3D) -> void:
		puff(r, "Paper", "glow_square", false, {"n": 90, "t": 2.8, "size": Vector2(0.09, 0.05), "v": [4.0, 7.5], "spread": 30, "g": Vector3(0, -3.2, 0), "damp": 1.6, "c": ["#ffffffff", "#ffffffff", "#ffffff00"], "hue": ["#ff4a5a", "#ffc83a", "#4ad86a", "#3a9aff", "#c86aff"], "once": true, "spin": 420, "reach": 8.0}))
	fx("bubbles", "نفاخات ديال الما", true, 0, Vector3(1.0, 3.0, 1.0), func(r: Node3D) -> void:
		puff(r, "Bubbles", "ring", false, {"n": 22, "t": 2.6, "size": 0.12, "v": [0.8, 1.3], "spread": 8, "c": ["#e8fbff00", "#e8fbffcc", "#e8fbffaa", "#e8fbff00"], "from": 0.2, "swirl": 0.5, "grow": [0.5, 1.2], "reach": 4.0}))
	fx("dust_motes", "غبار فالضو", true, 0, Vector3(5, 3, 5), func(r: Node3D) -> void:
		puff(r, "Dots", "dot", true, {"n": 60, "t": 6.0, "size": 0.025, "v": [0.03, 0.12], "spread": 180, "c": ["#fff0d000", "#fff0d0aa", "#fff0d000"], "from": Vector3(2.5, 1.5, 2.5), "at": Vector3(0, 1.5, 0), "reach": 4.0}))
	var f := FileAccess.open(OUT + "kit.json", FileAccess.WRITE)
	var tris := 0
	for p in list: tris += p.parts
	f.store_string(JSON.stringify({"folder": "", "materials": mats.size(), "pieces": list, "repo": "fx", "scale": 1.0, "surfaces_before": list.size(), "surfaces_now": list.size(), "tris": tris}, "", true))
	print("effects: ", list.size(), " materials ", mats.size())
	quit()
