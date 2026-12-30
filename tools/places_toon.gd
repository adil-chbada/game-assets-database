extends RefCounted
## The cartoon places, built from the kits.
const LIST := ["place_town", "place_dungeon", "place_race", "place_platformer", "place_village", "place_station", "place_farm", "place_pirates", "place_siege", "place_graveyard", "place_park", "place_arcade", "place_shop", "place_defence", "place_snow"]

const N := 0.0

# ---------------------------------------------------------------- a town of 7 streets, 104 x 72 m
func place_town(k: Object) -> void:
	k.floor_("toon_grass", -64, -48, 64, 48, -0.04)
	k.grid("city_roads", 8.0, [
		"1-c-v-c-v-c-2",
		"|...|...|...|",
		"|...|...|...|",
		">-c-+-c-+-c-<",
		"|...|...|...|",
		"|...|...|...|",
		"3-c-^-c-^-c-4"], {"-": ["road_straight", 0], "|": ["road_straight", 90], "c": ["road_crossing", 0], "+": ["road_crossroad_path", 0],
		"1": ["road_bend", 90], "2": ["road_bend", 0], "3": ["road_bend", 180], "4": ["road_bend", 270],
		"v": ["road_intersection_path", 0], "^": ["road_intersection_path", 180], ">": ["road_intersection_path", 90], "<": ["road_intersection_path", 270]})
	# the middle of the town
	k.floor_("toon_pave", -12, -20, 12, -4, 0.02)
	k.part("city_commercial", "building_skyscraper_a", -5.8, -12)
	k.part("city_commercial", "building_l", 6, -12.2)
	k.floor_("toon_pave", 20, -20, 44, -4, 0.02)
	k.part("city_commercial", "building_n", 34, -12.4)
	k.part("city_commercial", "building_f", 23.8, -8.6)
	k.part("city_commercial", "building_c", 23.8, -15.6, 180)
	k.floor_("toon_pave", -44, -20, -20, -4, 0.02)
	k.part("city_commercial", "building_j", -35, -9.6)
	k.part("city_commercial", "building_i", -26, -14.6, 180)
	k.part("city_commercial", "building_a", -39, -16.0, 180)
	# houses in the front
	var h := ["a", "e", "j", "i", "o", "h", "q", "k", "p"]
	for i in 3:
		var cx := -32.0 + i * 32.0
		if i == 1: continue
		k.part("city_suburban", "building_type_" + h[i * 2], cx - 6, 15.8)
		k.part("city_suburban", "building_type_" + h[i * 2 + 1], cx + 6, 8.0, 180)
		k.part("city_suburban", "building_type_" + h[i + 5], cx - 6.2, 7.9, 180)
		k.part("city_suburban", "tree_large", cx + 5.0, 17.4)
		k.part("city_suburban", "tree_small", cx + 8.4, 16.0)
		k.part("city_suburban", "path_long", cx - 6, 19.4, 0, 0.0)
	# the park
	for t: Array in [[-9, 6], [9, 6.4], [-9.4, 17.4], [9.6, 17], [-4, 16.8], [5.2, 7]]:
		k.part("nature", ["tree_default", "tree_oak", "tree_fat", "tree_detailed"][k.rng.randi() % 4], t[0], t[1], k.rng.randf() * 360)
	k.part("fantasy_town", "fountain_round", 0, 12, 0, 0, 0.9)
	for a in 4:
		var d := Vector2.from_angle(a * PI / 2.0 + PI / 4.0) * 6.0
		k.part("coaster", "bench", d.x, 12 + d.y, -rad_to_deg(d.angle()) - 90.0)
	k.strew("nature", ["flower_redb", "flower_yellowb", "flower_purplea", "grass_large", "plant_bush"], 26, -11, 5, 11, 19, [[0, 12, 4.4]], 0.6, 0.9)
	# street things, and cars on the right side of the road
	for i in 7:
		var x := -40.0 + i * 13.3
		k.part("city_roads", "light_square", x, -3.1 - 0.4, 90)
		k.part("city_roads", "light_square", x + 5, 3.5, 270)
	for c: Array in [["sedan", -34, 1.35, 90], ["taxi", -6, -1.35, 270], ["van", 9, 1.35, 90], ["police", 27, -1.35, 270], ["suv", 38, 1.35, 90], ["delivery", -20, 22.65, 270], ["ambulance", 12, 25.35, 90], ["firetruck", 30, -25.35, 270], ["hatchback_sports", -30, -22.6, 90], ["truck", 17.35, -11, 0], ["garbage_truck", -14.65, 11, 180]]:
		k.part("cars", c[0], c[1], c[2], c[3])
	for s: Array in [["road_sign_stop", -19.5, 4.4, 180], ["road_sign_street", 19.8, 3.8, 0], ["traffic_light", -12.0, 4.0, 90], ["traffic_light", 12.0, -4.0, 270], ["dumpster", -20.8, -19.0, 90], ["construction_cone", 33, 2.9, 0], ["construction_cone", 35, 3.0, 0], ["construction_barrier", 34, 3.1, 0]]:
		k.part("city_roads", s[0], s[1], s[2], s[3])
	k.strew("nature", ["tree_default", "tree_oak", "tree_fat", "tree_detailed", "tree_pinerounda"], 60, -62, -46, 62, 46, [[-53, -29, 53, 29]])
	k.spot("start", -2, 5.6, 0)
	for p: Array in [[-24, -26], [16, -18], [24, 25.5], [-16, 6], [46, 0]]:
		k.spot("enemy", p[0], p[1])
	for p: Array in [[0, -4.6], [-40, 0.5], [42, 18], [8, 14]]:
		k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- a dungeon
func place_dungeon(k: Object) -> void:
	k.part("dungeon", "room_large", 0, 0)
	for r: Array in [[-12, 0, 0], [-16, 0, 0], [12, 0, 0], [0, -12, 90], [0, 12, 90], [0, 16, 90]]:
		k.part("dungeon", "corridor", r[0], r[1], r[2])
	k.part("dungeon", "room_small", -24, 0)
	k.part("dungeon", "room_wide", 0, -20)
	k.part("dungeon", "corridor_corner", 16, 0, 90)
	k.part("dungeon", "corridor", 16, 4, 90)
	k.part("dungeon", "corridor", 16, 8, 90)
	k.part("dungeon", "room_small", 16, 16)
	k.part("dungeon", "corridor_end", 0, 20, 90)
	k.part("dungeon", "gate", -10, 0, 90)
	k.part("dungeon", "gate", 10, 0, 90)
	k.part("dungeon", "gate", 0, -14, 0)
	k.door(k.part("dungeon", "gate_door_window", 10, 0, 90, 0, 0.985))
	k.door(k.part("dungeon", "gate_metal_bars", 0, -14, 0, 0, 0.985))
	k.part("dungeon", "gate", 0, 10, 0)
	# rooms close the ways that lead nowhere
	for c: Array in [[-24, -6, 0], [-24, 6, 180], [-30, 0, 90], [16, 22, 180], [22, 16, 270], [10, 16, 90], [0, -26, 0], [-10, -20, 90], [10, -20, 270]]:
		k.part("dungeon", "template_wall", c[0], c[1], c[2])
	for t: Array in [[-5, -8.6, 0], [5, -8.6, 0], [-5, 8.6, 180], [5, 8.6, 180], [-26, -4.6, 0], [18, 20.4, 180], [-5, -24.6, 0], [5, -24.6, 0]]:
		k.part("fantasy_props", "torch_metal", t[0], t[1], t[2] + 0.0, 1.7)
		k.light(t[0], 2.5, t[1] + (0.6 if t[2] == 0 else -0.6), "#ffa552", 2.2, 9.0)
	for p: Array in [["chest_wood", 0, -23.4, 0], ["barrel", -28, 3.2, 0], ["barrel", -27.2, 3.9, 40], ["barrel_apples", -28.2, 2.2, 0], ["crate_wooden", -20.6, -3.4, 20], ["crate_metal", -20.8, -2.0, 0], ["table_large", 0.0, -19.2, 0], ["chair_1", -0.8, -18.2, 180], ["chair_1", 0.9, -20.3, 0], ["bookcase_2", 6.6, -24.2, 0], ["cauldron", 16, 17.0, 0], ["weaponstand", 12.2, 13.0, 90], ["shelf_small_bottles", 19.6, 18.0, 270], ["cage_small", 19.0, 13.4, 0], ["dummy", 6.4, 6.0, 200], ["dummy", -6.4, 6.2, 160], ["candlestick_stand", -3.4, -21.6, 0], ["candlestick_stand", 3.4, -21.6, 0], ["bench", -7.0, 0.0, 90], ["vase_4", 7.2, -6.0, 0], ["vase_rubble_medium", -6.6, -6.6, 0], ["bucket_wooden_1", -21, 3.6, 0]]:
		k.part("fantasy_props", p[0], p[1], p[2], p[3])
	k.part("fantasy_props", "candlestick_triple", 0.2, -19.2, 0, 0.82)
	k.part("fantasy_props", "scroll_1", -0.9, -19.1, 40, 0.82)
	k.part("fantasy_props", "key_gold", 0.9, -19.0, 0, 0.84)
	for c: Array in [[-24, 0, "#8fb4ff"], [16, 16, "#7dffa0"], [0, 0, "#ffd9a0"], [0, -20, "#ffc890"]]:
		k.light(c[0], 3.4, c[1], c[2], 1.2, 13.0)
	k.spot("start", 0, 18.6, 0)
	for p: Array in [[-24, 1], [5, -3], [-5, -3], [16, 14], [-5, -20], [5, -21]]:
		k.spot("enemy", p[0], p[1])
	for p: Array in [[0, -22], [-26, -2], [18, 18.4]]:
		k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- a race track
