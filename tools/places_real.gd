extends RefCounted
## The realistic places. x is right, z is towards you, everything in metres.
const LIST := ["place_street", "place_souk", "place_house", "place_workshop", "place_metro", "place_classroom", "place_harbour", "place_fort"]

# ---------------------------------------------------------------- a city street, 64 x 40 m
func place_street(k: Object) -> void:
	k.floor_("asphalt", -34, -4.2, 34, 4.2)
	for s: float in [-1.0, 1.0]:
		k.box("sidewalk", Vector3(0, -0.02, s * 5.9), Vector3(68, 0.34, 3.4))
		k.box("concrete_worn", Vector3(0, -0.015, s * 4.12), Vector3(68, 0.33, 0.18))
	for i in 17:
		k.box("paint_white", Vector3(-32 + i * 4, 0.004, 0), Vector3(1.8, 0.01, 0.14), 0.0, false, "Y")
	for z in 7:
		k.box("paint_white", Vector3(-9.0, 0.004, -3.45 + z * 1.15), Vector3(2.6, 0.01, 0.55), 0.0, false, "Y")
	# the row at the back looks at you, the row in front looks away
	var x := -31.0
	for b: Array in [["apart_rose", 18, 12], ["apart_blue", 6, 12], ["apart_white", 15, 12], ["apart_ochre", 9, 12], ["factory_office", 12, 9]]:
		k.put(b[0], x + b[1] * 0.5, -7.75 - b[2] * 0.5)
		x += b[1] + 0.35
	x = -31.0
	for b: Array in [["apart_brick", 12, 12], ["apart_white", 15, 12], ["apart_ochre", 9, 12], ["apart_blue", 6, 12], ["apart_brick", 12, 12], ["apart_ochre", 9, 12]]:
		k.put(b[0], x + b[1] * 0.5, 7.75 + b[2] * 0.5, 180)
		x += b[1] + 0.35
	k.floor_("concrete_worn", -34, -21, 34, -7.4, 0.13)
	k.floor_("concrete_worn", -34, 7.4, 34, 21, 0.13)
	for i in 6:
		k.put("street_lamp", -27 + i * 11, -4.75, 0, 0.15)
		k.put("street_lamp", -21.5 + i * 11, 4.75, 180, 0.15)
		k.light(-27 + i * 11, 3.75, -4.75, "#ffd9a0", 1.6, 9.0)
		k.light(-21.5 + i * 11, 3.75, 4.75, "#ffd9a0", 1.6, 9.0)
	var n_ := 0
	for c: Array in [[-24, -3.0, 91], [-17.5, -3.05, 88], [3, 3.0, 270], [15, -3.0, 90], [24.5, 3.05, 268]]:
		k.put(["car_hatch", "car_covered", "car_sedan", "car_van"][n_ % 4], c[0], c[1], c[2])
		n_ += 1
	for c: Array in [["hydrant", -12.2, -4.7, 0], ["trash_can", -14.4, -7.0, 20], ["trash_can_rust", 9.6, 7.0, 200], ["trash_bag", 10.3, 6.9, 40], ["trash_bag", 10.8, 6.6, 130], ["trash_bag", -13.6, -6.9, 80], ["utility_box", 19.6, -6.95, 0], ["bench_street", -4, -6.7, 0], ["bench_street", 17, 6.7, 180], ["planter_long", -1.2, -6.9, 0], ["planter_long", -6.8, -6.9, 0], ["box_cardboard", 11.6, 6.9, 15], ["box_cardboard", 11.55, 6.95, 40], ["tyre", -29.5, 6.8, 0], ["hand_truck", 27.5, -6.7, 180]]:
		k.put(c[0], c[1], c[2], c[3], 0.15)
	# a small cafe outside
	for t: Array in [[-24.5, 6.1], [-21.8, 6.2]]:
		k.put("cafe_table", t[0], t[1], 10, 0.15)
		k.put("cafe_chair", t[0] - 0.75, t[1], 90, 0.15)
		k.put("cafe_chair", t[0] + 0.75, t[1] + 0.05, -90, 0.15)
		k.put("tea_cup", t[0] + 0.1, t[1], 40, 0.88)
	k.cloth("cloth_red", Vector3(-23.2, 3.05, 6.55), 6.4, 1.9, 0.05, 0.55, 180)
	k.put("coffee_cart", -18.6, 6.6, 180, 0.15)
	k.put("payphone", 6.4, -7.58, 0, 1.1)
	k.put("camera_security", 26.4, -7.7, 0, 4.2)
	for a: Array in [[-10.2, 4.1], [2.4, 7.1], [2.4, 4.2], [20, 5.0]]:
		k.put("aircon", a[0], -7.55, 0, a[1])
	k.put("fire_escape", -20.6, -7.15, 0, 3.0)
	k.put("manhole", 7, 0.8, 0, -0.045)
	k.put("manhole", -26, -0.6, 0, -0.045)
	for i in 5:
		k.put("barrier_concrete", -33.2, -3.4 + i * 1.7, 90)
		k.put("barrier_concrete", 33.2, -3.4 + i * 1.7, 90)
	k.spot("start", -29, 0, 270)
	for p: Array in [[-10, 2], [0, -5.6], [12, 1], [22, -2], [28, 5.8], [6, 5.8]]:
		k.spot("enemy", p[0], p[1], -90)
	for p: Array in [[-13.2, -6.6], [11, 6.2], [27, -6.4]]:
		k.spot("item", p[0], p[1], 0, 0.15)

# ---------------------------------------------------------------- an old market, 30 x 24 m
func _stall(k: Object, x: float, z: float, turn: float, cloth: String, goods: Array) -> void:
	var b := Basis(Vector3.UP, deg_to_rad(turn))
	var at := func(px: float, pz: float) -> Vector3: return Vector3(x, 0, z) + b * Vector3(px, 0, pz)
	for p: Array in [[-1.35, -0.75], [1.35, -0.75], [-1.35, 0.75], [1.35, 0.75]]:
		var q: Vector3 = at.call(p[0], p[1])
		k.box("planks", q + Vector3.UP * (1.2 if p[1] > 0 else 1.35), Vector3(0.09, 2.4 if p[1] > 0 else 2.7, 0.09), turn)
	k.box("planks", at.call(0, 0) + Vector3.UP * 0.74, Vector3(2.6, 0.07, 1.25), turn)
	k.box("planks", at.call(0, 0.55) + Vector3.UP * 0.4, Vector3(2.5, 0.62, 0.05), turn)
	k.box("planks", at.call(0, 0) + Vector3.UP * 0.18, Vector3(2.5, 0.05, 1.0), turn, false)
	k.cloth(cloth, at.call(0, 0.18) + Vector3.UP * 2.72, 3.0, 2.3, 0.16, 0.42, turn)
	var i := 0
	for g: String in goods:
		var q: Vector3 = at.call(-0.85 + 0.85 * (i % 3), 0.28 if i < 3 else -0.32)
		if g in ["apple", "lime", "lemon", "pomegranate", "onion", "sweet_potato", "avocado"]:
			k.put("crate_plastic" if i % 2 == 0 else "basket", q.x, q.z, turn + 90 + k.rng.randf_range(-4, 4), 0.775, 1.25 if i % 2 == 0 else 1.7)
			k.heap(g, 46 if g != "pomegranate" else 30, q + Vector3.UP * (0.9 if i % 2 == 0 else 0.84), 0.42, 0.40, 0.55)
		else:
			k.put(g, q.x, q.z, turn + k.rng.randf_range(-20, 20), 0.775)
		i += 1

