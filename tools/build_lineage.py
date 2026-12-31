#!/usr/bin/env python3
"""Builds Kawakib's Model Lineage & Multiverse Graph at model_library/lineage.json.

Maps every model across 4 orthogonal axes:
  1. Origin & Ancestry Tree: Origin Line -> Base Parent -> Derived Children -> Versions (Original -> v1 -> v2)
  2. Same-Line Siblings: Models from the same base pack / shared skeleton rig (drop-in animation compatible)
  3. Cross-World / Style Twins: Same semantic concept across Realistic <-> Cartoon <-> Anime
  4. Cross-Era & Category Evolution: Same concept across Past <-> Present <-> Future + Place assembly links

Usage:
  python3 tools/build_lineage.py
"""
import json
import os
import re
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
APP_VERSION = json.load(open(os.path.join(ROOT, "kawakib.config.json"), encoding="utf-8"))["version"]

# Relation metadata (EN + Darija/AR)
RELATIONS = {
    "zombified": {"en": "Zombified", "ar": "تحول لزومبي"},
    "fps_hands": {"en": "FPS Hands", "ar": "يدين FPS منو"},
    "wrecked": {"en": "Wrecked", "ar": "نسخة محطمة"},
    "boss_upgrade": {"en": "Boss form", "ar": "نسخة بوس"},
    "style_reskin": {"en": "Style / World reskin", "ar": "إعادة ستايل لعالم آخر"},
    "species_variant": {"en": "Species variant", "ar": "فصيلة أخرى من نفس الهيكل"},
    "color_variant": {"en": "Color / outfit variant", "ar": "نسخة بلون/لباس آخر"},
    "horror_variant": {"en": "Horror variant", "ar": "نسخة رعب"},
    "emergency_variant": {"en": "Emergency variant", "ar": "نسخة طوارئ"},
    "modular_part": {"en": "Modular sibling", "ar": "قطعة من نفس الأصل"},
    "variant": {"en": "Derived variant", "ar": "نسخة مشتقة"},
}

