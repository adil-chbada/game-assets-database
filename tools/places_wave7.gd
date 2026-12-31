extends RefCounted
## Wave 7 (v2.6.0) — 4 Premium Playable 3D Maps / Places built with Wave 7 PBR materials & models.
const LIST := [
	"place_grand_riad",
	"place_neon_tokyo",
	"place_frozen_fortress",
	"place_haunted_abbey",
]

func place_grand_riad(k: Object) -> void:
	# Grand Moroccan Palace Courtyard paved in terracotta & inlaid Fez zellige mosaic
	k.floor_("moroccan_terracotta_tile", -17.0, -17.0, 17.0, 17.0, 0.0, 0.4)
	k.box("moroccan_zellige_blue", Vector3(0.0, 0.015, 0.0), Vector3(13.0, 0.03, 13.0), 0.0, false)
	k.box("woven_berber_carpet", Vector3(0.0, 0.025, 8.8), Vector3(3.6, 0.03, 8.4), 0.0, false)
	k.box("woven_berber_carpet", Vector3(0.0, 0.025, -4.6), Vector3(3.6, 0.03, 4.4), 0.0, false)

	# Perimeter Ochre Riad Walls with zellige dado & carved cedar top beams + south gateway
	k.wall("stucco", -17.0, -17.0, 17.0, -17.0, 4.6, [], 0.45)
	k.wall("stucco", -17.0, -17.0, -17.0, 17.0, 4.2, [], 0.45)
	k.wall("stucco", 17.0, -17.0, 17.0, 17.0, 4.2, [], 0.45)
	k.wall("stucco", -17.0, 17.0, 17.0, 17.0, 4.2, [[13.5, 20.5, 0.0, 3.6]], 0.45)
	# Decorative cedar wall coping
	k.box("carved_cedar_wood", Vector3(0.0, 4.68, -17.0), Vector3(34.4, 0.24, 0.65), 0.0, false)
	k.box("carved_cedar_wood", Vector3(-17.0, 4.28, 0.0), Vector3(0.65, 0.24, 34.4), 0.0, false)
	k.box("carved_cedar_wood", Vector3(17.0, 4.28, 0.0), Vector3(0.65, 0.24, 34.4), 0.0, false)

	# Hero Architecture & Landmarks
	k.put("moroccan_grand_riad", 0.0, -12.6, 0.0)
	k.put("moroccan_minaret_tower", -12.8, -12.8, 0.0)
	k.put("moroccan_minaret_tower", 12.8, -12.8, 0.0)
	k.put("moroccan_kasbah_gate", 0.0, 15.8, 0.0)
	k.put("zellige_fountain", 0.0, 0.0, 0.0)
	k.put("golden_throne_chair", 0.0, -8.2, 0.0)

	# Courtyard Horseshoe Arcade & Souk Stalls
	k.put("moroccan_riad_arch", -7.8, 0.0, 90.0)
	k.put("moroccan_riad_arch", 7.8, 0.0, -90.0)
	k.put("moroccan_riad_arch", 0.0, 7.6, 0.0)
	k.put("souk_carpet_stall", -12.5, 2.2, 90.0)
	k.put("souk_carpet_stall", 12.5, 2.2, -90.0)
	k.put("moroccan_spice_cones", -10.8, 6.8, 25.0)
	k.put("moroccan_spice_cones", 10.8, 6.8, -25.0)
	k.put("mint_tea_set", -6.8, -6.2, 15.0)
	k.put("moroccan_tagine_pot", 6.8, -6.2, -15.0)

	# Lush Courtyard Trees & Glowing Brass Lanterns
	k.put("ancient_banyan_tree", -12.5, 11.8, 20.0, 0.0, 0.85)
	k.put("ancient_banyan_tree", 12.5, 11.8, -40.0, 0.0, 0.85)
	for lx: float in [-5.8, 5.8]:
		for lz: float in [-5.8, 5.8]:
			k.put("brass_lantern", lx, lz, 0.0)
			k.light(lx, 2.4, lz, "#ffbb66", 2.4, 14.0)
	k.light(0.0, 4.2, -9.5, "#ffd088", 2.8, 16.0)
	k.light(0.0, 3.2, 0.0, "#88e0ff", 1.4, 10.0)

	# Playable Spots (all clear of colliders, looking North from South entry)
	k.spot("start", 0.0, 12.2, 0.0)
	k.spot("enemy", -5.2, -2.5, 25.0)
	k.spot("enemy", 5.2, -2.5, -25.0)
	k.spot("enemy", 0.0, -4.8, 180.0)
	k.spot("item", -5.2, 5.2, 0.0)
	k.spot("item", 5.2, 5.2, 0.0)
	k.spot("item", 0.0, 4.4, 0.0)