class Turtle:
	var k: Object
	var p := Vector3.ZERO
	var a := 0.0 # degrees, 0 goes to +x
	var way := []
	func d() -> Vector3: return Basis(Vector3.UP, deg_to_rad(a)) * Vector3.RIGHT
	func go(piece: String, long: float) -> void:
		var c := p + d() * long * 0.5
		k.part("racing", piece, c.x, c.z, a + 90.0)
		p += d() * long
		way.append(p)
	func turn(left: bool, piece: String, size: float) -> void:
		var side := Basis(Vector3.UP, deg_to_rad(90.0 if left else -90.0)) * d()
		var c := p + d() * size * 0.5 + side * (size * 0.5 - 4.0)
		k.part("racing", piece, c.x, c.z, a if left else a + 90.0)
		way.append(c + (d() - side) * 0.0)
		p = c + side * size * 0.5 + d() * (size * 0.5 - 4.0)
		a += 90.0 if left else -90.0
		way.append(p)

func place_race(k: Object) -> void:
	k.floor_("toon_grass", -100, -76, 84, 40, -0.05)
	var t := Turtle.new()
	t.k = k
	t.p = Vector3(-48, 0, 24)
	for s in ["roadstraightlong", "roadstartpositions", "roadstart", "roadstraightlong", "roadstraightlong"]: t.go(s, 16.0)
	t.turn(true, "roadcornerlarge", 16.0)
	t.go("roadstraightlong", 16.0)
	t.turn(true, "roadcornerlarge", 16.0)
	t.go("roadstraightlong", 16.0)
	t.turn(false, "roadcornerlarge", 16.0)
	t.go("roadstraightlong", 16.0)
	t.turn(true, "roadcornerlarge", 16.0)
	for i in 3: t.go("roadstraightlong" if i != 1 else "roadbump", 16.0)
	t.turn(true, "roadcornerlarge", 16.0)
	print("  race ends at ", t.p, " turned ", t.a)
	# down the last side until the first straight is met
	while t.p.z < 24.0 - 12.0 - 15.9: t.go("roadstraightlong", 16.0)
	while t.p.z < 24.0 - 12.0 - 0.1: t.go("roadstraight", 8.0)
	t.turn(true, "roadcornerlarge", 16.0)
	print("  race ends at ", t.p, " turned ", t.a)
	while t.p.x < -48.1: t.go("roadstraight", 8.0)
	for i in 5: k.part("racing", "grandstandcovered" if i in [1, 3] else "grandstand", -32 + i * 9.0, 35.0, 0)
	for i in 5: k.part("racing", ["pitsoffice", "pitsgarage", "pitsgarage", "pitsgarage", "tent"][i], -34 + i * 9.0, 11.6, 0) if i != 0 else k.part("racing", "tentclosed", -34, 11.6)
	for i in 14: k.part("racing", "barrierwall", -46 + i * 8.0, 29.2)
	for i in 10: k.part("racing", ["flagred", "flaggreen", "flagcheckers"][i % 3], -44 + i * 9.0, 30.4)
	for b: Array in [[-12, 30.8, 180], [44, 14, 270], [10, -20, 0]]: k.part("racing", "billboard", b[0], b[1], b[2])
	k.part("racing", "overheadroundcolored", 8, 24, 90)
	k.part("racing", "radarequipment", 26, 10)
	for c: Array in [["race", -26, 22], ["kart_oobi", -22, 26], ["race_future", -18, 22], ["kart_oopi", -14, 26]]: k.part("cars", c[0], c[1], c[2], 90, 0.06)
	for l in 6: k.part("racing", "lightcolored", -40 + l * 16, 18.6, 180)
	var keep := [[-60, 6, 50, 44]]
	for w: Vector3 in t.way: keep.append([w.x, w.z, 13.0])
	k.strew("nature", ["tree_default", "tree_oak", "tree_fat", "tree_cone", "tree_pinerounda", "tree_detailed"], 70, -96, -72, 80, 38, keep, 0.9, 1.4)
	k.strew("nature", ["rock_largea", "rock_smalla", "plant_bush", "plant_bushlarge"], 30, -96, -72, 80, 38, keep)
	k.spot("start", -34, 26, 270)
	for i in range(0, t.way.size(), 3): k.spot("way", t.way[i].x, t.way[i].z)
	for p: Array in [[-6, 22], [-2, 26]]: k.spot("enemy", p[0], p[1], 90)