# Canonical semantic concepts (archetypes) for Cross-World (Style) & Cross-Era traversal
CONCEPT_META = {
    "zombie_undead": ("Zombie & Undead", "الزومبي والأموات الأحياء"),
    "civilian_man": ("Civilian Man", "رجل عادي"),
    "civilian_woman": ("Civilian Woman", "امرأة عادية"),
    "child_student": ("Child & Student", "طفل / تلميذ"),
    "elder": ("Elder", "شخص مسن"),
    "soldier_warrior": ("Soldier & Warrior", "جندي / محارب"),
    "police_guard": ("Police & Guard", "شرطي / حارس"),
    "worker_craftsman": ("Worker & Craftsman", "عامل / حرفي"),
    "medical_staff": ("Doctor & Medic", "طبيب / ممرض"),
    "merchant_nomad": ("Merchant & Nomad", "تاجر / رحالة"),
    "mage_fantasy": ("Mage & RPG Hero", "ساحر / بطل RPG"),
    "fighter_martial": ("Fighter & Martial Artist", "مقاتل / نينجا"),
    "pirate_adventurer": ("Pirate & Adventurer", "قرصان / مغامر"),
    "fps_hands": ("First-Person Hands", "يدين منظور أول"),
    "boss_monster": ("Boss & Monster", "بوس / وحش كبير"),
    "small_monster": ("Creature & Enemy", "كائن / عدو"),
    "robot_mech": ("Robot & Mech", "روبوت / ميكا"),
    "drone_turret": ("Drone & Turret", "درون / برج آلي"),
    "car_civilian": ("Car & Road Vehicle", "سيارة / مركبة"),
    "emergency_vehicle": ("Emergency Vehicle", "سيارة شرطة وإسعاف"),
    "vehicle_wreck": ("Wrecked Vehicle", "سيارة محطمة"),
    "two_wheeler": ("Motorcycle & Scooter", "دراجة نارية"),
    "boat_ship": ("Boat & Ship", "قارب / سفينة"),
    "aircraft_rail": ("Aircraft & Train", "طائرة / قطار"),
    "dog_wolf": ("Dog, Wolf & Fox", "كلب / ذئب / ثعلب"),
    "cat_pet": ("Cat & Small Pet", "قط / حيوان أليف"),
    "horse_mount": ("Horse, Donkey & Zebra", "حصان / حمار / حمار وحشي"),
    "farm_animal": ("Farm Animal", "حيوان المزرعة"),
    "wild_mammal": ("Wild Animal", "حيوان بري"),
    "bird": ("Bird", "طائر"),
    "marine_life": ("Fish & Sea Creature", "سمك / كائن بحري"),
    "tree": ("Tree", "شجرة"),
    "plant_foliage": ("Bush, Grass & Flower", "عشب / شجيرة / وردة"),
    "rock_cliff": ("Rock & Cliff", "صخرة / جرف"),
    "firearm": ("Firearm & Blaster", "سلاح ناري"),
    "melee_weapon": ("Melee Weapon", "سلاح أبيض"),
    "ammo_pickup": ("Ammo, Loot & Pickup", "ذخيرة / كنز"),
    "furniture": ("Furniture", "أثاث"),
    "lighting": ("Lamp & Lighting", "إضاءة ومصباح"),
    "food_kitchen": ("Food & Kitchen", "أكل ومطبخ"),
    "street_urban_prop": ("Street & Urban Prop", "قطع الشارع"),
    "industrial_prop": ("Industrial & Crate", "قطع صناعية وصناديق"),
    "medical_prop": ("Medical Prop", "أدوات طبية"),
    "building_urban": ("Urban Building", "بناية مدينة"),
    "fort_castle": ("Fort & Castle", "قلعة وحصن"),
    "place_city_street": ("City & Street Map", "ماب شارع ومدينة"),
    "place_school": ("School & Classroom Map", "ماب مدرسة وقسم"),
    "place_market_cafe": ("Market, Souk & Cafe Map", "ماب سوق ومقهى"),
    "place_indoor_stealth": ("Indoor, Hospital & Lab Map", "ماب داخلي ومختبر ومستشفى"),
    "place_medieval_dungeon": ("Dungeon, Fort & Village Map", "ماب زنزانة وقلعة وقرية"),
    "place_nature_wild": ("Forest, Desert & Snow Map", "ماب طبيعة وغابة وصحراء"),
    "place_water_pirate": ("Beach, Harbour & Sea Map", "ماب بحر وميناء وقراصنة"),
    "place_scifi_space": ("Sci-Fi & Space Map", "ماب فضاء ومختبر مستقبلي"),
    "place_sport_arcade": ("Racing, Arena & Casual Map", "ماب سباق وحلبة وترفيه"),
    "wearable_vfx": ("Wearables, VFX & Interactive", "إكسسوارات ومؤثرات وتفاعلات"),
    "modular_city_kit": ("City & Transport Kit", "طقم مدينة وطرق"),
    "modular_fantasy_kit": ("Fantasy & Medieval Kit", "طقم خيال وقرون وسطى"),
    "modular_scifi_kit": ("Sci-Fi & Space Kit", "طقم خيال علمي وفضاء"),
    "modular_game_kit": ("Gameplay & Casual Kit", "طقم ألعاب متنوعة"),
}