func place_souk(k: Object) -> void:
	k.floor_("pavers", -15, -12, 15, 12)
	# walls of the old town, each piece with its own paint
	var h := 5.2
	k.wall("plaster_yellow", -15, -12, -5, -12, h, [[1.2, 3.2, 0, 2.6], [5.4, 7.4, 0, 2.6]], 0.4)
	k.wall("plaster_white", -5, -12, 5, -12, h + 0.7, [[3.4, 6.6, 0, 3.6]], 0.5)
	k.wall("plaster_red", 5, -12, 15, -12, h, [[2.4, 4.4, 0, 2.6], [6.6, 8.6, 0, 2.6]], 0.4)
	k.wall("plaster_red", -15, 12, -3, 12, h, [[2.0, 4.0, 0, 2.6]], 0.4)
	k.wall("plaster_yellow", -3, 12, 15, 12, h, [[1.5, 4.5, 0, 3.4], [8.4, 10.4, 0, 2.6], [13, 15, 0, 2.6]], 0.4)
	k.wall("plaster_blue", -15, -12, -15, 12, h, [[4, 6, 0, 2.6], [16, 18, 0, 2.6]], 0.4)
	k.wall("plaster_white", 15, -12, 15, 12, h, [[9.5, 12.5, 0, 3.4]], 0.4)
	for m: Array in [[0, -12, 12.4, 0.5], [0, 12, 30.4, 0.45]]:
		k.box("roof_tiles", Vector3(m[0], (h + 0.75) if m[1] < 0 else h + 0.05, m[1]), Vector3(m[2] if m[1] > 0 else 10.4, 0.1, 0.8), 0.0, false)
	# shops: a dark room behind each hole, some shut
	for s: Array in [[-12.8, -12.9, 0], [-8.6, -12.9, 0], [8.4, -12.9, 0], [12.6, -12.9, 0], [-12, 12.9, 180], [6.4, 12.9, 180], [11, 12.9, 180]]:
		k.box("plaster_grey", Vector3(s[0], 1.4, s[1] + (-0.6 if s[2] == 0 else 0.6)), Vector3(2.6, 2.9, 0.1), 0.0, true, "Z" if s[2] == 0 else "z")
		for e: float in [-1.05, 1.05]:
			k.box("plaster_grey", Vector3(s[0] + e, 1.4, s[1]), Vector3(0.08, 2.9, 1.5), 0.0, false, "xX")
		k.box("concrete", Vector3(s[0], -0.13, s[1]), Vector3(2.3, 0.3, 1.6))
		k.box("plaster_grey", Vector3(s[0], 2.65, s[1]), Vector3(2.3, 0.1, 1.6), 0.0, false, "y")
	for s: Array in [["shutter_door", -8.95, -11.9, 0], ["shutter_door", -8.0, -11.9, 0], ["shutter_graffiti", 12.15, -11.9, 0], ["shutter_door", 13.1, -11.9, 0], ["shutter_door", -11.5, 11.9, 180], ["shutter_door", -12.5, 11.9, 180]]:
		k.put(s[0], s[1], s[2], s[3])
	k.put("shelves_display", -12.8, -13.1, 0, 0.02)
	k.put("brass_vase", -12.6, -13.0, 0, 1.58)
	k.put("ceramic_vase", -13.0, -13.0, 0, 1.58)
	k.put("shelves_display", 8.4, -13.1, 0, 0.02)
	k.put("rack_steel", 6.4, 13.1, 180, 0.02)
	k.put("rack_steel", 11, 13.1, 180, 0.02)
	k.light(-12.8, 2.2, -12.6, "#ffc27a", 1.2, 4.0)
	k.light(8.4, 2.2, -12.6, "#ffc27a", 1.2, 4.0)
	k.light(6.4, 2.2, 12.6, "#ffc27a", 1.2, 4.0)
	# two rows of stalls with a lane between them
	_stall(k, -8.5, -4.2, 0, "cloth_red", ["apple", "lemon", "lime", "onion", "sweet_potato"])
	_stall(k, -4.2, -4.4, 0, "cloth_cream", ["brass_pot", "brass_vase", "jug", "brass_vase_low", "ceramic_vase_round", "tea_set"])
	_stall(k, 4.4, -4.3, 0, "cloth_ochre", ["pomegranate", "avocado", "apple", "bananas", "bananas", "bananas"])
	_stall(k, 8.8, -4.1, 0, "cloth_green", ["sweet_potato", "onion", "lime"])
	_stall(k, -8.7, 3.6, 180, "cloth_blue", ["ceramic_vase", "ceramic_vase_round", "brass_vase", "brass_pan", "brass_pot", "jug"])
	_stall(k, -4.3, 3.8, 180, "cloth_ochre", ["lemon", "pomegranate", "onion"])
	_stall(k, 4.2, 3.7, 180, "cloth_red", ["bananas", "apple", "bananas", "avocado", "lime"])
	_stall(k, 8.6, 3.9, 180, "cloth_cream", ["basket_deep", "basket_deep", "basket_deep", "plant_small", "plant_small", "plant_small"])
	# beams across the lane with cloth for shade
	for i in 7:
		k.box("planks", Vector3(-12 + i * 4, 4.4, 0), Vector3(0.12, 0.12, 23.6), 0.0, false)
	for c: Array in [["cloth_cream", -10], ["cloth_red", -2], ["cloth_ochre", 6], ["cloth_cream", 10]]:
		k.cloth(c[0], Vector3(c[1], 4.4, -0.2), 3.8, 6.5, 0.5)
	for p: Array in [["barrel_wood", -13.6, -9.8, 0], ["barrel_wood", -12.8, -10.4, 60], ["barrel_broken", -13.4, -8.6, 30], ["crate_open", -10.4, -10.8, 80], ["crate_long", 11.2, -10.6, 5], ["crate_long", 11.25, -10.55, 8], ["crate_plastic", 13.6, -7.6, 20], ["crate_plastic", 13.55, -7.55, 60], ["crate_bread", 13.7, -6.8, 10], ["hand_truck", 13.7, 4.6, -90], ["stool_folding", -8.6, -5.6, 20], ["stool_folding", 4.6, -5.7, -30], ["chair_plastic", -4.4, 5.3, 170], ["stool_folding", 8.7, 5.4, 10], ["ceramic_vase", -13.9, 7.6, 0], ["ceramic_vase", -13.4, 8.1, 40], ["brass_vase", -13.9, 8.6, 0], ["plant_pot_big", 2.0, -11.0, 0], ["plant_pot_big", -2.0, -11.0, 90], ["bench_wood", 13.9, 8.6, -90], ["basket_deep", -6.4, 11.2, 0], ["basket_deep", -5.9, 11.1, 60], ["cash_register", 11.3, 11.0, 200]]:
		k.put(p[0], p[1], p[2], p[3], 0.0 if p[0] != "cash_register" else 0.0)
	for l: Array in [[-6.4, -0.2], [1.6, 0.2], [9.6, -0.1]]:
		k.put("light_pendant", l[0], l[1], 0, 3.05)
		k.light(l[0], 2.95, l[1], "#ffcf8a", 1.5, 8.0)
	for l: Array in [[-2.7, -11.68, 0], [2.7, -11.68, 0], [14.72, -3.4, -90], [14.72, 1.4, -90]]:
		k.put("wall_lamp", l[0], l[1], l[2], 2.6, 0.7)
	k.floor_("pavers", -1.7, -16, 1.7, -12)
	k.floor_("pavers", 15, -3.0, 19, 1.0)
	k.floor_("pavers", -1.6, 12, 1.6, 16)
	for w: Array in [[0, -16.2, 6, 0], [0, 16.2, 6, 180], [19.2, -1, 6, -90], [-15.9, -7, 3, 90], [-15.9, 5, 3, 90]]:
		k.box("plaster_yellow", Vector3(w[0], 2.2, w[1]), Vector3(w[2], 4.8, 0.3), w[3], true, "Z")
	for w: Array in [[-2.2, -14, 90], [2.2, -14, -90], [-2.2, 14, 90], [2.2, 14, -90], [17, -3.6, 0], [17, 1.6, 180]]:
		k.box("plaster_red", Vector3(w[0], 2.2, w[1]), Vector3(4.2, 4.8, 0.3), w[2], true, "Z")
	# carpets for sale on the bare walls, and pots along them
	for c: Array in [[-14.74, -4.4, 90, "cloth_red"], [-14.74, -2.6, 90, "cloth_blue"], [-14.74, -0.8, 90, "cloth_ochre"], [14.74, 4.2, -90, "cloth_green"], [14.74, 6.0, -90, "cloth_red"], [-7, 11.72, 180, "cloth_ochre"], [-5.2, 11.72, 180, "cloth_blue"], [3, 11.72, 180, "cloth_red"]]:
		k.box(c[3], Vector3(c[0], 1.95, c[1]), Vector3(1.4, 2.3, 0.05), c[2], false)
		k.box("cloth_cream", Vector3(c[0], 1.95, c[1]) + Basis(Vector3.UP, deg_to_rad(c[2])) * Vector3(0, 0, 0.03), Vector3(1.05, 1.85, 0.02), c[2], false, "Z")
		k.box(c[3], Vector3(c[0], 1.95, c[1]) + Basis(Vector3.UP, deg_to_rad(c[2])) * Vector3(0, 0, 0.045), Vector3(0.8, 1.55, 0.02), c[2], false, "Z")
	for p: Array in [["ceramic_vase", 13.8, 3.2, 0], ["brass_vase", 13.9, 7.4, 0], ["barrel_wood", -13.9, 1.8, 0], ["basket_deep", -14.0, 2.9, 0], ["carpet_none", 0, 0, 0]]:
		if p[0] != "carpet_none":
			k.put(p[0], p[1], p[2], p[3])
	k.spot("start", 0, 10.5, 0)
	for p: Array in [[-11, 0], [0, -8], [11, 0.5], [-6.5, 8.5], [7, -8.5]]:
		k.spot("enemy", p[0], p[1], 0)
	for p: Array in [[-13, -11], [13.6, 10.6], [-13.6, 10.6]]:
		k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- a house with everything in it, 13 x 10 m