# ---------------------------------------------------------------- a level to jump through, 60 m long
func place_platformer(k: Object) -> void:
	var b := func(p: String, x: float, z: float, y: float, turn := 0.0) -> void: k.part("platformer", p, x, z, turn, y - 1.0)
	for i in 4:
		for j in 3: b.call("block_grass_overhang_large" if j == 2 else "block_grass_large", -28 + i * 2, -2 + j * 2, 0)
	for i in 3: b.call("block_grass_large", -18 + i * 3.4, 0, 0.0 + i * 0.6)
	for i in 3:
		for j in 2: b.call("block_grass_overhang_large", -7 + i * 2, -1 + j * 2, 1.8)
	b.call("block_moving_blue", 0.6, 0, 2.4)
	b.call("block_moving_blue", 3.2, 0, 3.0)
	for i in 4:
		for j in 2: b.call("block_snow_large", 6 + i * 2, -1 + j * 2, 3.4)
	for i in 5: b.call("block_snow", 14.6 + i * 1.7, sin(i * 1.3) * 1.6, 3.8 + i * 0.5)
	for i in 5:
		for j in 4: b.call("block_grass_large", 24 + i * 2, -3 + j * 2, 6.4)
	for i in 3:
		for j in 3: b.call("block_grass_large", 26 + i * 2, -9 + j * 2, 7.4)
	k.part("platformer", "ladder", 26, -4.0, 0, 6.4)
	for c in 18:
		var x := -17.5 + c * 1.05
		k.part("platformer", "coin_gold", x, sin(c * 0.7) * 0.6, 90, 1.0 + maxf(0.0, (x + 18.0) * 0.16) + absf(sin(c * 0.9)) * 0.6)
	for c in 6: k.part("platformer", "coin_silver", 14.6 + c * 1.7, sin(c * 1.3) * 1.6, 90, 4.4 + c * 0.5)
	for p: Array in [["tree", -27.6, -2.4, 0, 0], ["tree_pine", -24.5, -2.6, 0, 0], ["sign", -21.8, -1.2, 270, 0], ["flowers", -26, 1.6, 0, 0], ["grass", -23.4, 0.8, 0, 0], ["rocks", -28.4, 1.8, 0, 0], ["fence_straight", -27.4, -2.9, 0, 0], ["trap_spikes_large", -5, 0.4, 0, 1.8], ["spring", -2.8, -0.8, 0, 1.8], ["crate", -6.8, -1.2, 10, 1.8], ["crate", -6.2, -1.3, -8, 1.8], ["crate", -6.5, -1.25, 0, 2.3], ["tree_pine_snow", 7, -1.4, 0, 3.4], ["tree_snow", 12.0, 1.2, 0, 3.4], ["saw", 9.4, 0.1, 90, 3.4], ["heart", 10.8, -0.8, 90, 3.9], ["flag", 31, 0, 0, 6.4], ["chest", 28, -8, 0, 7.4], ["key", 30, -5.4, 0, 7.8], ["door_rotate_large", 28, -4.0, 0, 6.4], ["star", 28, -6.6, 90, 8.0], ["tree", 25.0, 2.6, 0, 6.4], ["tree", 32, -2.8, 0, 6.4], ["mushrooms", 26, 2.6, 0, 6.4], ["barrel", 24.2, -2.6, 0, 6.4], ["bomb", 27.4, 1.6, 0, 6.4], ["pipe", 31.8, 2.4, 0, 6.4], ["lever", 24.8, -1.0, 90, 6.4], ["character_oozi", 29.4, 1.0, 270, 6.4], ["character_oobi", 6.6, 0.8, 270, 3.4]]:
		k.part("platformer", p[0], p[1], p[2], p[3], p[4])
	# clouds of islands around, only for the eye
	for i in 12:
		var a := i * TAU / 12.0
		k.part("platformer", ["block_grass_large_tall", "block_grass_hexagon", "block_snow_large"][i % 3], cos(a) * 34.0, sin(a) * 19.0 - 2.0, i * 40.0, -3.5 + sin(i * 2.1) * 3.0, 1.6)
	k.spot("start", -27, 0, 270)
	for p: Array in [[8, 1.0, 3.4], [28, -1.6, 6.4]]: k.spot("enemy", p[0], p[1], 270, p[2])
	for p: Array in [[-5, 0.6, 1.8], [28, -8, 7.4]]: k.spot("item", p[0], p[1], 0, p[2])

# ---------------------------------------------------------------- houses of an old village
func _house(k: Object, x: float, z: float, turn: float, w: int, d: int, floors: int, stone: bool) -> void:
	var b := Basis(Vector3.UP, deg_to_rad(turn))
	var put := func(p: String, px: float, pz: float, t: float, y: float) -> void:
		var q := b * Vector3(px, 0, pz)
		k.part("village", p, x + q.x, z + q.z, turn + t, y)
	var hw := w * 1.0
	var hd := d * 1.0
	for f in floors:
		var y := f * 3.0
		var kind := "wall_unevenbrick_" if (stone and f == 0) else "wall_plaster_"
		for side in 4:
			var n := w if side % 2 == 0 else d
			for i in n:
				var o := (i - (n - 1) * 0.5) * 2.0
				var at: Array = [[o, hd, 0], [hw, -o, 90], [-o, -hd, 180], [-hw, o, 270]][side]
				var p := "straight"
				if side == 0 and f == 0 and i == n / 2: p = "door_flat"
				elif (i + side + f) % 2 == 0: p = "window_wide_flat"
				put.call(kind + p, at[0], at[1], at[2], y)
				if p == "window_wide_flat":
					put.call("window_wide_flat1", at[0], at[1], at[2], y)
					if f > 0: put.call("windowshutters_wide_flat_open", at[0], at[1], at[2], y)
				elif p == "door_flat":
					put.call("doorframe_flat_wooddark", at[0], at[1], at[2], y)
					put.call("door_1_flat", at[0] - 0.51, at[1], at[2], y)
		for c: Array in [[hw, hd, 0], [hw, -hd, 90], [-hw, -hd, 180], [-hw, hd, 270]]:
			put.call("corner_exterior_wood" if not (stone and f == 0) else "corner_exterior_brick", c[0], c[1], c[2], y)
		for i in w:
			for j in d:
				put.call("floor_wooddark", (i - (w - 1) * 0.5) * 2.0, (j - (d - 1) * 0.5) * 2.0, 0, y + 0.02)
	var y := floors * 3.0
	put.call("roof_roundtiles_%dx%d" % [w * 2, d * 2], 0, 0, 0, y)
	for s: float in [1.0, -1.0]:
		put.call("roof_front_brick%d" % (w * 2), 0, s * hd, 0 if s > 0 else 180, y)
	put.call("prop_chimney", hw * 0.45, -hd * 0.4, 0, y + 1.6)

func place_village(k: Object) -> void:
	k.floor_("toon_grass", -44, -40, 44, 40, -0.05)
	for i in 7:
		for j in 7: k.part("village", "floor_unevenbrick", (i - 3) * 2.0, (j - 3) * 2.0, (i * j) % 4 * 90, 0.01)
	for i in 16: k.part("village", "floor_unevenbrick", -23.0 + i * 2.0 if i < 8 else 9.0 + (i - 8) * 2.0, 0, 0, 0.01)
	for i in 10: k.part("village", "floor_unevenbrick", 0, 8.0 + i * 2.0, 0, 0.01)
	_house(k, 0, -13.5, 0, 4, 5, 2, true)
	_house(k, -13.5, -9.5, 30, 3, 4, 2, false)
	_house(k, 13.5, -9.5, -30, 3, 4, 2, true)
	_house(k, -14.5, 9.0, 90, 3, 3, 1, true)
	_house(k, 14.5, 9.0, -90, 3, 4, 2, false)
	k.part("fantasy_town", "fountain_round", 0, 0, 0, 0.0, 0.7)
	for s: Array in [[-5.4, -5.0, 30], [5.4, -5.2, -30], [-5.8, 5.6, 150]]:
		k.part("fantasy_props", "stall_empty", s[0], s[1], s[2])
	k.part("fantasy_props", "stall_cart_empty", 6.0, 5.4, 200)
	for p: Array in [["farmcrate_apple", -5.6, -5.0, 30, 0.98], ["farmcrate_carrot", -4.8, -5.4, 30, 0.98], ["barrel", -7.4, -4.6, 0, 0], ["barrel_apples", 7.4, -4.8, 0, 0], ["crate_wooden", 8.2, -3.9, 20, 0], ["bench", -7.2, 0, 90, 0], ["bench", 7.2, 0.0, 90, 0], ["anvil_log", 9.4, 12.6, 0, 0], ["whetstone", 9.2, 15.0, 40, 0], ["workbench", -9.4, 13.6, 90, 0], ["bucket_wooden_1", -1.8, 2.8, 0, 0], ["bag", 8.0, -5.6, 0, 0], ["dummy", -9.2, 16.4, 140, 0], ["bag", 7.4, -6.2, 70, 0]]:
		k.part("fantasy_props", p[0], p[1], p[2], p[3], p[4])
	k.part("village", "prop_wagon", 4.4, 14.0, 20)
	for i in 14: k.part("village", "prop_woodenfence_single", -26 + i * 4.0, 27.5, 0) if absf(-26 + i * 4.0) > 3.0 else null
	for v: Array in [["prop_vine1", 3.2, -8.3, 0, 0.4], ["prop_vine5", -2.6, -8.3, 0, 3.4]]: k.part("village", v[0], v[1], v[2], v[3], v[4])
	for l: Array in [[-3.4, -7.6], [3.4, 7.6], [-3.4, 16], [3.4, 24]]:
		k.part("fantasy_town", "lantern", l[0], l[1], 0, 0, 0.62)
		k.light(l[0], 2.6, l[1], "#ffbf73", 1.4, 8.0)
	k.strew("nature", ["tree_default", "tree_oak", "tree_fat", "tree_detailed", "tree_pinerounda", "tree_pinedefaulta"], 46, -42, -38, 42, 38, [[-22, -22, 22, 28]])
	k.strew("nature", ["grass_large", "grass", "flower_yellowa", "flower_purpleb", "plant_bush", "rock_smalla"], 70, -40, -36, 40, 36, [[-8, -8, 8, 8], [-1.5, 6, 1.5, 28], [0, -13.5, 7.5], [-13.5, -9.5, 6], [13.5, -9.5, 6], [-14.5, 9, 6], [14.5, 9, 6], [-24, -1.2, 24, 1.2]], 0.4, 0.7)
	k.spot("start", 0, 25, 0)
	for p: Array in [[-4, 0], [4, 2], [-10, 0], [10, 1]]: k.spot("enemy", p[0], p[1])
	for p: Array in [[8, 14], [-8, 14], [0, -7.6]]: k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- inside a space station