func place_neon_tokyo(k: Object) -> void:
	# Rain-Slicked Cyberpunk Tokyo Boulevard + Illuminated Neon Grid Sidewalks
	k.floor_("wet_asphalt_puddle", -18.0, -18.0, 18.0, 18.0, 0.0, 0.4)
	k.box("cyberpunk_neon_grid", Vector3(-13.0, 0.08, 0.0), Vector3(10.0, 0.16, 36.0), 0.0, false)
	k.box("cyberpunk_neon_grid", Vector3(13.0, 0.08, 0.0), Vector3(10.0, 0.16, 36.0), 0.0, false)
	k.box("cyberpunk_neon_grid", Vector3(0.0, 0.02, -11.5), Vector3(18.0, 0.04, 11.0), 0.0, false)

	# Low perimeter cyber barriers
	k.wall("cyberpunk_neon_grid", -18.0, -18.0, 18.0, -18.0, 2.4, [], 0.35)
	k.wall("cyberpunk_neon_grid", -18.0, -18.0, -18.0, 18.0, 2.0, [], 0.35)
	k.wall("cyberpunk_neon_grid", 18.0, -18.0, 18.0, 18.0, 2.0, [], 0.35)
	k.wall("cyberpunk_neon_grid", -18.0, 18.0, 18.0, 18.0, 1.8, [[14.0, 22.0, 0.0, 1.8]], 0.35)

	# Towering Cyberpunk Skyscrapers + Traditional Neo-Pagoda Shrine
	k.put("cyberpunk_neon_tower", -12.0, -11.8, 12.0)
	k.put("cyberpunk_neon_tower", 12.0, -11.8, -12.0)
	k.put("japanese_pagoda_temple", 0.0, -13.0, 0.0)
	k.put("anime_torii_gate", 0.0, 6.2, 0.0)

	# Cyber Vehicles, Ramen Stalls, Hologram Command & Sakura Trees
	k.put("cyber_hypercar", -6.2, 1.2, 24.0)
	k.put("anime_mecha_bike", 6.2, 1.8, -30.0)
	k.put("anime_ramen_stall", -12.5, 4.2, 90.0)
	k.put("anime_ramen_stall", 12.5, -1.8, -90.0)
	k.put("hologram_war_table", 0.0, -1.8, 0.0)
	k.put("scifi_holo_console", 7.8, -6.4, -35.0)
	k.put("anime_mana_crystal", -5.2, -9.2, 0.0)
	k.put("anime_mana_crystal", 5.2, -9.2, 0.0)
	k.put("sakura_blossom_tree", -12.2, 11.5, 0.0, 0.0, 0.9)
	k.put("sakura_blossom_tree", 12.2, 11.5, 70.0, 0.0, 0.9)
	k.put("sakura_blossom_tree", -7.8, -6.8, 30.0, 0.0, 0.85)
	k.put("sakura_blossom_tree", 12.2, 5.5, -20.0, 0.0, 0.85)

	# Vibrant Cyan & Magenta Neon Street Lighting
	k.light(-8.5, 4.5, -6.5, "#11eeff", 3.2, 18.0)
	k.light(8.5, 4.5, -6.5, "#ff22aa", 3.2, 18.0)
	k.light(-8.5, 3.8, 6.5, "#ff33bb", 2.6, 16.0)
	k.light(8.5, 3.8, 6.5, "#11eeff", 2.6, 16.0)
	k.light(0.0, 3.5, -1.8, "#22f0ff", 2.4, 14.0)
	k.light(0.0, 5.0, -11.5, "#ffaa55", 2.4, 16.0)

	# Playable Spots
	k.spot("start", 0.0, 13.5, 0.0)
	k.spot("enemy", -4.5, -4.2, 20.0)
	k.spot("enemy", 4.5, -4.2, -20.0)
	k.spot("enemy", 0.0, -6.8, 180.0)
	k.spot("item", -4.2, 8.2, 0.0)
	k.spot("item", 4.2, 8.2, 0.0)
	k.spot("item", 0.0, 2.2, 0.0)