def classify_origin_line(d: dict) -> tuple[str, str, str, bool]:
    """Return (line_id, name_en, name_ar, rig_shared)."""
    src = str(d.get("source", ""))
    sf = str(d.get("source_file", ""))
    kind = d["kind"]
    mid = d["id"]

    if "Rocketbox" in src:
        if kind == "animals":
            return ("rocketbox_animals", "Microsoft Rocketbox Animals", "حيوانات Rocketbox الواقعية", False)
        return ("rocketbox_humanoids", "Microsoft Rocketbox Humanoids", "شخصيات Rocketbox الواقعية", True)
    if "Ultimate Animated Character Pack" in src:
        return ("quaternius_ultimate", "Quaternius Ultimate Characters", "شخصيات Quaternius الكرتونية", True)
    if "VRoid Studio" in src:
        return ("vroid_anime", "VRoid Studio Anime Line", "شخصيات VRoid الأنمي", True)
    if "KayKit" in src:
        if "Skeleton" in src:
            return ("kaykit_skeletons", "KayKit Skeletons Line", "هياكل عظمية KayKit", True)
        return ("kaykit_adventurers", "KayKit Adventurers Line", "مغامرو KayKit", True)
    if src == "RPG Characters":
        return ("quaternius_rpg", "Quaternius RPG Characters", "شخصيات RPG الكلاسيكية", True)
    if src == "Mini Characters":
        return ("kenney_mini", "Kenney Mini Characters", "شخصيات Kenney المصغرة", True)
    if src == "Blocky Characters":
        return ("kenney_blocky", "Kenney Blocky Characters", "شخصيات Kenney المكعبة", True)
    if src == "Cube Pets":
        return ("kenney_cube_pets", "Kenney Cube Pets", "حيوانات Kenney المكعبة", False)
    if "Cute Animated Monsters" in src or "Animated Monster Pack" in src:
        return ("quaternius_monsters", "Quaternius Animated Monsters", "وحوش Quaternius المتحركة", False)
    if "Animated Mech" in src or "Sci-Fi" in src or "Modular SciFi" in src:
        return ("quaternius_scifi", "Quaternius Sci-Fi & Mechs", "روبوتات وخيال علمي Quaternius", False)
    if "Farm Animals" in src or "Animated Animals" in src or "Animated Fish" in src:
        return ("quaternius_animals", "Quaternius Animated Animals", "حيوانات Quaternius المتحركة", False)
    if "Stylized Nature MegaKit" in src:
        return ("quaternius_nature", "Quaternius Stylized Nature", "طبيعة Quaternius (كرتون وأنمي)", False)
    if src == "Poly Haven":
        if kind == "nature":
            return ("polyhaven_nature", "Poly Haven Realistic Nature", "طبيعة Poly Haven الواقعية", False)
        if kind == "buildings":
            return ("polyhaven_buildings", "Poly Haven Modular Buildings", "بنايات Poly Haven الواقعية", False)
        return ("polyhaven_props", "Poly Haven PBR Props", "أثاث وقطع Poly Haven الواقعية", False)
    if "tools/cars.py" in sf:
        return ("kawakib_cars", "Kawakib Vehicle Chassis Line", "سلسلة سيارات كواكب", False)
    if "tools/blades.py" in sf:
        return ("kawakib_foliage", "Kawakib Grass & Foliage Line", "سلسلة أعشاب كواكب", False)
    if src == "Kawakib PBR Studio (v1.5)":
        return ("kawakib_pbr_wave3", "Kawakib PBR 3-Map Studio (v1.5)", "موديلات كواكب PBR بـ 3 خرائط (v1.5)", False)
    if src == "Kawakib UV procedural":
        return ("kawakib_uv_wave2", "Kawakib UV Procedural Studio (v1.4)", "موديلات كواكب الإجرائية بالـ UV", False)
    if src == "Kawakib procedural":
        return ("kawakib_procedural", "Kawakib Procedural Studio (v1.3)", "موديلات كواكب الإجرائية", False)
    if "Blender" in src or "Godot" in src:
        return ("kawakib_handcrafted", "Kawakib Handcrafted Originals", "موديلات مصنوعة يدوياً فـ كواكب", False)
    if kind == "places" and ("مكتبتنا" in src or d.get("origin") == "assembled"):
        return ("kawakib_places", "Kawakib Assembled Playable Places", "أماكن ومابات كواكب المركبة", False)
    if kind == "kits":
        auth = str(d.get("author", ""))
        if "Kenney" in auth:
            return ("kenney_kits", "Kenney Modular 3D Kits", "أطقم Kenney التركيبية", False)
        if "Quaternius" in auth:
            return ("quaternius_kits", "Quaternius Modular 3D Kits", "أطقم Quaternius التركيبية", False)
        return ("kawakib_kits", "Kawakib Custom Kits", "أطقم كواكب الخاصة", False)
    if "OpenGameArt" in src:
        return ("opengameart", "OpenGameArt Community Line", "موديلات OpenGameArt المفتوحة", False)
    return ("community_other", src or "Community Assets", src or "أصول مفتوحة أخرى", False)