func place_station(k: Object) -> void:
	var c := 3.2
	var y := 0.0
	var room := func(x0: int, z0: int, w: int, d: int, doors: Array, windows: Array) -> void:
		for i in w:
			for j in d: k.part("space_station", "floor_panel" if (i + j) % 3 == 0 else ("floor_detail" if (i * j) % 5 == 4 else "floor"), (x0 + i) * c, (z0 + j) * c, 0, -0.96)
		for side in 4:
			var n := w if side % 2 == 0 else d
			for i in n:
				var gx := x0 + i if side % 2 == 0 else (x0 + w - 1 if side == 1 else x0)
				var gz := z0 + i if side % 2 == 1 else (z0 if side == 0 else z0 + d - 1)
				var o: Vector2 = [Vector2(0, -0.5), Vector2(0.5, 0), Vector2(0, 0.5), Vector2(-0.5, 0)][side]
				var key := [gx, gz, side]
				var p := "wall"
				if key in doors: p = "wall_door"
				elif key in windows: p = "wall_window"
				elif i == n / 2 and n > 2: p = "wall_banner"
				k.part("space_station", p, (gx + o.x) * c, (gz + o.y) * c, [0, 270, 180, 90][side])
	room.call(-2, -2, 5, 4, [[0, 1, 2], [2, -1, 1], [-2, 0, 3]], [[-1, -2, 0], [0, -2, 0], [1, -2, 0]])
	room.call(-1, 3, 3, 4, [[0, 3, 0], [0, 6, 2]], [[-1, 4, 3], [1, 4, 1]])
	room.call(4, -2, 4, 3, [[4, -1, 3]], [[7, -1, 1], [5, -2, 0], [6, -2, 0]])
	room.call(-7, -1, 4, 3, [[-4, 0, 1]], [[-7, 0, 3], [-6, 1, 2]])
	for g: Array in [[0, 2, 0], [3, -1, 90], [-3, 0, 90]]:
		k.part("space_station", "floor", g[0] * c, g[1] * c, 0, -0.96)
		for s: float in [-1.0, 1.0]:
			var o := Basis(Vector3.UP, deg_to_rad(g[2])) * Vector3(s * 0.5 * c, 0, 0)
			k.part("space_station", "wall", g[0] * c + o.x, g[1] * c + o.z, g[2] + 90)
	for d: Array in [[0, 1.5, 0], [0, 2.5, 0], [2.5, -1, 90], [-2.5, 0, 90]]:
		k.door(k.part("space_station", "door_single_closed", d[0] * c, d[1] * c, d[2]), "rise", 2.2)
	for p: Array in [["computer_wide", -0.1, -1.75, 0], ["computer_screen", 1.2, -1.75, 0], ["computer_system", -1.4, -1.7, 0], ["chair_armrest", -0.1, -1.3, 180], ["chair_armrest", 1.2, -1.3, 180], ["table_display_planet", 0, 0, 0], ["display_wall_wide", -1, 1.36, 180], ["bed_single", 5, 0.1, 0], ["bed_single", 6, 0.1, 0], ["bed_double", 7.0, -1.5, 0], ["table", 4.9, -1.5, 90], ["chair_cushion", 4.4, -1.5, 90], ["container_tall", -6.9, -1.0, 0], ["container", -6.2, -1.0, 0], ["container_wide", -5.4, -1.0, 0], ["container_flat", -6.8, 1.0, 0], ["container_flat_open", -4.4, 1.0, 0], ["table_large", -0.0, 4.4, 90], ["chair", -0.6, 4.1, 90], ["chair", -0.6, 4.8, 90], ["chair", 0.6, 4.1, 270], ["chair", 0.6, 4.8, 270]]:
		k.part("space_station", p[0], p[1] * c, p[2] * c, p[3])
	for p: Array in [["prop_healthpack_tube", 0.6, 5.9], ["prop_ammo", -0.9, 5.9], ["prop_crate_tarp", -6.1, 0.9], ["prop_barrel1", -5.4, 0.9], ["prop_locker", 1.1, 6.1]]: k.part("scifi_things", p[0], p[1] * c, p[2] * c)
	for l: Array in [[-0.5, -0.5, "#bfe0ff"], [1.2, -0.5, "#bfe0ff"], [0, 4.5, "#fff0d2"], [5.5, -1, "#ffd8b0"], [-5.5, 0, "#a8ffd8"], [0, 2, "#ff9a7a"]]:
		k.light(l[0] * c, 2.9, l[1] * c, l[2], 1.6, 9.0)
	k.spot("start", 0.75 * c, 5.7 * c, 0)
	for p: Array in [[-1.4, 0], [1.4, 0.3], [5.4, -0.6], [-5.4, 0]]: k.spot("enemy", p[0] * c, p[1] * c)
	for p: Array in [[7, 0], [-6.8, 0.3], [1, 5]]: k.spot("item", p[0] * c, p[1] * c)

