extends RefCounted
## Places for the games that had none: sport, fighting, the sea.
const LIST := ["place_pitch", "place_ring", "place_seabed"]

func place_pitch(k: Object) -> void:
	k.box("toon_grass_dark", Vector3(0, -0.06, 0), Vector3(96, 0.1, 72))
	k.part("sports", "pitch_football", 0, 0, 0, 0.06)
	for s in [1, -1]:
		k.part("sports", "goal_football", 30.0 * s, 0, -90.0 * s, 0.06)
		for z in [-20, 20]: k.part("sports", "corner_flag", 30.0 * s, z, 0, 0.06)
		k.part("sports", "bench_team", 7.0 * s, -23.2, 0, 0.06)
		for x in [-1, 1]: k.part("sports", "floodlight", 36.0 * s, 26.0 * x, 0 if x < 0 else 180, 0)
		for i in 4: k.part("sports", "stand_seats", 38.5 * s, -9.6 + i * 6.4, -90.0 * s, 0)
		k.part("sports", "goal_small", 21.0 * s, -29.0, 0, 0)
	for i in 9:
		k.part("sports", "stand_seats", -25.6 + i * 6.4, 27.6, 180, 0)
		if i < 3 or i > 5: k.part("sports", "stand_seats", -25.6 + i * 6.4, -29.4, 0, 0)
	k.part("sports", "scoreboard", 0, -32, 0, 0)
	k.part("sports", "ball_football", 0, 0, 0, 0.06)
	for i in 6: k.part("sports", "cone_flat", -12.0 + i * 2.0, -22.0, 0, 0.06)
	for x in range(-44, 45, 8):
		for z in [-35, 35]: k.put("toon_tree" if absi(x) % 16 == 0 else "toon_tree_big", x + k.rng.randf_range(-1.5, 1.5), z, k.rng.randf() * 360.0, 0, 0.8)
	k.spot("start", 0, 6, 0)
	for p: Array in [[8, 0], [14, -8], [14, 8], [22, 0], [28.6, 0]]: k.spot("enemy", p[0], p[1], 270)
	for p: Array in [[-8, 0], [-14, -8], [-14, 8], [-22, 0], [-28.6, 0]]: k.spot("way", p[0], p[1], 90)
	k.spot("item", 0, 1.2)

func place_ring(k: Object) -> void:
	k.box("wood_floor", Vector3(0, -0.05, 0), Vector3(20, 0.1, 16))
	for w: Array in [["paint_black", 0, -8, 20.3, 0.3], ["brick_broken", -10, 0, 0.3, 16], ["brick_broken", 10, 0, 0.3, 16]]:
		k.box("plaster_grey" if w[0] == "paint_black" else "plaster_white", Vector3(w[1], 2.4, w[2]), Vector3(w[3], 4.8, w[4]))
	k.part("sports", "boxing_ring", 0, -1.4, 0, 0)
	k.ceiling("plaster_grey", -10, -8, 10, 8, 4.8)
	k.light(-1.6, 4.4, -2.6, "#fff0d0", 4.0, 11.0)
	k.light(1.6, 4.4, -0.2, "#fff0d0", 4.0, 11.0)
	k.light(-7.5, 3.6, 4.5, "#ffd0a0", 1.6, 8.0)
	k.light(7.5, 3.6, 4.5, "#ffd0a0", 1.6, 8.0)
	for x in [-8.3, -6.2]: k.part("sports", "punching_bag", x, -5.6, 0, 0)
	k.part("sports", "weight_bench", 7.6, -5.2, 90, 0)
	k.part("sports", "barbell", 8.1, -5.2, 90, 0.95)
	for i in 5: k.part("sports", "dumbbell", 8.9, -2.6 + i * 0.5, 90, 0)
	k.part("sports", "podium", -7.6, 5.4, 120, 0)
	k.part("sports", "trophy_cup", 8.6, 2.6, -90, 0.75)
	k.box("planks", Vector3(8.6, 0.37, 2.6), Vector3(0.8, 0.74, 1.4))
	k.part("sports", "glove_boxing", 8.5, 2.2, 200, 0.75)
	k.part("sports", "glove_boxing", 8.5, 3.05, 250, 0.75)
	for x in [-3.2, 0, 3.2]: k.put("bench_wood", x, 5.6, 180)
	k.spot("start", 0, 0.6, 0, 1.06)
	k.spot("enemy", 0, -3.2, 180, 1.06)
	k.spot("enemy", -6.6, -3.6, 90)
	k.spot("item", 7.4, 2.6)
	k.spot("way", 0, 4.4)