func place_house(k: Object) -> void:
	var h := 2.75
	k.floor_("laminate", -6.5, -5, 6.5, 5, 0.0)
	k.box("tiles_floor", Vector3(3.6, 0.006, 2.6), Vector3(5.8, 0.012, 4.8), 0.0, false, "Y")
	k.box("tiles_bath", Vector3(5.2, 0.006, -3.4), Vector3(2.6, 0.012, 3.2), 0.0, false, "Y")
	# outside walls, then the ones inside; holes: doors 0.95 wide, windows from 0.95 up
	k.wall("wall_paint", -6.5, -5, 6.5, -5, h, [[1.3, 3.1, 0.95, 2.2], [6.3, 7.9, 0.95, 2.2], [11.2, 11.9, 1.5, 2.2]], 0.24)
	k.wall("wall_paint", -6.5, 5, 6.5, 5, h, [[1.4, 3.8, 0.8, 2.25], [5.2, 6.25, 0, 2.15], [9.0, 10.8, 1.05, 2.2]], 0.24)
	k.wall("wall_paint", -6.5, -5, -6.5, 5, h, [[1.3, 2.9, 0.95, 2.2], [6.6, 8.6, 0.8, 2.25]], 0.24)
	k.wall("wall_paint", 6.5, -5, 6.5, 5, h, [[7.2, 8.6, 1.05, 2.2]], 0.24)
	k.wall("wall_paint", -6.5, -0.8, 6.5, -0.8, h, [[4.22, 5.3, 0, 2.1], [6.15, 7.23, 0, 2.1], [8.8, 9.88, 0, 2.1]], 0.12)
	k.wall("wall_paint", -0.6, -5, -0.6, -0.8, h, [], 0.12)
	k.wall("wall_paint", 3.8, -5, 3.8, -0.8, h, [[2.6, 3.68, 0, 2.1]], 0.12)
	k.wall("wall_paint", 0.6, 0.2, 0.6, 5, h, [[0.0, 1.7, 0, 2.3]], 0.12)
	k.ceiling("wall_paint", -6.62, -5.12, 6.62, 5.12, h)
	for w: Array in [[-4.3, -5, 0], [0.6, -5, 0], [-3.9, 5, 0], [3.4, 5, 0], [-6.5, -2.9, 90], [-6.5, 2.6, 90], [6.5, 2.9, 90]]:
		var wide := 2.4 if w[0] == -3.9 else 2.0 if w[1] == 2.6 else 1.4 if w[0] == 6.5 else 1.8 if w[0] != 0.6 and w[1] != -2.9 else 1.6
		k.box("glass_clear", Vector3(w[0], 1.55, w[1]), Vector3(wide, 1.35, 0.03), w[2], false)
		k.box("paint_white", Vector3(w[0], 0.9, w[1]), Vector3(wide + 0.1, 0.06, 0.34), w[2], false)
		for e: float in [-0.5, 0.0, 0.5]:
			var o := Basis(Vector3.UP, deg_to_rad(w[2])) * Vector3(e * wide * 0.98, 0, 0)
			k.box("paint_white", Vector3(w[0], 1.57, w[1]) + o, Vector3(0.06, 1.32, 0.09), w[2], false)
	for b: Array in [[0, -4.86, 12.8, 0], [-6.36, 0, 9.8, 90], [-3.0, 4.86, 6.8, 0]]:
		k.box("paint_white", Vector3(b[0], 0.05, b[1]), Vector3(b[2], 0.1, 0.03), b[3], false)
	# living room
	k.box("carpet", Vector3(-3.6, 0.012, 2.1), Vector3(3.4, 0.02, 2.4), 0.0, false)
	for p: Array in [["sofa", -3.6, 0.0, 0], ["armchair", -5.6, 2.0, 80], ["armchair", -1.7, 2.2, -85], ["coffee_table", -3.6, 2.1, 0], ["cabinet_tv", -3.7, 4.55, 180], ["bookshelf", -0.05, 3.9, -90], ["plant_pot_big", -5.9, 4.3, 0], ["grandfather_clock", -5.9, -0.45, 0]]:
		k.put(p[0], p[1], p[2], p[3])
	k.put("tv_old", -3.7, 4.55, 180, 0.68)
	k.put("tea_set", -3.8, 2.05, 30, 0.52)
	k.put("tea_cup", -3.35, 2.2, 0, 0.52)
	k.put("pillows", -4.1, 0.05, 10, 0.42, 0.7)
	k.put("books", 0.0, 3.9, -90, 1.09)
	k.put("books", 0.0, 3.7, -90, 0.73)
	k.put("picture_wide", -3.6, -0.72, 0, 1.55, 1.3)
	k.put("picture_tall", -0.45, -0.72, 0, 1.4)
	# kitchen, with a counter
	k.box("tiles_white", Vector3(6.36, 1.35, 1.4), Vector3(0.03, 0.9, 2.6), 0.0, false)
	k.box("planks", Vector3(6.05, 0.45, 1.35), Vector3(0.62, 0.86, 1.3))
	k.box("marble", Vector3(6.03, 0.9, 1.35), Vector3(0.68, 0.05, 1.36))
	for p: Array in [["stove", 6.0, 2.4, -90], ["cabinet_low", 6.0, 0.1, -90], ["cabinet_tall", 1.1, 4.5, 180], ["dining_table", 3.2, 2.7, 90], ["dining_chair", 2.0, 2.2, 90], ["dining_chair", 2.0, 3.2, 95], ["dining_chair", 4.3, 2.2, -90], ["dining_chair", 4.35, 3.2, -84], ["trash_can", 5.9, 4.4, 0]]:
		k.put(p[0], p[1], p[2], p[3])
	k.put("microwave", 6.1, 1.6, -90, 0.93, 0.62)
	k.put("kettle", 6.0, 1.0, -60, 0.93)
	k.put("pot_enamel", 5.95, 2.25, 0, 0.86)
	k.put("brass_pan", 6.05, 2.55, 30, 0.86)
	k.put("ceramic_vase_round", 3.2, 2.7, 0, 0.88)
	k.put("wall_clock", 6.36, 2.6, -90, 1.75)
	# bedroom
	for p: Array in [["bed_gothic", -4.2, -3.1, 90], ["nightstand", -6.1, -1.5, 90], ["drawers", -1.0, -3.2, -90], ["plant_pot", -6.05, -4.55, 0]]:
		k.put(p[0], p[1], p[2], p[3])
	k.put("desk_lamp", -6.1, -1.5, 60, 0.7, 0.6)
	k.put("mirror", -2.2, -4.86, 0, 1.2, 1.5)
	# study
	for p: Array in [["office_desk", 0.75, -4.3, 0], ["school_chair", 0.8, -3.4, 180], ["day_bed", 0.0, -2.1, 90], ["rack_steel", 3.45, -3.5, -90], ["suitcase", 2.6, -4.6, 20]]:
		k.put(p[0], p[1], p[2], p[3])
	k.put("laptop", 0.7, -4.3, 180, 0.79, 0.6)
	k.put("desk_lamp", 1.5, -4.4, -30, 0.79, 0.7)
	k.put("box_cardboard", 3.45, -3.5, 0, 1.31)
	# store room
	for p: Array in [["rack_worn", 6.1, -3.6, -90], ["ladder", 4.4, -4.5, 20], ["box_cardboard", 5.9, -1.9, 0], ["jerrycan", 5.3, -4.5, 60]]:
		k.put(p[0], p[1], p[2], p[3])
	k.put("tool_chest", 6.1, -3.5, -90, 1.03, 0.8)
	for l: Array in [[-3.6, 2.1, "ceiling_fan"], [3.2, 2.7, "ceiling_lamp"], [-3.4, -2.9, "ceiling_lamp"], [1.6, -2.9, "ceiling_lamp"]]:
		k.hang(l[2], l[0], h - (0.52 if l[2] == "ceiling_fan" else 0.95), l[1])
		k.light(l[0], h - 0.75, l[1], "#ffe2ba", 1.5, 6.5)
	k.light(5.1, h - 0.5, -2.8, "#ffe2ba", 0.8, 4.0)
	k.light(0.0, h - 0.4, 0.3, "#ffe2ba", 0.8, 4.0)
	k.box("concrete", Vector3(-0.8, -0.1, 5.9), Vector3(2.4, 0.2, 1.7))
	k.spot("start", -0.8, 4.2, 0)
	for p: Array in [[-4.9, -1.6], [2.2, -1.6], [4.8, 4.2]]:
		k.spot("enemy", p[0], p[1])
	for p: Array in [[-6.0, -4.0], [5.4, -4.3], [1.2, 0.8], [-0.9, -4.4]]:
		k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- a workshop and store, 26 x 16 m, 6 m high