# ---------------------------------------------------------------- a farm
func place_farm(k: Object) -> void:
	k.floor_("toon_grass", -40, -32, 40, 32, -0.05)
	var crop := [["corn", 4], ["wheat", 4], ["carrot", 4], ["tomato", 4], ["pumpkin", 4], ["watermelon", 4]]
	for f in 6:
		var cx := -15.0 + (f % 3) * 15.0
		var cz := -2.0 + (f / 3) * 13.0
		k.box("toon_earth", Vector3(cx, 0.03, cz), Vector3(12, 0.16, 10))
		for r in 4:
			k.box("toon_earth", Vector3(cx, 0.14, cz - 3.75 + r * 2.5), Vector3(11.4, 0.22, 1.0), 0.0, false)
			for i in 9:
				var stage := 1 + mini(3, (i + r) / 3)
				k.part("crops", "%s_%d" % [crop[f][0], stage], cx - 5.0 + i * 1.25, cz - 3.75 + r * 2.5, k.rng.randf() * 360, 0.24)
	k.part("city_suburban", "building_type_h", -14, -17)
	k.part("city_industrial", "building_i", 14, -19)
	k.part("cars", "tractor", 1.0, 4.6, 90)
	k.part("cars", "tractor_shovel", 4, -11, 200)
	k.part("cars", "truck", 23.5, -14, 0)
	k.part("city_industrial", "windmill", 28, -22)
	k.part("city_industrial", "water_tower", 4.5, -22, 0, 0, 0.8)
	for p: Array in [["hay_bale", 7, -10], ["hay_bale", 8.4, -11], ["hay_bale_bundled", 7.6, -13], ["hay_bale", 22, 2]]: k.part("graveyard", p[0], p[1], p[2], k.rng.randf() * 360)
	for i in 5: k.part("crops", "apple_4", -31.0, -10 + i * 6.0, i * 70, 0, 1.5); k.part("crops", "orange_4", 31.0, -8 + i * 6.0, i * 50, 0, 1.5)
	for i in 23:
		k.part("nature", "fence_simple", -34.5 + i * 3.0, 24.5 - 1.5) if absf(-34.5 + i * 3.0) > 2.0 else null
		k.part("nature", "fence_simple", -34.5 + i * 3.0, -29.5)
	for i in 17:
		k.part("nature", "fence_simple", -37.4, -28 + i * 3.0, 90)
		k.part("nature", "fence_simple", 34.6, -28 + i * 3.0, 90)
	for p: Array in [["barrel", -7, -12, 0], ["chest", -8.4, -12.2, 0], ["tool_shovel", -6.2, -12.6, 0], ["bucket", -5.4, -11.8, 0], ["workbench", -4.0, -13, 0]]: k.part("survival", p[0], p[1], p[2], p[3])
	k.strew("nature", ["tree_default", "tree_oak", "tree_fat"], 24, -39, -31, 39, 31, [[-34, -27, 33, 25]])
	k.strew("nature", ["grass", "grass_large", "flower_yellowa", "flower_redb"], 60, -33, -27, 33, 22, [[-22, -8, 22, 17], [-22, -26, 22, -9]], 0.4, 0.7)
	k.spot("start", 0, 21, 0)
	for p: Array in [[-7.6, 4.6], [7.6, 4.6]]: k.spot("enemy", p[0], p[1])
	for p: Array in [[-15, -9.6], [15, -9.6], [26, 10]]: k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- islands and a pirate ship
func place_pirates(k: Object) -> void:
	k.box("toon_water", Vector3(0, -0.6, 0), Vector3(120, 0.1, 100), 0.0, false, "Y")
	k.box("toon_sand", Vector3(0, -3.0, 0), Vector3(120, 0.2, 100))
	for i: Array in [[-14, 2, 17.0, 13.0], [18, -10, 12.0, 10.0], [16, 18, 9.0, 8.0]]:
		_island(k, i[0], i[1], i[2], i[3])
	# sand banks: you can wade from one island to the next
	for b: Array in [[8.0, -5.5, 6.0, 2.6], [9.0, 13.5, 6.0, 2.6]]: k.disc("toon_sand", Vector3(b[0], -0.32, b[1]), b[2], b[3], 0.5, int(b[1]) + 40)
	k.part("pirate", "ship_pirate_large", 4, 4, 30, -1.5, 1.6)
	k.part("pirate", "ship_wreck", 34, 8, 120, -1.4, 1.3)
	k.part("pirate", "boat_row_large", -0.4, 17, 70, -0.75)
	for d in 4: k.part("pirate", "structure_platform_dock", 1.2 - d * 2.0, 9.0, 0, -0.75)
	k.part("pirate", "tower_complete_large", -20, -4, 0, 0.3)
	for w: Array in [[-16.4, -6.4, 0], [-13.6, -6.4, 0]]: k.part("pirate", "castle_wall", w[0], w[1], 90, 0.3)
	k.part("pirate", "castle_gate", -10.4, -6.0, 90, 0.3)
	k.part("pirate", "structure_roof", -21, 6, 0, 0.3, 1.4)
	for p: Array in [["palm_straight", -26, 0], ["palm_bend", -24, 9], ["palm_detailed_straight", -8, 10], ["palm_detailed_bend", -6, -4], ["palm_straight", 22, -14], ["palm_bend", 13, -13], ["palm_detailed_straight", 25, -6], ["palm_straight", 19, 20], ["palm_detailed_bend", 12, 16], ["rocks_sand_a", -28, 5], ["rocks_sand_b", 25, -11], ["rocks_a", 10, 21], ["cannon", -4.6, 1], ["cannon", -4.4, 4.4], ["crate", -12, 4], ["crate_bottles", -10.8, 4.6], ["barrel", -13.4, 5.2], ["barrel", -12.4, 6], ["chest", 18, -9], ["flag_pirate", 16.6, -9], ["hole", 16.5, 17.6], ["tool_shovel", 17.8, 17], ["bottle", -9.6, 5.8], ["grass_plant", -18, 9], ["grass", -22, 3], ["grass_plant", 21, -7], ["cannon_ball", -5.6, 2.6]]:
		k.part("pirate", p[0], p[1], p[2], k.rng.randf() * 360 if p[0] != "cannon" else 90.0, 0.3)
	k.spot("start", -15, 9, 0, 0.35)
	for p: Array in [[-18, 0], [-9, 1], [18, -11]]: k.spot("enemy", p[0], p[1], 0, 0.35)
	for p: Array in [[18, -8], [16, 17], [-20, 4]]: k.spot("item", p[0], p[1], 0, 0.35)

func _island(k: Object, x: float, z: float, a: float, b: float) -> void:
	# flat steps, wider near the water
	for s in 3:
		var w := 1.0 + 0.16 * (2 - s)
		k.disc("toon_sand", Vector3(x, 0.3 - (2 - s) * 0.28, z), a * w, b * w, 0.34 if s == 2 else 3.0, 1000 + int(x) + s)
	k.disc("toon_grass", Vector3(x - a * 0.12, 0.36, z - b * 0.05), a * 0.62, b * 0.6, 0.1, int(z) + 7)

# ---------------------------------------------------------------- a castle under attack
func place_siege(k: Object) -> void:
	k.floor_("toon_grass", -50, -40, 50, 50, -0.05)
	k.box("toon_road", Vector3(0, 0.0, 22), Vector3(5, 0.02, 44), 0.0, false, "Y")
	k.floor_("toon_pave", -15, -23, 15, 1, 0.0)
	for i in 7:
		var x := -12.0 + i * 4.0
		if absf(x) > 2.1: k.part("castle", "wall", x, 2, 270)
		k.part("castle", "wall", x, -24, 90)
	k.part("castle", "wall_doorway", 0, 2, 270)
	k.door(k.part("castle", "gate", 0, 3.1, 270), "sink", 4.0)
	k.part("castle", "bridge_draw", 0, 4.3, 270)
	for i in 6:
		var z := -21.0 + i * 4.0
		k.part("castle", "wall", -16, z, 180)
		k.part("castle", "wall", 16, z, 0)
	for c: Array in [[-16, 2], [16, 2], [-16, -25], [16, -25]]:
		k.part("castle", "tower_square_base", c[0], c[1])
		k.part("castle", "tower_square_mid_windows", c[0], c[1], 0, 4.04)
		k.part("castle", "tower_square_top_roof", c[0], c[1], 0, 8.08)
	k.part("castle", "tower_hexagon_base", 0, -16, 0, 0, 2.0)
	k.part("castle", "tower_hexagon_mid", 0, -16, 0, 10.4, 2.0)
	k.part("castle", "tower_hexagon_roof", 0, -16, 0, 14.0, 2.0)
	for f: Array in [[-5, 3.6], [5, 3.6]]: k.part("castle", "flag_banner_long", f[0], f[1], 270, 0.8)
	for s: Array in [["siege_catapult", -14, 24, 90], ["siege_trebuchet", 16, 28, 90], ["siege_ballista", -6, 20, 90], ["siege_ram", 1.2, 13, 90], ["siege_tower", 9, 14, 90], ["siege_catapult_demolished", -26, 14, 30], ["siege_tower_demolished", 26, 15, 200]]: k.part("castle", s[0], s[1], s[2], s[3])
	for p: Array in [["barrel", -11, -4, 0], ["barrel", -10.2, -4.6, 0], ["crate_wooden", -12, -6, 20], ["weaponstand", 10, -4, 180], ["anvil_log", 11, -8, 0], ["workbench", 12.4, -10, 270], ["stall_empty", -10, -12, 90], ["dummy", 7, -7, 200], ["dummy", 5.4, -8, 170]]: k.part("fantasy_props", p[0], p[1], p[2], p[3])
	k.part("graveyard", "hay_bale", 12, -13, 40)
	for t: Array in [[-20, 34], [-15, 36], [18, 38]]: k.part("survival", "tent_canvas", t[0], t[1], 180, 0, 2.0)
	k.part("survival", "campfire_pit", -17, 31)
	k.light(-17, 0.8, 31, "#ff9a45", 1.8, 7.0)
	k.strew("castle", ["tree_large", "tree_small", "rocks_large", "rocks_small"], 44, -48, -38, 48, 48, [[-24, -30, 24, 42]])
	k.spot("start", 0, 38, 0)
	for p: Array in [[-6, -8], [6, -12], [0, -3], [-13, 28]]: k.spot("enemy", p[0], p[1], 180)
	for p: Array in [[-12, -20], [12, -20], [0, -9]]: k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- a graveyard at night