func place_frozen_fortress(k: Object) -> void:
	# Arctic Glacier Citadel with Powder Snow Field & Frozen Crystal Ice Courtyard
	k.floor_("fresh_powder_snow", -18.0, -18.0, 18.0, 18.0, 0.0, 0.4)
	k.box("arctic_glacier_ice", Vector3(0.0, 0.015, 0.0), Vector3(16.0, 0.03, 16.0), 0.0, false)

	# Fortified Glacial Ice Ramparts
	k.wall("arctic_glacier_ice", -18.0, -18.0, 18.0, -18.0, 3.6, [], 0.6)
	k.wall("arctic_glacier_ice", -18.0, -18.0, -18.0, 18.0, 3.0, [], 0.6)
	k.wall("arctic_glacier_ice", 18.0, -18.0, 18.0, 18.0, 3.0, [], 0.6)
	k.wall("arctic_glacier_ice", -18.0, 18.0, 18.0, 18.0, 2.6, [[13.5, 22.5, 0.0, 2.6]], 0.6)

	# Arctic Command Cabins, Alpine Firs, Boulders, Expedition Vehicles & Sci-Fi Cryo Station
	k.put("snowy_cabin", 0.0, -13.2, 0.0, 0.0, 1.15)
	k.put("snowy_cabin", -12.6, -7.8, 52.0)
	k.put("snowy_cabin", 12.6, -7.8, -52.0)
	k.put("tree_fir_tall", -13.5, 4.2, 18.0, 0.0, 1.1)
	k.put("tree_fir_tall", 13.5, 4.2, -25.0, 0.0, 1.1)
	k.put("tree_fir", -13.2, 12.2, 65.0, 0.0, 1.15)
	k.put("tree_fir", 13.2, 12.2, -55.0, 0.0, 1.15)
	k.put("tree_fir_tall", -7.8, -13.5, 40.0, 0.0, 1.0)
	k.put("tree_fir_tall", 7.8, -13.5, -40.0, 0.0, 1.0)
	k.put("boulder_big", -11.5, 0.2, 20.0, 0.0, 0.9)
	k.put("boulder_big", 11.5, 0.2, -30.0, 0.0, 0.9)

	k.put("snowmobile", -6.4, 5.4, 34.0)
	k.put("rally_desert_buggy", 7.2, 4.6, -38.0)
	k.put("campfire_logs", 0.0, 0.0, 0.0)
	k.put("scifi_cryo_pod", -6.2, -5.2, 35.0)
	k.put("scifi_cryo_pod", 6.2, -5.2, -35.0)
	k.put("scifi_airlock_door", 0.0, -8.8, 0.0)
	k.put("hologram_war_table", 0.0, -4.6, 0.0)

	# Warm Campfire Center vs Crisp Aurora Ice Perimeter Lighting
	k.light(0.0, 1.8, 0.0, "#ff8833", 3.4, 15.0)
	k.light(-9.0, 4.2, -6.0, "#77ddff", 2.4, 18.0)
	k.light(9.0, 4.2, -6.0, "#77ddff", 2.4, 18.0)
	k.light(0.0, 3.6, -8.2, "#44eeff", 2.2, 14.0)
	k.light(0.0, 4.0, 9.5, "#99ddff", 2.0, 16.0)

	# Playable Spots
	k.spot("start", 0.0, 13.0, 0.0)
	k.spot("enemy", -5.2, -1.6, 20.0)
	k.spot("enemy", 5.2, -1.6, -20.0)
	k.spot("enemy", 0.0, -6.6, 180.0)
	k.spot("item", -4.6, 6.8, 0.0)
	k.spot("item", 4.6, 6.8, 0.0)
	k.spot("item", 0.0, 3.4, 0.0)