func place_workshop(k: Object) -> void:
	k.floor_("hangar", -13, -8, 13, 8)
	k.box("paint_yellow", Vector3(-4.2, 0.004, 0), Vector3(0.12, 0.008, 15), 0.0, false, "Y")
	k.box("paint_yellow", Vector3(4.2, 0.004, 0), Vector3(0.12, 0.008, 15), 0.0, false, "Y")
	var h := 6.0
	var high := [[2, 5, 3.4, 5.2], [7, 10, 3.4, 5.2], [16, 19, 3.4, 5.2], [21, 24, 3.4, 5.2]]
	k.wall("castle", -13, -8, 13, -8, h, high, 0.35)
	k.wall("castle", -13, 8, 13, 8, h, [[10.4, 15.6, 0, 4.2]] + high, 0.35)
	k.wall("castle", -13, -8, -13, 8, h, [[2.0, 3.0, 0, 2.15]], 0.35)
	k.wall("castle", 13, -8, 13, 8, h, [], 0.35)
	for s: float in [-8.0, 8.0]:
		for x: float in [-9.5, -4.5, 4.5, 9.5]:
			k.box("glass_clear", Vector3(x, 4.3, s), Vector3(3, 1.8, 0.04), 0.0, false)
			for e in 5:
				k.box("steel", Vector3(x - 1.5 + e * 0.75, 4.3, s), Vector3(0.05, 1.8, 0.1), 0.0, false)
			k.box("steel", Vector3(x, 4.3, s), Vector3(3, 0.05, 0.1), 0.0, false)
	for x: float in [-13.0, -6.5, 0.0, 6.5, 13.0]:
		k.box("steel", Vector3(x, 5.75, 0), Vector3(0.22, 0.4, 16), 0.0, false, "xXyzZ", "Ceiling")
		for z: float in [-7.7, 7.7]:
			k.box("steel", Vector3(clampf(x, -12.7, 12.7), 3, z), Vector3(0.28, 6, 0.28))
	k.ceiling("corrugated", -13.2, -8.2, 13.2, 8.2, h)
	for x: float in [-11.4, -8.9, -6.4]:
		k.put("rack_wide", x, -7.35, 0)
	for i in 9:
		k.put("box_cardboard", -12.1 + i * 0.75, -7.35, k.rng.randf_range(-20, 20), [0.08, 1.06, 1.6][i % 3] if i % 3 != 0 else 0.82)
	for p: Array in [["tool_cart", -9.4, -3.2, 20], ["tool_chest", -11.9, -0.6, 90], ["generator", -10.2, 3.6, 70], ["storage_cart", -6.6, 2.0, 95], ["hand_truck", -12.3, 4.8, 90], ["ladder", -5.2, -6.6, -20], ["office_desk", 11.6, -5.4, -90], ["school_chair", 10.4, -5.3, 90], ["rack_worn", 12.5, -2.6, -90], ["rack_worn", 12.5, -1.6, -90], ["extinguisher", 12.5, 0.4, -90], ["crate_military", 9.4, 5.6, 10], ["crate_military", 9.45, 5.6, 4], ["crate_ammo", 10.9, 6.2, -5], ["crate_ammo", 10.85, 6.25, 3], ["propane", 7.0, 7.2, 0], ["propane", 7.5, 7.25, 90], ["propane", 7.25, 6.8, 40], ["sign_wet", 1.5, 3.2, 30], ["jerrycan", -11.0, 3.2, 20], ["jerrycan", -11.25, 3.7, 80], ["tyre", -12.5, 2.0, 0], ["wheelchair", 11.7, 3.0, -130]]:
		k.put(p[0], p[1], p[2], p[3])
	k.put("crate_military", 9.45, 5.6, 4, 0.31)
	k.put("crate_ammo", 10.85, 6.25, 3, 0.48)
	for i in 7:
		k.put(["barrel_steel", "barrel_blue", "barrel_plastic"][i % 3], 5.6 + (i % 4) * 0.72, -7.2 + (i / 4) * 0.75, i * 50.0)
	for i in 8:
		k.put("cement_bag", -1.6 + (i % 2) * 0.55, -6.7, 90 + k.rng.randf_range(-6, 6), (i / 2) * 0.17)
	for i in 5:
		k.put("crate_long", 1.4 + (i % 2) * 1.0, -6.9, 0 + k.rng.randf_range(-4, 4), (i / 2) * 0.36)
	k.put("laptop", 11.6, -5.2, 90, 0.79, 0.6)
	k.put("desk_lamp", 11.8, -6.0, 60, 0.79, 0.7)
	k.put("chalkboard", 8.4, -7.0, 10)
	k.put("fire_alarm", 12.8, 0.9, -90, 1.5)
	k.put("power_box", 12.72, -4.0, -90, 1.4)
	k.put("camera_security", -12.6, 6.8, 120, 4.6)
	k.put("crane", 0, 0, 0, 0.55, 1.0)
	for i in 5:
		k.hang("air_duct", 10.6, 5.05, -5.4 + i * 1.8, 0)
	k.hang("air_vent", 10.6, 4.62, 0, 0)
	for x: float in [-8.4, 0.0, 8.4]:
		for z: float in [-3.6, 3.6]:
			k.hang("light_caged", x, 4.95, z, 0)
			k.light(x, 4.7, z, "#fff1d6", 2.2, 9.5, x == 0.0)
	for s: Array in [[-4.0, 0.0], [4.0, 180.0]]:
		for i in 3:
			k.put("pipe", -12.6, 5.0 + i * 0.01 - 0.6 * i, 0, 0.2 + 0.0 * i)
	k.spot("start", 0, 6.8, 0)
	for p: Array in [[-9, 0.6], [2, -3.6], [9.8, 0.2], [-3, -5], [6, 3]]:
		k.spot("enemy", p[0], p[1])
	for p: Array in [[-12.2, -5.8], [12, 7], [3.2, -5.6]]:
		k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- an underground station, 40 x 14 m
