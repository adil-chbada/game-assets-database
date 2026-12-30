# Taking models out of the library

Version 1.2.2 — **597 entries** ready for Godot 4 (tested with Godot 4.8):
- **136** people, **57** animals, **33** creatures, **11** machines, **14** vehicles, **163** props, **16** buildings, **73** nature models
- **55 modular kits** (~4,800+ pieces in metres with collisions)
- **39 playable places** (with navigation, doors, and `start` / `enemy` / `item` spawn markers)

Read `model_library/` directly without editing it here: pull clean copies into any Godot 4 project with `library_tools/take.py`.

## Quick Start

```bash
# Search and inspect
python3 library_tools/take.py --list                        # all 597 entries
python3 library_tools/take.py --list creatures realistic    # filter by kind, style, era, licence, or clip name
python3 library_tools/take.py --find coral                  # search models AND all ~4,800 kit pieces
python3 library_tools/take.py --show zombie_man             # clips, walk speeds, VRAM, source, credit

# Copy models, places, kits, or individual kit pieces into a Godot 4 project
python3 library_tools/take.py /path/to/project zombie_man soldier
python3 library_tools/take.py /path/to/project place_souk                    # pulls the place + every dependency
python3 library_tools/take.py /path/to/project sports/goal_football sports/ball_football  # single kit pieces
python3 library_tools/take.py /path/to/project nature-kit                    # whole nature kit (nature = standalone trees/rocks)

# Generate a playable starter game in one command (third | top | first | side | drive)
python3 library_tools/take.py /path/to/new_game --start third \
  --place place_souk --hero man_hoodie --foe zombie_man \
  --item rpg_items/coin --gun axe --wear head_turban

# Import once in Godot
godot --headless --path /path/to/project --import
```

## Using Assets in GDScript

### 1. Animated Characters & Foot-Slide-Free Movement
```gdscript
var z := preload("res://model_library/creatures/zombie_man/zombie_man.tscn").instantiate()
add_child(z)
var ap: AnimationPlayer = z.find_children("*", "AnimationPlayer", true, false)[0]
ap.play("walk", 0.2) # looping clips already loop
# Match movement speed to model.json clip.speed so feet never slide:
ap.speed_scale = current_speed / walk_clip_speed
```

### 2. Holding Guns, Melee Tools, and Wearables (`LibraryHold`)
```gdscript
LibraryHold.gun(hero, preload("res://model_library/props/pistol/pistol.tscn"))
var muzzle := LibraryHold.tip(hero) # world position of barrel tip

LibraryHold.tool(hero, preload("res://model_library/props/axe/axe.tscn"))
LibraryHold.wear(hero, preload("res://model_library/kits/wear/pieces/head_turban.scn"))
```

### 3. Customizing Appearance (`model_library/shared/look.gd`)
```gdscript
const Look := preload("res://model_library/shared/look.gd")
Look.apply(hero, {"build": 0.4, "shoulders": 0.5, "height": 1.05, "hair": Color("#8f4422"), "wear": "back_cape", "hold": "sword"})
```

### 4. Places, Doors, Cars, and Effects
- **Places (`model_library/shared/place.gd`)**: call `place.spots("start")`, `place.spots("enemy")`, `place.spots("item")` for spawn `Marker3D`s, and `place.show_roof(false)` for top-down cameras.
- **Doors (`model_library/shared/door.gd`)**: auto-open when approaching; set `locked = true` for key gates.
- **Cars (`LibraryCar`)**: `LibraryCar.paint(car, color)`, `LibraryCar.roll(car, dist)`, `LibraryCar.steer(car, angle)`.
- **Effects (`LibraryEffect`)**: `LibraryEffect.at(self, "muzzle_flash", pos, 0.8)` (`fire`, `smoke`, `explosion`, `hit_star`, `coin_pickup`, `magic_cast`, `heal`, `portal`, etc.).