func place_haunted_abbey(k: Object) -> void:
	# Gothic Haunted Cathedral & Mossy Abbey Grounds with Obsidian Ritual Circle
	k.floor_("mossy_dungeon_cobble", -18.0, -18.0, 18.0, 18.0, 0.0, 0.4)
	k.box("volcanic_obsidian_lava", Vector3(0.0, 0.015, -1.2), Vector3(6.8, 0.03, 6.8), 45.0, false)
	k.box("royal_velvet_crimson", Vector3(0.0, 0.02, 5.2), Vector3(2.8, 0.02, 11.5), 0.0, false)

	# Weathered Abbey Stone Perimeter Walls + Iron Entrance
	k.wall("mossy_dungeon_cobble", -18.0, -18.0, 18.0, -18.0, 3.8, [], 0.5)
	k.wall("mossy_dungeon_cobble", -18.0, -18.0, -18.0, 18.0, 3.2, [], 0.5)
	k.wall("mossy_dungeon_cobble", 18.0, -18.0, 18.0, 18.0, 3.2, [], 0.5)
	k.wall("mossy_dungeon_cobble", -18.0, 18.0, 18.0, 18.0, 2.8, [[14.0, 22.0, 0.0, 2.8]], 0.5)

	# Looming Gothic Cathedral Spire + Crypts + Iron Gate + Haunted Props
	k.put("gothic_cathedral_spire", 0.0, -12.4, 0.0)
	k.put("cemetery_iron_gate", 0.0, 10.2, 0.0)
	k.put("mossy_crypt", -12.2, -5.2, 90.0)
	k.put("mossy_crypt", 12.2, -5.2, -90.0)
	k.put("gravestone_cluster", -8.8, 5.5, 18.0)
	k.put("gravestone_cluster", 8.8, 5.5, -22.0)
	k.put("gravestone_cluster", -9.2, 1.0, 45.0)
	k.put("gravestone_cluster", 9.2, 1.0, -45.0)
	k.put("enchanted_alchemist_table", -5.8, -6.8, 30.0)
	k.put("golden_throne_chair", 5.8, -6.8, -30.0)
	k.put("spike_trap_floor", -5.6, -1.2, 0.0)
	k.put("spike_trap_floor", 5.6, -1.2, 0.0)
	k.put("ancient_banyan_tree", -12.5, 11.2, 15.0, 0.0, 0.9)
	k.put("ancient_banyan_tree", 12.5, 11.2, -35.0, 0.0, 0.9)

	# Atmospheric Moonlight + Arcane Violet + Ritual Ember Lighting
	k.light(0.0, 2.8, -1.2, "#ff5522", 2.8, 13.0)
	k.light(-6.2, 3.2, -6.8, "#aa44ff", 2.6, 14.0)
	k.light(6.2, 3.2, -6.8, "#ff9933", 2.4, 14.0)
	k.light(0.0, 6.2, -8.5, "#6688ee", 2.8, 20.0)
	k.light(-5.0, 3.0, 9.8, "#ff8833", 2.0, 12.0)
	k.light(5.0, 3.0, 9.8, "#ff8833", 2.0, 12.0)

	# Playable Spots
	k.spot("start", 0.0, 13.5, 0.0)
	k.spot("enemy", -4.6, -3.8, 25.0)
	k.spot("enemy", 4.6, -3.8, -25.0)
	k.spot("enemy", 0.0, -5.8, 180.0)
	k.spot("item", -4.6, 4.6, 0.0)
	k.spot("item", 4.6, 4.6, 0.0)
	k.spot("item", 0.0, 2.6, 0.0)