func place_metro(k: Object) -> void:
	var h := 4.4
	# platform on this side, the track behind it one step lower
	k.box("terrazzo", Vector3(0, -0.6, 2.6), Vector3(40, 1.2, 8.8))
	k.box("paint_yellow", Vector3(0, 0.004, -1.25), Vector3(40, 0.008, 0.35), 0.0, false, "Y")
	k.box("concrete_worn", Vector3(0, -0.05, -1.75), Vector3(40, 0.12, 0.12), 0.0, false)
	k.floor_("gravel", -20, -7, 20, -1.8, -1.15)
	for z: float in [-5.2, -3.76]:
		k.box("rail", Vector3(0, -1.02, z), Vector3(40, 0.14, 0.07), 0.0, false)
	for i in 50:
		k.box("planks", Vector3(-19.6 + i * 0.8, -1.12, -4.48), Vector3(0.24, 0.1, 2.5), 0.0, false, "xXYzZ")
	k.wall("tiles_white", -20, -7, 20, -7, h + 1.15, [], 0.3, -1.15)
	k.wall("tiles_white", -20, 7, 20, 7, h, [[4, 7.4, 0, 3.0], [32.6, 36, 0, 3.0]], 0.3)
	for s: float in [-1.0, 1.0]:
		k.wall("tiles_white", s * 20, -1.8, s * 20, 7, h, [], 0.3)
		k.wall("concrete", s * 20, -7, s * 20, -1.8, h + 1.15, [[0.0, 5.2, 0, 4.7]], 0.3, -1.15)
		k.box("paint_black", Vector3(s * 23.0, 0.5, -4.4), Vector3(0.1, 4.6, 5.2), 0.0, true, "x" if s > 0 else "X")
		k.box("concrete", Vector3(s * 21.5, 0.6, -7.0), Vector3(3.0, 4.6, 0.2), 0.0, true, "Z")
		k.box("concrete", Vector3(s * 21.5, 0.6, -1.8), Vector3(3.0, 4.6, 0.2), 0.0, true, "z")
		k.box("gravel", Vector3(s * 21.5, -1.3, -4.4), Vector3(3.0, 0.3, 5.2), 0.0, true, "Y")
		k.box("concrete", Vector3(s * 21.5, 3.5, -4.4), Vector3(3.0, 0.3, 5.2), 0.0, false, "y")
	for z: float in [-6.83, 6.83]:
		k.box("paint_green", Vector3(0, 2.55, z), Vector3(40, 0.34, 0.03), 0.0, false, "Z" if z < 0 else "z")
	k.ceiling("concrete", -20.2, -7.2, 20.2, 7.2, h)
	for i in 6:
		var x := -16.5 + i * 6.6
		k.box("tiles_white", Vector3(x, h * 0.5, 1.6), Vector3(0.62, h, 0.62))
		k.box("paint_green", Vector3(x, 2.55, 1.6), Vector3(0.66, 0.34, 0.66), 0.0, false, "xXzZ")
		k.box("concrete", Vector3(x, h - 0.22, 0), Vector3(0.5, 0.44, 14), 0.0, false, "xXyzZ", "Ceiling")
	# stairs up and out, cut off by a gate
	for sx: float in [-14.3, 14.3]:
		for i in 14:
			k.box("terrazzo", Vector3(sx, 0.09 + i * 0.18 - 0.6, 7.4 + i * 0.3), Vector3(3.2, 1.2, 0.32), 0.0, false, "YzZ")
		for e: float in [-1.75, 1.75]:
			k.box("tiles_white", Vector3(sx + e, 2.2, 9.4), Vector3(0.2, 5.2, 4.8), 0.0, true, "xX")
		k.box("concrete", Vector3(sx, 4.8, 9.4), Vector3(3.4, 0.1, 4.8), 0.0, false, "y")
		k.box("paint_black", Vector3(sx, 3.6, 11.8), Vector3(3.6, 2.6, 0.1), 0.0, true, "z")
		k.put("gate_iron", sx, 7.0, 0, 0.0, 1.03)
	for i in 10:
		var x := -18.0 + i * 4.0
		k.hang("light_tube", x, h - 0.06, 3.9, 0, 1.6)
		k.hang("light_tube", x, h - 0.06, -0.3, 0, 1.6)
		k.box("lamp_white", Vector3(x, h - 0.05, 3.9), Vector3(1.35, 0.03, 0.09), 0.0, false, "y", "Ceiling")
		k.box("lamp_white", Vector3(x, h - 0.05, -0.3), Vector3(1.35, 0.03, 0.09), 0.0, false, "y", "Ceiling")
		if i % 2 == 0:
			k.light(x + 1.0, h - 0.7, 2.4, "#e4f0ff", 2.0, 9.0)
	k.light(-8, 1.6, -5, "#cfe3ff", 0.8, 8.0)
	k.light(8, 1.6, -5, "#cfe3ff", 0.8, 8.0)
	for x: float in [-10.4, -3.6, 3.4, 10.0]:
		k.put("bench_street", x, 6.1, 180)
	for p: Array in [["trash_can", -7.0, 6.3, 0], ["trash_can_rust", 6.9, 6.3, 40], ["suitcase", 3.0, 5.2, 30], ["trash_bag", -18.8, 6.1, 0], ["trash_bag", -18.3, 6.4, 70], ["sign_wet", -1.2, 3.6, 20], ["box_cardboard", 18.9, 6.0, 10], ["wheelchair", 12.6, 4.6, 200], ["plant_pot_big", -12.2, 6.3, 0]]:
		k.put(p[0], p[1], p[2], p[3])
	k.put("payphone", 0.0, 6.8, 180, 1.05)
	k.put("payphone", 0.6, 6.8, 180, 1.05)
	k.put("extinguisher", 8.0, 6.6, 180)
	k.put("fire_alarm", 8.6, 6.83, 180, 1.45)
	k.put("camera_security", -19.6, 6.5, 120, 3.3)
	k.put("camera_security", 19.6, 6.5, -120, 3.3)
	k.put("wall_clock", 0.0, -6.82, 0, 3.0, 1.8)
	k.put("wall_clock", -3.6, 6.82, 180, 3.0, 1.8)
	k.spot("start", -14.3, 5.4, 0)
	for p: Array in [[-6, 3.6], [2, 0.2], [9, 4], [16.5, 1], [15, 5]]:
		k.spot("enemy", p[0], p[1], 90)
	for p: Array in [[18.4, 5.4], [3.0, 4.4], [-18.4, 0]]:
		k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- a classroom, 10 x 8 m