To verify what arrived: copy `library_tools/check.gd` into your project and run `godot --headless --path /path/to/project -s check.gd`.
`python3 library_tools/take.py <project> --check` reports which models were locally edited vs. up to date. Locally edited models are never overwritten without `--replace`.

## Conventions & Budgets

- **Format:** GLB (glTF 2.0) + textures beside it + ready scene `<id>.tscn` (or `pieces/<piece>.scn` for kits). Always load the scene, not the raw GLB.
- **Path:** Always keep `res://model_library/...` because scenes reference shared shaders/materials there.
- **Units & Orientation:** Metres, feet at `Y = 0`, facing `+Z`.
- **Skeleton:** Realistic and anime people follow Godot's `SkeletonProfileHumanoid` (`RightHand`, `LeftHand`, `Head`, `Chest`, `Spine`, etc.).
- **Licence:** Everything is cleared for commercial games (`MIT` for Microsoft Rocketbox realistic people/animals/zombies, `CC0 1.0` or original for the rest). `take.py` automatically writes `model_library/CREDITS.md` for your exact selection.

*(Full per-model triangle/VRAM/licence catalog: see [docs/MODELS.md](../docs/MODELS.md) and genre coverage in [docs/GAMES.md](../docs/GAMES.md). Sample original 98-model reference tables below remain for quick lookup.)*

## People

| id | what | style, era | tris | MB VRAM | MB files | height | licence |
|---|---|---|---|---|---|---|---|
| `man_shirt` | Man in a shirt | realistic, present | 7,364 | 4.6 | 6.7 | 1.82 m | MIT |
| `man_hoodie` | Man in a hooded jacket | realistic, present | 8,684 | 4.7 | 6.9 | 1.87 m | MIT |
| `man_qamis` | Man in a qamis | realistic, present | 7,292 | 3.3 | 4.9 | 1.82 m | MIT |
| `woman_jeans` | Woman in jeans | realistic, present | 8,288 | 4.7 | 7.3 | 1.74 m | MIT |
| `woman_hijab` | Woman in a hijab | realistic, present | 6,992 | 3.6 | 5.3 | 1.74 m | MIT |
| `worker_hivis` | Construction worker | realistic, present | 8,474 | 4.1 | 5.1 | 1.83 m | MIT |
| `doctor_woman` | Doctor | realistic, present | 9,264 | 4.3 | 5.1 | 1.73 m | MIT |
| `carpenter` | Carpenter | realistic, present | 7,108 | 3.3 | 5.0 | 1.81 m | MIT |
| `toon_man` | Cartoon man | cartoon, present | 6,828 | 0.4 | 1.3 | 1.78 m | CC0 1.0 |
| `toon_woman` | Cartoon woman | cartoon, present | 6,960 | 0.5 | 1.3 | 1.71 m | CC0 1.0 |
| `toon_worker` | Cartoon worker | cartoon, present | 2,860 | 0.2 | 1.0 | 1.78 m | CC0 1.0 |
| `knight` | Knight | cartoon, past | 5,296 | 0.5 | 0.9 | 1.65 m | CC0 1.0 |
| `mage` | Mage | cartoon, past | 5,241 | 0.4 | 0.9 | 1.91 m | CC0 1.0 |
| `barbarian` | Barbarian | cartoon, past | 5,335 | 0.5 | 0.9 | 1.70 m | CC0 1.0 |
| `ranger` | Hooded ranger | cartoon, past | 4,177 | 0.4 | 0.8 | 1.55 m | CC0 1.0 |
| `anime_boy` | Anime boy, white hoodie | anime, present | 12,980 | 7.1 | 6.6 | 1.81 m | CC0 1.0 |
| `anime_girl_white` | Anime girl, white dress | anime, present | 12,357 | 7.0 | 6.6 | 1.67 m | CC0 1.0 |
| `anime_man_vest` | Anime man, vest and tie | anime, present | 12,937 | 7.1 | 6.7 | 1.92 m | CC0 1.0 |
| `anime_girl_uniform` | Anime girl, vest and bow | anime, present | 12,745 | 7.1 | 6.7 | 1.62 m | CC0 1.0 |
| `anime_girl_red` | Anime girl, red hair | anime, present | 12,743 | 7.0 | 7.7 | 1.65 m | CC0 1.0 |
| `rpg_wizard` | Old wizard | cartoon, past | 5,416 | 0.5 | 1.3 | 1.63 m | CC0 1.0 |
| `rpg_warrior` | Swordsman | cartoon, past | 5,442 | 0.5 | 1.2 | 1.63 m | CC0 1.0 |
| `rpg_rogue` | Hooded rogue | cartoon, past | 2,326 | 0.3 | 0.9 | 1.65 m | CC0 1.0 |
| `rpg_cleric` | Masked cleric | cartoon, past | 5,104 | 0.5 | 1.3 | 1.64 m | CC0 1.0 |
| `soldier` | Soldier | realistic, present | 8,231 | 3.3 | 5.9 | 1.81 m | MIT |
| `police_officer` | Police officer | realistic, present | 12,445 | 4.3 | 5.3 | 1.85 m | MIT |
| `firefighter` | Firefighter | realistic, present | 8,645 | 4.1 | 5.5 | 1.86 m | MIT |