func place_graveyard(k: Object) -> void:
	k.floor_("toon_grass_dark", -30, -26, 30, 26, -0.05)
	for i in 17: k.part("graveyard", "road", 0, 16 - i * 2.0, 0, -0.1)
	for i in 12: k.part("graveyard", "road", -12 + i * 2.0 if i < 6 else 2.0 + (i - 6) * 2.0, 0, 90, -0.1)
	k.part("graveyard", "crypt_large", 0, -19.6)
	k.part("graveyard", "crypt_large_roof", 0, -19.6, 0, 2.5)
	k.part("graveyard", "crypt_large_door", 0, -16.6)
	k.part("graveyard", "crypt_small", -15, -2, 90)
	k.part("graveyard", "crypt_small_roof", -15, -2, 90, 2.5)
	var g := ["gravestone_bevel", "gravestone_broken", "gravestone_cross_large", "gravestone_cross", "gravestone_decorative", "gravestone_roof", "gravestone_round", "gravestone_wide"]
	for i in 6:
		for j in 6:
			var x: float = [-13.0, -9.5, -5.5, 5.5, 9.5, 13.0][i]
			var z: float = [-12.6, -8.2, -4.4, 5.0, 9.4, 13.8][j]
			if x < -8 and j == 2: continue
			k.part("graveyard", g[k.rng.randi() % 8], x + k.rng.randf_range(-0.2, 0.2), z, k.rng.randf_range(-6, 6))
			if (i * 3 + j) % 3 == 0: k.part("graveyard", "grave", x, z + 1.7)
	for i in 16:
		var x := -18.75 + i * 2.5
		k.part("graveyard", "iron_fence_border" if i % 3 != 2 else "iron_fence_border_column", x, 20.0 - 0.81 + 0.81, 180) if absf(x) > 2.6 else null
		k.part("graveyard", "stone_wall" if i % 4 != 1 else "stone_wall_damaged", x, -24.0)
	k.part("graveyard", "iron_fence_border_gate", 0, 20.0, 180)
	for i in 18:
		for s: float in [-1.0, 1.0]: k.part("graveyard", "iron_fence_border", s * 20.0, -23.6 + i * 2.5, 90 if s < 0 else 270)
	for l: Array in [[-1.9, 13], [1.9, 5], [-1.9, -5], [1.9, -13]]:
		k.part("graveyard", "lightpost_single", l[0], l[1], 90 if l[0] < 0 else 270)
		k.light(l[0] * 0.7, 2.7, l[1], "#ffb255", 2.4, 9.0)
	for p: Array in [["pumpkin_carved", -2.4, 17.6], ["pumpkin_tall_carved", 2.6, 17.4], ["pumpkin", 3.4, 17.9], ["coffin_old", 8, -14.4], ["coffin", -6, -15.6], ["shovel_dirt", 11.4, 7.4], ["altar_stone", 15.2, -1.6], ["candle_multiple", 14, -3.2], ["bench_damaged", -4, 2.4], ["bench", 4.2, -2.4], ["fire_basket", -3, -15.4], ["fire_basket", 3, -15.4], ["rocks_tall", 17, 16], ["trunk_long", -16.8, 15], ["trunk", 16.6, 11], ["cross_wood", -17, 8], ["debris_wood", 12, 17], ["lantern_candle", 2.0, -16.2]]: k.part("graveyard", p[0], p[1], p[2], k.rng.randf_range(-20, 20) if not "bench" in p[0] else 90.0)
	for f: float in [-3.0, 3.0]: k.light(f, 1.4, -15.4, "#ff7a30", 2.0, 6.0)
	k.strew("graveyard", ["pine_crooked", "pine_fall_crooked", "pine_tall", "pine"], 34, -29, -25.5, 29, 25.5, [[-20.6, -24.6, 20.6, 20.6]])
	k.spot("start", 0, 18, 0)
	for p: Array in [[-7, -6], [7, -10], [11, 3], [-11, 11], [0, -14]]: k.spot("enemy", p[0], p[1], 180)
	for p: Array in [[-17, 12], [17, -8], [-2.6, -21.4]]: k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- a theme park