def assign_concepts(d: dict) -> list[str]:
    """Assign 1-2 clean semantic concepts to a model for Cross-Style & Cross-Era matching."""
    mid = d["id"].lower()
    name = d.get("name_en", "").lower()
    kind = d["kind"]
    group = str(d.get("group", "")).lower()
    tags = set(d.get("tags", []))
    txt = f"{mid} {name} {group}"
    out = []

    if kind == "people":
        if "fps_hands" in tags or mid.startswith("hands_"):
            out.append("fps_hands")
        else:
            if re.search(r"soldier|army|marine|commando|trooper|knight|barbarian|viking|warrior|guard", txt):
                out.append("soldier_warrior")
            if re.search(r"police|cop|swat|officer|guard", txt):
                out.append("police_guard")
            if re.search(r"doctor|nurse|medic|surgeon", txt):
                out.append("medical_staff")
            if re.search(r"merchant|nomad|seller|qamis|abaya|hijab|medina", txt):
                out.append("merchant_nomad")
                if re.search(r"qamis|abaya|hijab", txt):
                    out.append("civilian_woman" if re.search(r"woman|girl|abaya|hijab", txt) else "civilian_man")
                elif re.search(r"merchant|craftsman|seller", txt):
                    out.append("worker_craftsman")
            if re.search(r"worker|carpenter|mechanic|chef|cook|firefighter|lumberjack|builder|farmer|waiter|craftsman", txt):
                out.append("worker_craftsman")
            if re.search(r"mage|wizard|witch|cleric|rogue|ranger|elf|rpg_", txt):
                out.append("mage_fantasy")
            if re.search(r"ninja|kimono|boxer|fighter|martial|samurai", txt):
                out.append("fighter_martial")
            if re.search(r"pirate|cowboy|sheriff", txt):
                out.append("pirate_adventurer")
            if re.search(r"boy|girl|kid|child|teen|student|school|uniform", txt):
                out.append("child_student")
            if re.search(r"older|elder|grand", txt):
                out.append("elder")
            if not out:
                if re.search(r"woman|female|girl|lady|dress|hijab|abaya|pink", txt):
                    out.append("civilian_woman")
                else:
                    out.append("civilian_man")
            elif out == ["child_student"]:
                if re.search(r"girl|woman", txt):
                    out.append("civilian_woman")
                elif re.search(r"boy|man", txt):
                    out.append("civilian_man")

    elif kind == "creatures":
        if re.search(r"zombie|burnt|skeleton|undead|lich", txt):
            out.append("zombie_undead")
        if re.search(r"boss|king|dragon|golem|yeti|werewolf|brute|demon|stalker|lich|spider|mimic", txt) or "boss" in tags:
            out.append("boss_monster")
        if not out:
            out.append("small_monster")

    elif kind == "machines":
        if re.search(r"drone|turret", txt):
            out.append("drone_turret")
        else:
            out.append("robot_mech")

    elif kind == "vehicles":
        if "wreck" in txt or "covered" in txt:
            out.append("vehicle_wreck")
        elif re.search(r"police|ambulance|fire_truck", txt):
            out.append("emergency_vehicle")
            out.append("car_civilian")
        elif re.search(r"ship|boat|yacht", txt):
            out.append("boat_ship")
        elif re.search(r"plane|heli|train|metro|aircraft", txt):
            out.append("aircraft_rail")
        elif re.search(r"motor|scooter|bike", txt):
            out.append("two_wheeler")
        else:
            out.append("car_civilian")

    elif kind == "animals":
        if re.search(r"dog|wolf|fox|beagle|shepherd|husky", txt):
            out.append("dog_wolf")
        elif re.search(r"cat|kitten|rabbit|bunny", txt):
            out.append("cat_pet")
        elif re.search(r"horse|donkey|zebra|pony|camel", txt):
            out.append("horse_mount")
        elif re.search(r"shark|dolphin|fish|piranha|whale|octopus|crab|turtle", txt) or "marine" in tags:
            out.append("marine_life")
        elif re.search(r"bird|eagle|crow|sparrow|chicken|hen|rooster|duck|goose|owl|parrot|penguin", txt) or "bird" in tags:
            out.append("bird")
        elif re.search(r"cow|bull|sheep|goat|pig|llama", txt):
            out.append("farm_animal")
        else:
            out.append("wild_mammal")

    elif kind == "nature":
        if re.search(r"tree|pine|fir|oak|olive|savanna|quiver|sakura|palm|birch|willow|stump|log", txt):
            out.append("tree")
        elif re.search(r"rock|cliff|stone|canyon|boulder", txt):
            out.append("rock_cliff")
        else:
            out.append("plant_foliage")

    elif kind == "props":
        if re.search(r"pistol|rifle|gun|shotgun|blaster", txt):
            out.append("firearm")
        elif re.search(r"ammo|grenade|magazine|chest|coin|key|medkit", txt):
            out.append("ammo_pickup")
        elif re.search(r"sword|axe|machete|bat$|mace|hammer|katana|shield|knife|crowbar|cannon", txt):
            out.append("melee_weapon")
        elif re.search(r"lamp|lantern|light|candle|torch|chandelier|flashlight", txt):
            out.append("lighting")
        elif re.search(r"apple|banana|bread|onion|potato|lemon|lime|pear|avocado|pomegranate|tea|kettle|pan|pot|coffee|food|cup|plate", txt):
            out.append("food_kitchen")
        elif re.search(r"wheelchair|extinguisher|medkit|hospital", txt):
            out.append("medical_prop")
        elif re.search(r"chair|table|sofa|bed|desk|cabinet|shelf|bookshelf|drawer|bench|stool|clock|tv|mirror|chalkboard|school|book|vase|carpet|rug", txt):
            out.append("furniture")
        elif re.search(r"barrel|crate|pipe|duct|vent|generator|pallet|crane|ladder|fire_escape|shutter|fence|sandbag|tyre|jerrycan", txt):
            out.append("industrial_prop")
        else:
            out.append("street_urban_prop")

    elif kind == "buildings":
        if "fort" in txt:
            out.append("fort_castle")
        else:
            out.append("building_urban")

    elif kind == "places":
        if mid in ("place_classroom", "place_anime_school", "place_anime_class"):
            out.append("place_school")
        elif mid in ("place_souk", "place_market", "place_shop", "place_anime_cafe"):
            out.append("place_market_cafe")
        elif mid in ("place_street", "place_metro", "place_town", "place_anime_street", "place_anime_station", "place_petrol", "place_park"):
            out.append("place_city_street")
        elif mid in ("place_lab", "place_station"):
            out.append("place_scifi_space")
            if mid == "place_lab":
                out.append("place_indoor_stealth")
        elif mid in ("place_house", "place_hospital", "place_prison", "place_office", "place_workshop"):
            out.append("place_indoor_stealth")
        elif mid in ("place_dungeon", "place_fort", "place_siege", "place_village", "place_graveyard", "place_defence"):
            out.append("place_medieval_dungeon")
        elif mid in ("place_harbour", "place_beach", "place_pirates", "place_seabed"):
            out.append("place_water_pirate")
        elif mid in ("place_forest", "place_canyon", "place_country", "place_snowpass", "place_snow", "place_farm"):
            out.append("place_nature_wild")
        else:
            out.append("place_sport_arcade")

    elif kind == "kits":
        if mid in ("wear", "effects", "interactive"):
            out.append("wearable_vfx")
        elif mid in ("guns", "blasters"):
            out.append("firearm")
        elif mid in ("rpg_items",):
            out.append("melee_weapon")
        elif mid in ("cars", "toy_cars", "racing"):
            out.append("car_civilian")
        elif mid in ("boats", "old_ships", "pirate"):
            out.append("boat_ship")
        elif mid in ("space", "space_station", "scifi", "scifi_things", "spaceships"):
            out.append("modular_scifi_kit")
        elif mid in ("castle", "dungeon", "village", "cave", "fantasy_town", "fantasy_props", "retro_medieval", "graveyard"):
            out.append("modular_fantasy_kit")
        elif mid in ("city_commercial", "city_industrial", "city_roads", "city_suburban", "building", "buildings", "retro_urban", "transport", "trains", "anime_town", "anime_props"):
            out.append("modular_city_kit")
        elif mid in ("sea_floor",):
            out.append("place_water_pirate")
        elif mid in ("food", "shop", "interior"):
            out.append("furniture")
        else:
            out.append("modular_game_kit")

    return list(dict.fromkeys(out))