## Animals

| id | what | style, era | tris | MB VRAM | MB files | height | licence |
|---|---|---|---|---|---|---|---|
| `dog` | German shepherd | realistic, present | 2,232 | 1.6 | 1.0 | 0.88 m | MIT |
| `horse` | Horse | realistic, present | 3,272 | 1.6 | 0.7 | 2.04 m | MIT |
| `deer` | Roe deer | realistic, present | 2,286 | 1.6 | 0.9 | 0.91 m | MIT |
| `goat` | White goat | realistic, present | 2,536 | 1.6 | 1.2 | 0.94 m | MIT |
| `camel` | Dromedary camel | realistic, present | 3,092 | 1.6 | 1.2 | 2.14 m | MIT |
| `rooster` | Rooster | realistic, present | 1,696 | 1.6 | 0.8 | 0.54 m | MIT |
| `toon_cow` | Cartoon cow | cartoon, present | 796 | 0.1 | 0.3 | 1.48 m | CC0 1.0 |
| `toon_horse` | Cartoon horse | cartoon, present | 690 | 0.1 | 0.3 | 2.00 m | CC0 1.0 |
| `toon_zebra` | Cartoon zebra | cartoon, present | 1,354 | 0.1 | 0.4 | 1.74 m | CC0 1.0 |
| `toon_cat` | Cartoon cat | cartoon, present | 857 | 0.1 | 0.3 | 0.42 m | CC0 1.0 |

## Creatures