func place_classroom(k: Object) -> void:
	var h := 3.1
	k.floor_("parquet", -5, -4, 5, 4)
	k.floor_("tiles_floor", -5, 4.0, 5, 6.4)
	k.wall("wall_paint", -5, -4, 5, -4, h, [], 0.2)
	k.wall("wall_paint", -5, 4, 5, 4, h, [[1.0, 2.0, 0, 2.15], [8.0, 9.0, 0, 2.15]], 0.16)
	k.wall("wall_paint", -5, 6.4, 5, 6.4, h, [[4.3, 5.7, 0, 2.3]], 0.2)
	k.wall("wall_paint", -5, -4, -5, 6.4, h, [[0.8, 2.8, 1.0, 2.6], [3.4, 5.4, 1.0, 2.6], [5.9, 7.6, 1.0, 2.6]], 0.2)
	k.wall("wall_paint", 5, -4, 5, 6.4, h, [], 0.2)
	k.ceiling("wall_paint", -5.1, -4.1, 5.1, 6.5, h)
	for z: Array in [[-2.2, 2.0], [0.4, 2.0], [2.75, 1.7]]:
		k.box("glass_clear", Vector3(-5, 1.8, z[0]), Vector3(0.03, 1.6, z[1]), 0.0, false)
		k.box("paint_white", Vector3(-4.95, 0.97, z[0]), Vector3(0.3, 0.05, z[1] + 0.1), 0.0, false)
		for e: float in [-0.5, 0.0, 0.5]:
			k.box("paint_white", Vector3(-5, 1.8, z[0] + e * z[1] * 0.98), Vector3(0.08, 1.6, 0.05), 0.0, false)
	for w: Array in [[0, -3.89, 10, 0, "Z"], [-4.89, 0, 8, 90, "Z"], [4.89, 0, 8, -90, "Z"]]:
		k.box("paint_green", Vector3(w[0], 0.55, w[1]), Vector3(w[2], 1.1, 0.02), w[3], false, "Z")
	# the board
	k.box("paint_black", Vector3(0, 1.75, -3.86), Vector3(4.2, 1.25, 0.04), 0.0, false)
	for y: float in [1.1, 2.4]:
		k.box("planks", Vector3(0, y, -3.85), Vector3(4.34, 0.07, 0.08), 0.0, false)
	k.put("office_desk", 2.6, -2.7, 180)
	k.put("dining_chair", 2.6, -3.4, 0)
	k.put("books", 1.8, -2.7, 160, 0.79)
	k.put("apple", 3.2, -2.6, 0, 0.79)
	for r in 4:
		for c in 4:
			var x := -3.5 + c * 1.9
			var z := -0.9 + r * 1.25
			if r == 3 and c == 3:
				continue
			k.put("school_desk", x + k.rng.randf_range(-0.05, 0.05), z, 180 + k.rng.randf_range(-5, 5))
			k.put("school_chair", x + k.rng.randf_range(-0.08, 0.08), z + 0.62, 180 + k.rng.randf_range(-14, 14))
	k.put("bookshelf", 4.55, 1.4, -90)
	k.put("books", 4.55, 1.2, -90, 0.73)
	k.put("books", 4.55, 1.75, -90, 1.09)
	k.put("wall_clock", 4.0, -3.88, 0, 2.6)
	k.put("plant_pot_big", -4.5, -3.4, 0)
	k.put("trash_can", 4.5, 3.3, 0, 0.0, 0.7)
	k.put("chalkboard", -3.9, -3.2, 30)
	k.put("extinguisher", 4.75, 5.4, -90)
	k.put("picture_wide", 0, 6.28, 180, 1.6)
	k.put("bench_wood", -2.8, 6.0, 180)
	for x: float in [-2.5, 2.5]:
		for z: float in [-1.8, 1.6]:
			k.hang("light_tube", x, h - 0.08, z, 0, 1.6)
			k.box("lamp_white", Vector3(x, h - 0.07, z), Vector3(1.35, 0.03, 0.09), 0.0, false, "y", "Ceiling")
		k.light(x, h - 0.6, 0, "#f2f6ff", 1.6, 7.0)
	k.light(0, h - 0.6, 5.2, "#fff0d6", 1.0, 5.5)
	k.spot("start", 2.6, 5.2, 90)
	for p: Array in [[-2.5, -2.3], [3.9, 5.0], [0.6, 5.0]]:
		k.spot("enemy", p[0], p[1])
	for p: Array in [[2.6, -1.8], [4.2, 0.4]]:
		k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- an old harbour, 60 x 44 m