func place_seabed(k: Object) -> void:
	var no := FastNoiseLite.new()
	no.seed = 12
	no.frequency = 0.03
	var high := func(x: float, z: float) -> float:
		var r := Vector2(x, z).length()
		return no.get_noise_2d(x, z) * 2.4 * smoothstep(4.0, 14.0, r) + smoothstep(20.0, 36.0, r) * 7.0 + no.get_noise_2d(x * 6.0, z * 6.0) * 0.12
	k.terrain("toon_sand", -38, -38, 38, 38, high, func(_x: float, _z: float) -> Color: return Color(0, 0, 0.25))
	var far := func(x: float, z: float) -> bool: return Vector2(x, z).length() > 5.0
	k.throw_parts("sea_floor", ["sea_rock", "sea_rock_tall", "sea_rock_flat"], 30, -34, -34, 34, 34, 4.5, far, 0.8, 1.9)
	k.throw_parts("sea_floor", ["coral_branch_red", "coral_branch_pink", "coral_branch_orange", "coral_branch_violet", "coral_fan_red", "coral_fan_violet", "coral_fan_yellow", "coral_brain_pink", "coral_brain_yellow", "coral_brain_orange", "sponge_tube_orange", "sponge_tube_violet", "sponge_tube_blue", "coral_table_blue", "coral_table_pink"], 90, -28, -28, 28, 28, 1.7, func(x: float, z: float) -> bool: return Vector2(x, z).length() > 3.5 and no.get_noise_2d(x * 2.4, z * 2.4) > -0.02, 0.9, 2.0)
	k.throw_parts("sea_floor", ["kelp_tall", "kelp", "seaweed", "seaweed_red", "anemone_pink", "anemone_orange"], 90, -30, -30, 30, 30, 1.2, func(x: float, z: float) -> bool: return Vector2(x, z).length() > 3.0 and no.get_noise_2d(x * 2.4, z * 2.4) < 0.05, 0.9, 1.8)
	k.throw_parts("sea_floor", ["starfish_orange", "starfish_red", "starfish_violet", "shell", "shell_spiral", "sea_urchin"], 40, -20, -20, 20, 20, 0.8, func(_x: float, _z: float) -> bool: return true, 0.8, 1.3)
	k.part("sea_floor", "sea_arch", -7, -9, 30, high.call(-7.0, -9.0) - 0.5, 1.7)
	k.part("sea_floor", "boat_wreck", 8, -6, 64, high.call(8.0, -6.0) - 0.35, 1.5)
	k.part("sea_floor", "anchor", 4.6, -2.4, 20, high.call(4.6, -2.4) - 0.2)
	k.part("sea_floor", "clam_pearl", -3.6, -4.4, 20, high.call(-3.6, -4.4))
	k.part("pirate", "chest", 9.6, -2.2, 210, high.call(9.6, -2.2)) if ResourceLoader.exists("res://model_library/kits/pirate/pieces/chest.scn") else k.on("chest", 9.6, -2.2, 210)
	for p: Array in [[10.8, -3.2], [6.0, -9.4], [11.6, -5.2]]: k.part("sea_floor", "amphora", p[0], p[1], p[0] * 40.0, high.call(p[0], p[1]))
	for p: Array in [["fish_striped", -2, -3, 1.4], ["fish_striped", -2.6, -3.4, 1.7], ["fish_tall", 3, -5, 2.0], ["fish_grey", 6, 2, 2.4], ["fish_grey", 6.4, 2.4, 2.6], ["fish_grey", 5.7, 2.6, 2.3], ["manta_ray", -8, 2, 4.0], ["shark", 0, -16, 5.4], ["dolphin", -12, -12, 6.5]]:
		k.put(p[0], p[1], p[2], p[1] * 50.0, high.call(p[1], p[2]) + p[3])
	k.spot("start", 0, 4, 0)
	for p: Array in [[-6, -3], [5, -12], [14, 4]]: k.spot("enemy", p[0], p[1])
	for p: Array in [[9, -1.4], [-3.4, -3.6]]: k.spot("item", p[0], p[1])