| id | what | style, era | tris | MB VRAM | MB files | height | licence |
|---|---|---|---|---|---|---|---|
| `skeleton_warrior` | Skeleton warrior | cartoon, past | 5,934 | 0.5 | 1.0 | 1.85 m | CC0 1.0 |
| `skeleton_mage` | Skeleton mage | cartoon, past | 4,588 | 0.4 | 0.9 | 1.88 m | CC0 1.0 |
| `monster_alien` | Alien monster | cartoon, present | 1,720 | 0.2 | 0.5 | 1.23 m | CC0 1.0 |
| `monster_cactus` | Cactus monster | cartoon, present | 1,500 | 0.2 | 0.5 | 1.16 m | CC0 1.0 |
| `monster_ghost` | Ghost | cartoon, present | 1,000 | 0.2 | 0.4 | 1.25 m | CC0 1.0 |
| `monster_demon` | Horned monster | cartoon, present | 1,640 | 0.2 | 0.5 | 1.21 m | CC0 1.0 |
| `monster_panda` | Panda monster | cartoon, present | 1,428 | 0.2 | 0.4 | 1.23 m | CC0 1.0 |
| `monster_dragon` | Little dragon | cartoon, present | 1,592 | 0.2 | 0.6 | 1.26 m | CC0 1.0 |
| `monster_bee` | Bee monster | cartoon, present | 1,492 | 0.2 | 0.4 | 1.09 m | CC0 1.0 |
| `alien_cyclops` | One-eyed alien | cartoon, future | 2,084 | 0.1 | 0.2 | 1.02 m | CC0 1.0 |
| `alien_eyes` | Many-eyed alien | cartoon, future | 3,398 | 0.1 | 0.2 | 1.59 m | CC0 1.0 |
| `zombie_man` | Zombie | realistic, present | 5,000 | 2.4 | 2.1 | 1.82 m | MIT |
| `zombie_woman` | Zombie woman | realistic, present | 5,000 | 2.6 | 2.4 | 1.74 m | MIT |
| `zombie_office` | Office zombie | realistic, present | 5,000 | 2.2 | 1.7 | 1.81 m | MIT |
| `zombie_doctor` | Doctor zombie | realistic, present | 5,000 | 2.7 | 1.9 | 1.79 m | MIT |
| `zombie_qamis` | Zombie in a qamis | realistic, present | 5,000 | 2.2 | 1.8 | 1.82 m | MIT |
| `zombie_runner` | Zombie runner, red shirt | realistic, present | 5,000 | 2.4 | 2.1 | 1.82 m | MIT |
| `zombie_seller` | Zombie with a cap | realistic, present | 5,000 | 2.2 | 1.8 | 1.81 m | MIT |

## Machines

| id | what | style, era | tris | MB VRAM | MB files | height | licence |
|---|---|---|---|---|---|---|---|
| `mech_tall` | Tall mech | cartoon, future | 7,864 | 1.1 | 3.3 | 3.09 m | CC0 1.0 |
| `mech_antenna` | Mech with antennas | cartoon, future | 6,110 | 1.0 | 2.5 | 3.01 m | CC0 1.0 |
| `mech_heavy` | Heavy mech | cartoon, future | 6,062 | 1.0 | 2.7 | 2.61 m | CC0 1.0 |
| `mech_scout` | Scout mech | cartoon, future | 2,368 | 0.8 | 2.6 | 2.39 m | CC0 1.0 |
| `drone_eye` | One-eyed drone | cartoon, future | 3,530 | 1.3 | 1.9 | 1.73 m | CC0 1.0 |
| `drone_crab` | Legged drone | cartoon, future | 7,494 | 1.6 | 2.3 | 0.95 m | CC0 1.0 |
| `drone_big` | Large walker drone | cartoon, future | 8,338 | 1.7 | 3.2 | 2.15 m | CC0 1.0 |

## Nature