func place_harbour(k: Object) -> void:
	k.box("water", Vector3(0, -1.65, -16), Vector3(90, 0.1, 40), 0.0, false, "Y")
	k.box("sand", Vector3(0, -3.2, -16), Vector3(90, 0.2, 40))
	k.box("cobble", Vector3(0, -1.6, 13), Vector3(60, 3.2, 18))
	k.box("concrete_worn", Vector3(0, -0.02, 4.15), Vector3(60, 0.34, 0.5))
	for i in 5:
		k.put("pier", -14, 2.4 - i * 3.36, 0, -3.72)
	for i in 3:
		k.put("pier", 15, 2.4 - i * 3.36, 0, -3.72)
	k.solid(Vector3(-14, -0.2, -4.35), Vector3(1.9, 0.12, 16.8))
	k.solid(Vector3(15, -0.2, -0.95), Vector3(1.9, 0.12, 10.0))
	k.put("ship_large", 0.5, -9.5, 90, -4.0)
	k.put("ship_medium", 27, -8.5, 80, -3.6)
	var x := -27.5
	for b: Array in [["apart_ochre", 9], ["apart_blue", 6], ["apart_white", 15], ["apart_ochre", 9], ["apart_brick", 12]]:
		k.put(b[0], x + b[1] * 0.5, 22.4, 180)
		x += b[1] + 0.6
	k.box("cobble", Vector3(0, -0.2, 22), Vector3(60, 0.36, 14))
	for i in 9:
		k.put("barrel_wood", -20.4 + (i % 3) * 0.82, 6.2 + (i / 3) * 0.8, i * 40.0)
	for i in 4:
		k.put("barrel_wood", -19.9 + (i % 2) * 0.82, 6.6 + (i / 2) * 0.8, i * 70.0, 0.92)
	for i in 8:
		k.put("crate_long", 6.0 + (i % 3) * 1.05, 6.4 + ((i / 3) % 2) * 0.6, k.rng.randf_range(-5, 5), (i / 6) * 0.36)
	for p: Array in [["crate_open", 9.6, 7.4, 30], ["cannon", -6.0, 5.6, 180], ["cannon", -2.6, 5.6, 180], ["cannon", 20.5, 5.8, 175], ["chest", 11.4, 6.5, 150], ["barrel_broken", -17.2, 8.4, 20], ["bench_wood", 1.8, 17.6, 180], ["ladder", -23.0, 14.6, 40], ["basket_deep", 5.2, 7.6, 0], ["hand_truck", 13.6, 8.6, 120], ["brass_vase", 10.6, 7.6, 0]]:
		k.put(p[0], p[1], p[2], p[3])
	k.cloth("cloth_cream", Vector3(-20, 2.9, 10.8), 5.0, 3.0, 0.3, 0.4, 180)
	for e: Array in [[-22.4, 9.4], [-17.6, 9.4], [-22.4, 12.2], [-17.6, 12.2]]:
		k.box("planks", Vector3(e[0], 1.35, e[1]), Vector3(0.12, 2.8, 0.12))
	k.box("planks", Vector3(-20, 0.75, 10.6), Vector3(3.6, 0.08, 1.2))
	k.box("planks", Vector3(-20, 0.36, 10.08), Vector3(3.5, 0.72, 0.05))
	k.box("planks", Vector3(-20, 0.36, 11.12), Vector3(3.5, 0.72, 0.05))
	k.heap("sweet_potato", 34, Vector3(-21, 0.86, 10.6), 0.42, 0.4, 0.5)
	k.heap("onion", 34, Vector3(-19.8, 0.86, 10.6), 0.42, 0.4, 0.5)
	k.put("basket", -21, 10.6, 80, 0.79, 1.5)
	k.put("basket", -19.8, 10.6, 100, 0.79, 1.5)
	k.put("jug", -18.9, 10.5, 0, 0.79)
	for i in 5:
		k.put("street_lamp", -24 + i * 12, 15.4, 0, 0.0)
		k.light(-24 + i * 12, 3.6, 15.4, "#ffcf8a", 1.6, 10.0)
	k.put("lantern_wood", -14.8, -0.4, 0, 0.08)
	k.light(-14.8, 0.7, -0.4, "#ffb35c", 1.2, 5.0)
	k.spot("start", -26, 11, 270)
	for p: Array in [[-14, -6], [-4, 9], [8, 11], [20, 9], [15, -2]]:
		k.spot("enemy", p[0], p[1], -90)
	for p: Array in [[11.4, 7.6], [-14, -11], [-22.5, 7]]:
		k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- an old fort, 44 x 44 m