def infer_derivation_edge(parent_id: str, child_d: dict, parent_d: dict) -> str:
    cid = child_d["id"].lower()
    if cid.startswith("hands_"):
        return "fps_hands"
    if "wreck" in cid:
        return "wrecked"
    if "zombie" in cid and "zombie" not in parent_id:
        return "zombified"
    if re.search(r"boss|king", cid):
        return "boss_upgrade"
    if re.search(r"burnt|demon|stalker|brute", cid):
        return "horror_variant"
    if re.search(r"police|ambulance|fire_truck", cid):
        return "emergency_variant"
    if child_d["style"] != parent_d["style"] or child_d["era"] != parent_d["era"] or re.search(r"sakura|autumn|glow|moon|old_", cid):
        return "style_reskin"
    if child_d["kind"] == "animals" and cid in ("wolf", "boar", "zebra", "crow", "toon_fox"):
        return "species_variant"
    if re.search(r"dark|green|white|blue|rose|ochre|brick|rust|graffiti|broken|small|wide|flat|tall|horse_white", cid):
        return "color_variant"
    if child_d["kind"] in ("props", "buildings"):
        return "modular_part"
    return "variant"


def choose_group_root(members: list[dict]) -> dict:
    """Pick the most canonical base model in a shared-source_file family."""
    def rank(d: dict):
        mid = d["id"].lower()
        is_changed = 1 if d.get("origin") == "changed_from_ours" else 0
        # Explicitly prefer base zombie_man / zombie_doctor / zombie_office over horror/runner derivations
        is_horror_child = 1 if re.search(r"runner|stalker|demon|burnt|brute", mid) else 0
        is_derived_name = 1 if (
            mid.startswith("hands_")
            or "wreck" in mid
            or "zombie" in mid
            or re.search(r"boss|king|dark|green|rust|graffiti|broken|sakura|autumn|glow|moon", mid)
        ) else 0
        is_non_human_base = 1 if mid in ("wolf", "boar", "zebra", "crow", "horse_white", "toon_fox") else 0
        return (is_changed, is_horror_child, is_derived_name, is_non_human_base, len(mid), mid)

    return sorted(members, key=rank)[0]