| id | what | style, era | tris | MB VRAM | MB files | height | licence |
|---|---|---|---|---|---|---|---|
| `tree_olive` | Old olive-like tree | realistic, present | 7,812 | 4.2 | 4.2 | 5.07 m | CC0 1.0 |
| `tree_savanna` | Savanna tree | realistic, present | 6,637 | 4.3 | 4.2 | 4.72 m | CC0 1.0 |
| `tree_fir` | Young fir | realistic, present | 3,787 | 3.2 | 3.5 | 8.79 m | CC0 1.0 |
| `boulder` | Boulder | realistic, present | 2,600 | 1.6 | 1.9 | 1.00 m | CC0 1.0 |
| `rocks_moss` | Mossy rock | realistic, present | 1,500 | 1.5 | 1.0 | 1.21 m | CC0 1.0 |
| `fern` | Ground plant | realistic, present | 2,384 | 1.6 | 0.6 | 0.43 m | CC0 1.0 |
| `shrub` | Shrub | realistic, present | 4,499 | 0.5 | 0.4 | 0.88 m | CC0 1.0 |
| `grass_tuft` | Grass tuft | realistic, present | 6 | 0.7 | 1.3 | 0.42 m | CC0 1.0 |
| `toon_tree` | Cartoon tree | cartoon, present | 6,265 | 2.9 | 1.3 | 7.02 m | CC0 1.0 |
| `toon_tree_big` | Tall cartoon tree | cartoon, present | 3,505 | 2.8 | 1.1 | 7.35 m | CC0 1.0 |
| `toon_pine` | Cartoon pine | cartoon, present | 3,947 | 2.8 | 0.9 | 7.08 m | CC0 1.0 |
| `toon_twisted` | Twisted red tree | cartoon, present | 9,564 | 3.3 | 1.5 | 9.09 m | CC0 1.0 |
| `toon_bush` | Flower bush | cartoon, present | 1,368 | 0.7 | 0.6 | 1.35 m | CC0 1.0 |
| `toon_grass` | Cartoon grass | cartoon, present | 326 | 0.1 | 0.0 | 0.63 m | CC0 1.0 |
| `toon_flowers` | Cartoon flowers | cartoon, present | 755 | 0.7 | 0.8 | 0.67 m | CC0 1.0 |
| `toon_mushroom` | Mushrooms | cartoon, present | 880 | 0.2 | 0.2 | 0.45 m | CC0 1.0 |
| `toon_rock` | Cartoon rock | cartoon, present | 342 | 0.2 | 0.1 | 1.59 m | CC0 1.0 |
| `toon_fern` | Cartoon fern | cartoon, present | 288 | 0.3 | 0.4 | 0.61 m | CC0 1.0 |
| `grass_blades` | Grass, real blades | realistic, present | 42 | 0.0 | 0.0 | 0.30 m | ours |
| `toon_blades` | Cartoon grass, wide blades | cartoon, present | 27 | 0.0 | 0.0 | 0.24 m | ours |
| `sakura` | Tall cherry blossom | anime, present | 3,505 | 2.8 | 1.1 | 7.35 m | CC0 1.0 |
| `sakura_small` | Small cherry blossom | anime, present | 6,265 | 3.1 | 1.3 | 5.06 m | CC0 1.0 |
| `anime_tree` | Green anime tree | anime, present | 6,265 | 2.9 | 1.3 | 7.02 m | CC0 1.0 |
| `anime_bush` | Anime bush | anime, present | 1,368 | 0.7 | 0.6 | 1.35 m | CC0 1.0 |
| `anime_rock` | Anime rock | anime, present | 342 | 0.2 | 0.1 | 1.59 m | CC0 1.0 |
| `autumn_tree` | Autumn tree | cartoon, past | 6,265 | 2.9 | 1.3 | 7.02 m | CC0 1.0 |
| `autumn_big` | Tall yellow tree | cartoon, past | 3,505 | 2.8 | 1.1 | 7.35 m | CC0 1.0 |
| `old_rock` | Sandstone rock | cartoon, past | 342 | 0.2 | 0.1 | 1.59 m | CC0 1.0 |
| `glow_tree` | Glowing tree | cartoon, future | 9,564 | 3.3 | 1.7 | 13.22 m | CC0 1.0 |
| `glow_pine` | Purple pine | cartoon, future | 3,947 | 2.8 | 1.1 | 7.08 m | CC0 1.0 |
| `glow_mushroom` | Giant glowing mushroom | cartoon, future | 880 | 0.2 | 0.2 | 1.43 m | CC0 1.0 |
| `glow_fern` | Blue fern | cartoon, future | 288 | 0.3 | 0.5 | 0.61 m | CC0 1.0 |
| `moon_rock` | Moon rock | cartoon, future | 342 | 0.2 | 0.1 | 1.59 m | CC0 1.0 |
| `anime_blades` | Anime grass | anime, present | 30 | 0.0 | 0.0 | 0.26 m | ours |
| `old_blades` | Dry grass | cartoon, past | 33 | 0.0 | 0.0 | 0.30 m | ours |
| `glow_blades` | Glowing grass | cartoon, future | 21 | 0.0 | 0.0 | 0.29 m | ours |