func place_fort(k: Object) -> void:
	k.floor_("dirt", -26, -26, 26, 26)
	k.box("cobble", Vector3(0, 0.01, 0), Vector3(12, 0.03, 12), 0.0, false, "Y")
	k.box("gravel", Vector3(0, 0.012, 14), Vector3(3.6, 0.03, 18), 0.0, false, "Y")
	for c: Array in [[-20, -20], [20, -20], [-20, 20], [20, 20]]:
		k.put("fort_tower", c[0], c[1], 0, 0, 0.62)
	for t: float in [-1.0, 1.0]:
		# two pieces of wall on each side, front side keeps a gate in the middle
		for e: float in [-7.4, 7.4]:
			k.put("fort_wall" if e < 0 else "fort_wall_broken", t * 20, e, 0 if t < 0 else 180)
			if t < 0:
				k.put("fort_wall", e, -20, -90)
	k.put("fort_wall_thin", -9.6, 20, 90)
	k.put("fort_wall_thin", 9.6, 20, 90)
	k.put("fort_gate", 0, 20, 90)
	k.put("fort_stairs", -16.0, 5.4, 0)
	k.put("fort_walkway", 7.4, -16.6, -90)
	k.put("fort_walkway", -7.4, -16.6, -90)
	k.put("fire_pit", 0, 1.0, 0)
	k.light(0, 0.7, 1.0, "#ff9a45", 2.2, 8.0)
	for p: Array in [["cannon", 14.6, 6.0, -90], ["cannon", 14.6, 0.0, -90], ["cannon", 14.6, -6.0, -90], ["barrel_wood", 11.6, 12.4, 0], ["barrel_wood", 12.4, 12.9, 50], ["barrel_wood", 11.8, 13.3, 90], ["crate_long", 8.4, 13.2, 10], ["crate_long", 8.5, 13.25, 4], ["crate_open", 6.8, 13.4, 70], ["bench_wood", -2.6, 2.4, 60], ["bench_wood", 2.6, 2.6, -60], ["statue", 0, -7.4, 0], ["chest", -13.2, -13.4, 40], ["ladder", 15.4, 11.2, -90], ["spinning_wheel", -10.4, -13.0, 20], ["barrel_broken", -8.8, 13.0, 0]]:
		k.put(p[0], p[1], p[2], p[3])
	k.box("cobble", Vector3(0, 0.2, -7.4), Vector3(2.4, 0.5, 2.4))
	# a tent and a rack with arms
	for e: Array in [[-13.0, 9.0], [-9.0, 9.0], [-13.0, 12.4], [-9.0, 12.4]]:
		k.box("planks", Vector3(e[0], 1.25, e[1]), Vector3(0.1, 2.5, 0.1))
	k.cloth("cloth_red", Vector3(-11, 2.55, 10.7), 4.6, 4.0, 0.25, 0.0)
	k.box("planks", Vector3(-11, 0.7, 11.2), Vector3(2.4, 0.07, 0.9))
	k.put("sword", -11.6, 11.2, 0, 0.75)
	for p: Array in [["shield", -9.4, 9.4, 40], ["mace", -10.6, 11.2, 80], ["war_hammer", -11.1, 11.3, 100], ["jug", -10.1, 11.1, 0]]:
		k.put(p[0], p[1], p[2], p[3], 0.0 if p[0] == "shield" else 0.74)
	for l: Array in [[-3.2, 18.4], [3.2, 18.4], [-14.5, -9], [14.5, -9]]:
		k.box("planks", Vector3(l[0], 1.0, l[1]), Vector3(0.1, 2.0, 0.1))
		k.put("lantern_wood", l[0], l[1], 0, 2.0)
		k.light(l[0], 2.25, l[1], "#ffae5a", 1.4, 7.0)
	k.spot("start", 0, 23.5, 0)
	for p: Array in [[-6, -2], [6, -4], [0, -12], [12, 9], [-12, 4]]:
		k.spot("enemy", p[0], p[1], 180)
	for p: Array in [[-13.2, -12], [9.6, 11.8], [0, -9.8]]:
		k.spot("item", p[0], p[1])