def main() -> None:
    idx = json.load(open(os.path.join(ML, "index.json"), encoding="utf-8"))
    models = {}
    for path in idx:
        d = json.load(open(os.path.join(ML, path, "model.json"), encoding="utf-8"))
        d["_path"] = path
        models[d["id"]] = d

    # 1. Assign origin lines & concepts
    lines = {}
    line_members = defaultdict(list)
    model_line = {}
    model_concepts = {}
    concept_members = defaultdict(list)

    for mid, d in models.items():
        lid, len_en, len_ar, rig_shared = classify_origin_line(d)
        model_line[mid] = lid
        line_members[lid].append(mid)
        if lid not in lines:
            lines[lid] = {
                "id": lid,
                "name_en": len_en,
                "name_ar": len_ar,
                "rig_shared": rig_shared,
                "styles": set(),
                "eras": set(),
                "kinds": set(),
            }
        lines[lid]["styles"].add(d["style"])
        lines[lid]["eras"].add(d["era"])
        lines[lid]["kinds"].add(d["kind"])

        cids = assign_concepts(d)
        model_concepts[mid] = cids
        for c in cids:
            concept_members[c].append(mid)

    # 2. Detect true Parent -> Child derivation edges
    parent_of = {}  # child_id -> (parent_id, rel)
    children_of = defaultdict(list)  # parent_id -> [{id, rel}]

    # 2a. Exact shared source_file families (excluding mega-script kits/cars handled separately)
    by_sf = defaultdict(list)
    for mid, d in models.items():
        sf = str(d.get("source_file", "")).strip()
        if sf and sf not in ("tools/cars.py", "tools/own_kits.py"):
            by_sf[sf].append(d)

    for sf, group in by_sf.items():
        if len(group) < 2:
            continue
        root = choose_group_root(group)
        rid = root["id"]
        for d in group:
            if d["id"] == rid:
                continue
            rel = infer_derivation_edge(rid, d, root)
            parent_of[d["id"]] = (rid, rel)
            children_of[rid].append({"id": d["id"], "rel": rel})

    # 2b. Explicit car chassis & wreck & emergency derivations
    car_pairs = [
        ("car_hatch", "car_hatch_wreck", "wrecked"),
        ("car_sedan", "car_sedan_wreck", "wrecked"),
        ("car_pickup", "car_pickup_wreck", "wrecked"),
        ("car_van", "car_van_wreck", "wrecked"),
        ("car_bus", "car_bus_wreck", "wrecked"),
        ("car_sedan", "car_police", "emergency_variant"),
        ("car_van", "car_ambulance", "emergency_variant"),
        ("car_bus", "car_fire_truck", "emergency_variant"),
    ]
    for pid, cid, rel in car_pairs:
        if pid in models and cid in models and cid not in parent_of:
            parent_of[cid] = (pid, rel)
            children_of[pid].append({"id": cid, "rel": rel})

    # 2c. Place assembly edges (assembled_from & reverse used_in_places)
    assembled_from = {}
    used_in_places = defaultdict(list)
    for mid, d in models.items():
        if d["kind"] == "places":
            deps = []
            for u in d.get("uses", []):
                if u in models and u not in deps:
                    deps.append(u)
                    used_in_places[u].append(mid)
            for k in d.get("kits", []):
                if k in models and k not in deps:
                    deps.append(k)
                    used_in_places[k].append(mid)
            if deps:
                assembled_from[mid] = deps

    # 3. Build concept Style x Era matrices
    concepts_out = {}
    for cid, (en, ar) in CONCEPT_META.items():
        mids = sorted(concept_members.get(cid, []))
        if not mids:
            continue
        matrix = defaultdict(lambda: defaultdict(list))
        for m in mids:
            dm = models[m]
            matrix[dm["style"]][dm["era"]].append(m)
        concepts_out[cid] = {
            "id": cid,
            "name_en": en,
            "name_ar": ar,
            "count": len(mids),
            "members": mids,
            "matrix": {st: dict(eras) for st, eras in matrix.items()},
        }

    # 4. Build per-model neighborhood graph
    nodes = {}
    for mid, d in models.items():
        lid = model_line[mid]
        cids = model_concepts[mid]
        my_style = d["style"]
        my_era = d["era"]
        my_kind = d["kind"]

        # Same-line siblings (prioritize same kind, then shared concepts, then closest height)
        sibs = []
        for s in line_members[lid]:
            if s == mid:
                continue
            ds = models[s]
            score = 0
            if ds["kind"] == my_kind:
                score += 4
            if set(model_concepts[s]) & set(cids):
                score += 3
            if ds["era"] == my_era:
                score += 1
            sibs.append((-score, abs(float(ds.get("height", 0)) - float(d.get("height", 0))), s))
        sibs.sort()
        same_line = [s for _, _, s in sibs[:18]]

        # Cross-world / Cross-style twins (same concept in OTHER styles)
        cross_style = defaultdict(list)
        cross_era = defaultdict(list)
        for c in cids:
            for other in concept_members[c]:
                if other == mid:
                    continue
                do = models[other]
                if do["style"] != my_style:
                    if other not in cross_style[do["style"]]:
                        cross_style[do["style"]].append(other)
                if do["era"] != my_era and do["era"] != "any":
                    if other not in cross_era[do["era"]]:
                        cross_era[do["era"]].append(other)

        # Sort cross_style & cross_era cleanly (prefer same era for cross_style, same style for cross_era, animated first)
        for st in list(cross_style.keys()):
            cross_style[st].sort(key=lambda x: (0 if models[x]["era"] == my_era else 1, -len(models[x].get("clips", {})), x))
            cross_style[st] = cross_style[st][:10]
        for er in list(cross_era.keys()):
            cross_era[er].sort(key=lambda x: (0 if models[x]["style"] == my_style else 1, -len(models[x].get("clips", {})), x))
            cross_era[er] = cross_era[er][:10]

        # Version history summary
        vers = []
        for v in d.get("versions", []):
            vers.append({
                "label": str(v.get("label", "")),
                "date": str(v.get("date", "")),
                "tris": int(v.get("tris", 0)),
                "vram_mb": round(float(v.get("vram", {}).get("total", 0)) / 1048576.0, 2),
                "changes": len(v.get("changes", [])),
            })

        p_info = parent_of.get(mid)
        node = {
            "line": lid,
            "concepts": cids,
            "parent": p_info[0] if p_info else "",
            "parent_rel": p_info[1] if p_info else "",
            "children": sorted(children_of.get(mid, []), key=lambda x: x["id"]),
            "same_line": same_line,
            "cross_style": dict(cross_style),
            "cross_era": dict(cross_era),
            "versions": vers,
        }
        if mid in assembled_from:
            node["assembled_from"] = assembled_from[mid]
        if mid in used_in_places:
            node["used_in_places"] = sorted(used_in_places[mid])
        nodes[mid] = node

    # 5. Finalize origin lines with root trees
    lines_out = {}
    for lid, info in sorted(lines.items(), key=lambda kv: -len(line_members[kv[0]])):
        members = sorted(line_members[lid])
        roots = [m for m in members if m not in parent_of or model_line.get(parent_of[m][0]) != lid]
        lines_out[lid] = {
            "id": lid,
            "name_en": info["name_en"],
            "name_ar": info["name_ar"],
            "rig_shared": info["rig_shared"],
            "count": len(members),
            "styles": sorted(info["styles"]),
            "eras": sorted(info["eras"]),
            "kinds": sorted(info["kinds"]),
            "roots": roots,
        }

    out = {
        "version": APP_VERSION,
        "model_count": len(nodes),
        "line_count": len(lines_out),
        "concept_count": len(concepts_out),
        "derivation_edges": len(parent_of),
        "relations": RELATIONS,
        "lines": lines_out,
        "concepts": concepts_out,
        "nodes": nodes,
    }
    out_path = os.path.join(ML, "lineage.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))

    kb = os.path.getsize(out_path) / 1024.0
    cross_style_cov = sum(1 for n in nodes.values() if n["cross_style"])
    cross_era_cov = sum(1 for n in nodes.values() if n["cross_era"])
    print(f"Built lineage graph: {len(nodes)} models, {len(lines_out)} origin lines, {len(concepts_out)} concepts, {len(parent_of)} parent->child edges -> lineage.json ({kb:.1f} KB)")
    print(f"Coverage: {cross_style_cov}/{len(nodes)} have cross-world style twins | {cross_era_cov}/{len(nodes)} have cross-era evolutions | {len(used_in_places)} models linked to places")


if __name__ == "__main__":
    main()