func place_park(k: Object) -> void:
	k.floor_("toon_grass", -40, -34, 40, 30, -0.05)
	k.box("toon_pave", Vector3(0, 0.0, 2), Vector3(9, 0.04, 52), 0.0, false, "Y")
	k.box("toon_pave", Vector3(0, 0.0, -2), Vector3(60, 0.04, 7), 0.0, false, "Y")
	for s: Array in [["stall_food", -6.6, 12, 90], ["stall_drinks", -6.6, 8, 90], ["stall_information", 6.6, 16, 270], ["stall_toilets", 6.6, 8, 270]]: k.part("coaster", s[0], s[1], s[2], s[3])
	for b: Array in [[-5.4, 16, 90], [5.4, 12, 270], [-14, 2.4, 180], [14, 2.4, 180], [-14, -6.4, 0], [14, -6.4, 0]]: k.part("coaster", "bench", b[0], b[1], b[2])
	k.part("fantasy_town", "fountain_round", 0, -2, 0, 0.02, 0.8)
	# small golf on one side, a skate square on the other
	for m: Array in [["start", 0, 180], ["straight", 1, 0], ["windmill", 2, 0], ["straight", 3, 0], ["bump", 4, 0], ["straight", 5, 0], ["hole_round", 6, 0]]: k.part("minigolf", m[0], -24, 18.0 - m[1] * 2.0, m[2], 0.0, 2.0)
	for m: Array in [["start", 0, 180], ["straight", 1, 0], ["castle", 2, 0], ["straight", 3, 0], ["tunnel_wide", 4, 0], ["hole_square", 5, 0]]: k.part("minigolf", m[0], -17, 18.0 - m[1] * 2.0, m[2], 0.0, 2.0)
	k.part("minigolf", "flag_red", -24, 6.0, 0, 0.3, 1.6)
	k.part("minigolf", "flag_blue", -17, 8.0, 0, 0.3, 1.6)
	k.part("minigolf", "club_red", -21.2, 18, 20, 0.0, 1.0)
	k.part("minigolf", "ball_red", -24, 17.6, 0, 0.34, 1.4)
	for q: Array in [["half_pipe", 20, 12, 90], ["half_pipe", 26, 12, 270], ["rail_low", 23, 9, 0], ["obstacle_box", 23, 14.4, 0], ["ramp", 18, 16.6, 0], ["rail_curve", 27, 17, 0], ["character_skate_boy", 23, 11.5, 40], ["character_skate_girl", 25, 16, 200], ["benches", 30, 14, 270]]: k.part("skate", q[0], q[1], q[2], q[3], 0.02, 1.6)
	k.box("toon_stone", Vector3(23.5, 0.0, 13.5), Vector3(17, 0.04, 13), 0.0, false, "Y")
	# the coaster: along, up, round, down and round again
	var at := Vector3(-30, 0, -31)
	var a := 90.0
	var i := 0
	for st: String in ["s", "s", "u", "u", "r", "s", "r", "d", "d", "s", "s", "r", "s", "r"]:
		var d := Basis(Vector3.UP, deg_to_rad(a)) * Vector3(0, 0, 1)
		var side := Basis(Vector3.UP, deg_to_rad(a)) * Vector3(-1, 0, 0)
		var was := at
		match st:
			"s": k.part("coaster", "coaster_steel_straight", at.x, at.z, a, at.y + 2.0); at += d * 7.2
			"u": k.part("coaster", "coaster_steel_straight_hill_complete", at.x, at.z, a, at.y + 2.0); at += d * 7.2 + Vector3.UP * 1.8
			"d": at += d * 7.2 - Vector3.UP * 1.8; k.part("coaster", "coaster_steel_straight_hill_complete", at.x, at.z, a + 180.0, at.y + 2.0)
			"r": k.part("coaster", "coaster_steel_corner_large", at.x, at.z, a, at.y + 2.0); at += (d + side) * 7.2; a -= 90.0
		for h in int(was.y / 1.8 + 0.1): k.part("coaster", "support_small" if h > 0 else "support_small_bottom", was.x, was.z, 0, h * 1.8 + 0.15)
		i += 1
	print("  the coaster ends at ", at, " and began at (-30, 0, -31)")
	for c in 3: k.part("coaster", ["coaster_train_front", "coaster_train", "coaster_train"][c], -20.5 - c * 2.6, -31, 90, 0.45)
	for c in 4: k.part("coaster", "station_fence", -21 - c * 1.8, -31, 90, 0.0)
	k.part("coaster", "ride_entrance", -23, -34 + 0.6, 0)
	for c in 14: k.part("trains", "track_detailed", 11 + c * 2.0, -20, 90)
	k.part("trains", "train_locomotive_a", 26, -20, 90, 0.2)
	k.part("trains", "train_carriage_coal", 20.4, -20, 90, 0.2)
	for c in 6: k.part("coaster", "tree_large" if c % 2 == 0 else "tree", -30 + c * 12, -7.0)
	for w in 6:
		k.part("arcade", ["prize_wheel", "claw_machine", "basketball_game", "vending_machine", "ticket_machine", "air_hockey"][w], 10 + w * 3.4, 4.2, 180)
	for l: Array in [[-5.2, 20], [5.2, 20], [-5.2, 4], [5.2, 4], [-5.2, -8], [5.2, -8]]:
		k.part("city_roads", "light_curved", l[0], l[1], 0 if l[0] < 0 else 180, 0, 0.8)
		k.light(l[0] * 0.8, 3.9, l[1], "#ffe0a8", 1.4, 8.0)
	k.part("racing", "overheadroundcolored", 0, 25, 0, 0, 1.0)
	k.strew("nature", ["tree_default", "tree_oak", "tree_fat", "tree_blocks"], 40, -39, -33, 39, 29, [[-38.5, -34, 7.5, -5], [8, -23, 39, -17], [-33, -8, 34, 22], [-8, 15, 8, 30]])
	k.spot("start", 0, 21, 0)
	for p: Array in [[-10, -2], [10, -2], [22, 14], [-22, 10]]: k.spot("enemy", p[0], p[1])
	for p: Array in [[-16, -20], [30, 4], [0, -7.5]]: k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- an arcade hall and a shop
func _hall(k: Object, kit: String, c: float, w: int, d: int, floor_: String, door: int, windows: Array) -> void:
	for i in w:
		for j in d: k.part(kit, floor_, (i - (w - 1) * 0.5) * c, (j - (d - 1) * 0.5) * c, 0, -0.05)
	var hw := w * 0.5 * c
	var hd := d * 0.5 * c
	for i in w:
		var x := (i - (w - 1) * 0.5) * c
		k.part(kit, "wall", x, -hd - c * 0.3, 0)
		k.part(kit, "wall_door_rotate" if i == door else ("wall_window" if i in windows else "wall"), x, hd + c * 0.3, 180)
	for j in d:
		var z := (j - (d - 1) * 0.5) * c
		k.part(kit, "wall", -hw - c * 0.3, z, 90)
		k.part(kit, "wall", hw + c * 0.3, z, 270)

func place_arcade(k: Object) -> void:
	_hall(k, "arcade", 2.4, 6, 5, "floor", 1, [3, 4])
	for i in 5: k.part("arcade", "arcade_machine", -5.6 + i * 1.5, -5.0)
	for i in 3: k.part("arcade", "pinball", 3.0 + i * 1.6, -4.8)
	for p: Array in [["dance_machine", -5.6, 0.6, 90], ["basketball_game", -5.4, -2.2, 90], ["air_hockey", 0, 0.4, 0], ["claw_machine", 5.8, -1.6, 270], ["claw_machine", 5.8, 0.4, 270], ["prize_wheel", 5.9, 2.4, 270], ["prizes", 1.2, 4.8, 180], ["cash_register", 3.0, 3.0, 180], ["vending_machine", -6.2, 4.0, 90], ["ticket_machine", -0.8, 5.0, 180], ["column", -2.6, 1.4, 0], ["column", 2.6, -1.8, 0], ["character_employee", 3.0, 4.2, 180], ["character_gamer", -2.6, -3.6, 180], ["character_gamer", 1.8, 0.4, 270]]: k.part("arcade", p[0], p[1], p[2], p[3])
	for l: Array in [[-4, -3, "#ff66c8"], [4, -3, "#58c8ff"], [0, 1, "#ffe0b0"], [-4, 3, "#8a7bff"], [4.4, 3, "#ffb45a"]]: k.light(l[0], 2.6, l[1], l[2], 1.8, 7.0)
	k.floor_("toon_pave", -12, 7, 12, 12, -0.05)
	k.spot("start", -3.6, 4.4, 0)
	for p: Array in [[-2, 2.4], [4, 0.6]]: k.spot("enemy", p[0], p[1])
	for p: Array in [[6, 4.6], [-6, -4]]: k.spot("item", p[0], p[1])