## Clips

**man_shirt, man_hoodie, man_qamis, woman_jeans, woman_hijab, worker_hivis, doctor_woman, carpenter, soldier, police_officer, firefighter**: attack, carry, cheer, clap, crouch, crouch_walk, dance, death, eat, get_up, hit, hit_head, idle, jump_air, jump_land, jump_start, kneel_work, knockback, look_around, pick_up, pistol_aim, pistol_idle, pistol_reload, pistol_shoot, punch, push, roll, run, sit, sprint, talk, throw, torch_idle, walk, walk_fast, wave

**dog**: idle, run, trot, walk

**horse, deer, goat, camel**: graze, idle, run, trot, walk

**rooster**: idle, peck, run, walk

**toon_man, toon_woman, toon_worker**: arms_crossed, attack, carry, cheer, crouch, crouch_walk, dance, death, get_up, hit, hit_head, idle, interact, jump_air, jump_land, jump_start, kneel_work, knockback, pick_up, pistol_aim, pistol_idle, pistol_reload, pistol_shoot, punch, push, roll, run, sit, sprint, talk, throw, torch_idle, walk, yes

**knight, mage, barbarian, ranger**: attack, attack_chop, attack_spin, block, cast, cast_shoot, cheer, death, dodge, hit, idle, interact, jump_air, jump_land, jump_start, kick, pick_up, punch, run, sit, sit_floor, throw, use_item, walk, walk_back, walk_fast

**skeleton_warrior, skeleton_mage**: attack, attack_chop, attack_spin, block, cast, cast_shoot, cheer, death, dodge, hit, idle, idle_alert, interact, jump_air, jump_land, jump_start, kick, pick_up, punch, run, sit, sit_floor, spawn, taunt, throw, use_item, walk, walk_back, walk_fast

**toon_cow, toon_horse, toon_zebra**: death, idle, jump, run, walk

**toon_cat**: eat, idle, jump, lie, run, sit, sit_down, stretch, walk, wash

**monster_alien, monster_cactus, monster_ghost, monster_demon, monster_panda**: bite, bite_place, dance, death, hit, idle, jump, no, walk, yes

**monster_dragon**: bite, death, fly, hit, idle

**monster_bee**: bite, death, fly, idle

**anime_boy, anime_girl_white, anime_man_vest, anime_girl_uniform, anime_girl_red**: arms_crossed, attack, crouch, crouch_walk, dance, death, get_up, hit, hit_head, idle, interact, jump_air, jump_land, jump_start, knockback, phone, pick_up, pistol_aim, pistol_idle, pistol_reload, pistol_shoot, punch, push, roll, run, sit, sprint, talk, throw, walk, yes

**mech_tall, mech_antenna, mech_heavy, mech_scout**: attack, dance, death, hit, idle, jump, kick, no, pick_up, punch, run, shoot, walk, wave, yes

**drone_eye**: attack, charge, flip, hit, idle, look_around

**drone_crab**: attack, charge, hit, idle, look_around, run, turn_off, walk

**drone_big**: attack, hit, idle, look_around, run, turn_off, walk

**alien_cyclops, alien_eyes**: attack, cheer, death, hit, idle, look_around, walk

**rpg_wizard, rpg_cleric**: attack, cast, cast_big, death, hit, idle, idle_alert, pick_up, punch, roll, run, walk

**rpg_warrior, rpg_rogue**: attack, attack_fast, death, hit, idle, idle_alert, pick_up, punch, roll, run, walk

**zombie_man, zombie_woman, zombie_office, zombie_doctor, zombie_qamis, zombie_runner, zombie_seller**: attack, death, eat, get_up, hit, hit_head, idle, knockback, run, walk