func place_shop(k: Object) -> void:
	_hall(k, "shop", 2.0, 8, 7, "floor", 2, [4, 5, 6])
	for r in 3:
		for i in 3: k.part("shop", "shelf_boxes" if (r + i) % 2 == 0 else "shelf_bags", -3.4 + r * 2.9, -2.6 + i * 1.6, 90)
		k.part("shop", "shelf_end", -3.4 + r * 2.9, 2.0 - 0.35, 0)
	for i in 3: k.part("shop", "freezers_standing", -5.6 + i * 2.0, -6.0 + 0.5)
	for p: Array in [["freezer", 5.6, -5.6, 0], ["freezer", 5.6, -3.4, 0], ["display_fruit", -6.8, 0.6, 0], ["display_fruit", -6.8, 2.0, 0], ["display_flowers", -6.6, 4.6, 0], ["display_bread", -6.9, -2.0, 90], ["display_cans", 5.8, -0.8, 0], ["cash_register", 3.6, 4.4, 180], ["cash_register_self", 6.4, 4.4, 180], ["character_employee", 3.6, 5.8, 180], ["shopping_cart", -0.4, 4.6, 40], ["shopping_cart", 0.6, 5.4, 60], ["shopping_basket", -1.4, 5.8, 0], ["gacha_machine", 7.0, 1.6, 270], ["bottle_return", 7.0, 2.8, 270], ["hand_truck", 1.4, -5.6, 30], ["clothing_rack", 1.6, 2.4 + 1.0, 0]]: k.part("shop", p[0], p[1], p[2], p[3])
	for l: Array in [[-4, -3], [3, -3], [-4, 3], [4, 3]]: k.light(l[0], 2.7, l[1], "#f4f8ff", 1.5, 8.0)
	k.floor_("toon_pave", -12, 8, 12, 13, -0.05)
	k.spot("start", -3, 5.6, 0)
	for p: Array in [[-2, -4.4], [1, 0], [4.6, 1]]: k.spot("enemy", p[0], p[1])
	for p: Array in [[7, -6], [-7, -5]]: k.spot("item", p[0], p[1])

# ---------------------------------------------------------------- a tower defence board, 28 x 20 m
func place_defence(k: Object) -> void:
	# the way: - along x, | along z, letters for bends (open sides), T trees, R rocks, C crystals, H hill
	var rows := [
		"TT.H.TT....RT.",
		"S--2....1---2T",
		"T..|..T.|.C.|.",
		"R..|.1--4...|.",
		"...|.|...T..|H",
		"T..3-4..1---4.",
		".C......|..T..",
		"..H.T...3---2.",
		"T.....R.....|T",
		"TT.R..C.T...E."]
	var key := {"-": ["tile_straight", 90], "|": ["tile_straight", 0], "1": ["tile_corner_square", 0], "2": ["tile_corner_square", 270], "3": ["tile_corner_square", 90], "4": ["tile_corner_square", 180],
		".": ["tile", 0], "T": ["tile_tree", 0], "R": ["tile_rock", 0], "C": ["tile_crystal", 0], "H": ["tile_hill", 0], "S": ["tile_spawn", 90], "E": ["tile_spawn_end", 0]}
	k.grid("tower_defense", 2.0, rows, key, -0.4)
	k.box("toon_earth", Vector3(0, -0.85, 0), Vector3(28, 0.9, 20), 0.0, false)
	for t: Array in [[-9, -3, "tower_round_build_a", "cannon"], [-1, -5, "tower_round_build_c", "ballista"], [5, 1, "tower_square_build_a", "turret"], [-5, 3, "tower_round_build_b", "catapult"], [9, 5, "tower_square_build_b", "cannon"]]:
		k.part("tower_defense", t[2], t[0], t[1])
	for e: Array in [["enemy_ufo_a", -9, -7], ["enemy_ufo_b", -7, -3], ["enemy_ufo_c", -1, -3.0], ["enemy_ufo_d", 5, -7]]: k.part("tower_defense", e[0], e[1], e[2], 0, 0.5, 0.7)
	k.spot("start", 0, 9, 0)
	for p: Array in [[-13, -7], [-7, -7], [-7, 1], [-3, 1], [-3, -3], [3, -3], [3, -7], [11, -7], [11, 1], [3, 1], [3, 5], [11, 5], [11, 9]]: k.spot("way", p[0], p[1])
	k.spot("enemy", -13, -7, 90)

# ---------------------------------------------------------------- a cabin in the snow
func place_snow(k: Object) -> void:
	k.floor_("toon_snow", -34, -30, 34, 30, -0.05)
	# the cabin: 5 cells by 2, its front on z = 0
	for i in 5:
		var x := (i - 2) * 2.0
		for z: float in [-1.0, -3.0]: k.part("holiday", "floor_wood", x, z, 0, 0)
		k.part("holiday", ["cabin_window_a", "cabin_wall", "cabin_overhang_door_rotate", "cabin_wall_wreath", "cabin_window_b"][i], x, -1)
		k.part("holiday", "cabin_wall" if i != 2 else "cabin_window_large", x, -3, 180)
		k.part("holiday", "cabin_roof_snow" if i != 3 else "cabin_roof_snow_chimney", x, -1, 270, 2.0)
		k.part("holiday", "cabin_roof_snow", x, -3, 90, 2.0)
	for s: float in [-1.0, 1.0]:
		k.part("holiday", "cabin_window_c", s * 4.0, -1, 90 * s)
		k.part("holiday", "cabin_wall", s * 4.0, -3, 90 * s)
		k.part("holiday", "cabin_wall_roof", s * (4.0 if s > 0 else 6.0), -1, 90, 2.0)
		k.part("holiday", "cabin_wall_roof", s * (6.0 if s > 0 else 4.0), -3, 270, 2.0)
	for p: Array in [["bed_double", -3.6, -2.6, 90], ["table_roundsmall", 1.6, -2.6, 0], ["chair_2", 0.8, -2.6, 90], ["chair_2", 2.4, -2.6, 270], ["fireplace", 4.2, -2.0, 270], ["carpet_round", -0.6, -2.0, 0], ["bookshelf", -1.2, -3.6, 0]]:
		if p[0] != "bed_double": k.part("interior", p[0], p[1], p[2], p[3])
	k.part("interior", "bed_king", -3.6, -2.4, 90)
	k.light(3.4, 0.9, -2.0, "#ff8a3c", 1.6, 5.0)
	for i in 9: k.part("holiday", "trainset_rail_straight", -12 + i * 1.8, 9, 0, 0, 1.2)
	for p: Array in [["tree_decorated_snow", 6.4, 5, 0, 1.7], ["snowman_hat", -5, 4, 30, 1.0], ["snowman", -7, 5, 10, 0.9], ["sled", 3.4, 3.4, 60, 1.0], ["sled_long", 9, 3, 20, 1.0], ["bench", -8.6, 1, 90, 0.7], ["lantern", -2.4, 2.4, 0, 1.0], ["lantern", 2.4, 2.4, 0, 1.0], ["present_a_cube", 5.4, 6.4, 0, 1.0], ["present_b_rectangle", 7.4, 6.6, 30, 1.0], ["present_a_round", 6.2, 7.0, 0, 1.0], ["reindeer", 10.6, 6, 220, 1.0], ["reindeer", 12.4, 7.4, 200, 1.0], ["candy_cane_red", -1.6, 1.6, 0, 1.0], ["candy_cane_red", 1.6, 1.6, 0, 1.0], ["nutcracker", 2.8, 0.9, 0, 1.0], ["train_locomotive", 0, 9, 90, 1.2], ["train_wagon", -2.0, 9, 90, 1.2], ["snow_pile", 5.6, -9.4, 0, 1.4], ["snow_pile", -6.4, -1, 0, 1.4]]: k.part("holiday", p[0], p[1], p[2], p[3], 0.0, p[4])
	for l: Array in [[-2.4, 2.4], [2.4, 2.4], [-1, -2]]: k.light(l[0], 1.9, l[1], "#ffbe70", 1.8, 7.0)
	k.strew("holiday", ["tree_snow_a", "tree_snow_b", "tree_snow_c", "rocks_large", "rocks_medium"], 70, -33, -29, 33, 29, [[-10, -11, 14, 11], [-2.5, 0, 2.5, 30]], 1.0, 1.9)
	k.spot("start", 0, 16, 0)
	for p: Array in [[-6, 8], [8, -2]]: k.spot("enemy", p[0], p[1])
	for p: Array in [[6.4, 7.6], [-3.4, 1.6]]: k.spot("item", p[0], p[1])
