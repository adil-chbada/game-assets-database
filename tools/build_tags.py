#!/usr/bin/env python3
"""Generates structured, AI-friendly semantic tags for every Kawakib model
and builds the master inverted index at model_library/tags.json.

Preserves any manual `custom_tags` array inside individual `model.json` files.

Usage:
  python3 tools/build_tags.py
"""
import json
import os
import re
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
APP_VERSION = json.load(open(os.path.join(ROOT, "kawakib.config.json"), encoding="utf-8"))["version"]

TAXONOMY = {
    "style": ["realistic", "cartoon", "anime"],
    "era": ["past", "present", "future", "any"],
    "kind": [
        "people", "animals", "creatures", "machines", "vehicles",
        "props", "buildings", "nature", "kits", "places",
    ],
    "genre": [
        "action", "zombie", "fps", "survival", "horror", "rpg", "fantasy",
        "platformer", "racing", "driving", "open_world", "city", "strategy",
        "tower_defense", "farming", "management", "fighting", "sports",
        "board_game", "space", "scifi", "pirate", "underwater", "story",
        "education", "casual", "stealth",
    ],
    "role": [
        "hero", "npc", "enemy", "boss", "undead", "monster", "civilian",
        "worker", "military", "police", "medical", "child", "elder",
        "wildlife", "farm_animal", "pet", "marine", "bird", "robot", "mech",
        "drone", "alien", "vehicle", "drivable", "wreck", "ship", "weapon",
        "firearm", "melee", "wearable", "vfx", "food", "furniture", "lighting",
        "pickup", "playable_map", "modular_kit", "fps_hands",
    ],
    "biome": [
        "urban", "indoor", "forest", "desert", "snow", "winter", "beach",
        "ocean", "medieval", "dungeon", "castle", "graveyard", "school",
        "hospital", "market", "industrial", "space_station", "arena",
    ],
    "capability": [
        "animated", "walkable", "combat", "can_shoot", "can_melee", "can_jump",
        "can_sit", "can_talk", "can_fly", "can_swim", "customizable",
        "hair_dye", "blinks", "paintable", "cc0", "mit", "mobile_friendly",
        "low_poly",
    ],
}

# Arabic `games` prose keyword -> normalized English genre tags
AR_GENRES = {
    "الأكشن": ["action"],
    "الزومبي": ["zombie", "horror", "action"],
    "الرعب": ["horror"],
    "البقاء": ["survival"],
    "المغامرة": ["rpg", "fantasy"],
    "السياقة": ["driving", "racing"],
    "السباق": ["racing", "driving"],
    "العالم المفتوح": ["open_world", "city"],
    "المدينة": ["city", "open_world"],
    "التسلل": ["stealth", "action"],
    "القصة": ["story"],
    "التعليم": ["education", "story"],
    "القراصنة": ["pirate"],
    "الدفاع": ["tower_defense", "strategy"],
    "الحرب": ["action", "strategy"],
    "الفلاحة": ["farming", "management"],
    "المحاكاة": ["management"],
    "القفز": ["platformer"],
    "القتال": ["fighting", "action"],
    "الرياضة": ["sports"],
    "الفضاء": ["space", "scifi"],
    "الألغاز": ["casual", "board_game"],
    "ألعاب الدراري": ["casual", "platformer"],
    "الهروب": ["horror", "stealth"],
    "المطاردة": ["action", "driving"],
}

GROUP_TAGS = {
    "vehicles": ["vehicle", "driving", "city"],
    "street": ["urban", "city", "open_world"],
    "market": ["market", "urban", "management"],
    "food": ["food", "survival", "management"],
    "kitchen": ["indoor", "food", "management"],
    "decor": ["indoor", "story"],
    "industrial": ["industrial", "urban", "survival"],
    "furniture": ["furniture", "indoor", "story"],
    "lights": ["lighting", "horror", "indoor"],
    "weapons": ["weapon", "action", "combat"],
    "air": ["bird", "wildlife", "survival"],
    "city": ["urban", "city", "open_world"],
    "fort": ["castle", "medieval", "rpg", "fantasy"],
    "rocks": ["survival", "nature"],
    "plants": ["survival", "forest"],
    "martial": ["fighting", "action", "hero"],
    "pirates": ["pirate", "hero", "rpg"],
    "west": ["action", "story"],
    "fantasy": ["fantasy", "rpg", "hero"],
    "old times": ["medieval", "story", "rpg"],
    "work": ["worker", "civilian", "npc", "city"],
    "army": ["military", "fps", "action", "strategy"],
    "town": ["civilian", "npc", "city", "open_world"],
    "undead": ["undead", "zombie", "horror", "enemy", "action"],
    "land": ["wildlife", "survival"],
    "water": ["marine", "underwater", "ocean"],
    "cube": ["casual", "low_poly"],
    "mini": ["casual", "low_poly"],
    "block": ["casual", "low_poly"],
    "boss": ["boss", "enemy", "rpg", "fantasy", "action"],
    "hands": ["fps_hands", "fps", "action"],
    "nature": ["forest", "survival"],
    "building": ["urban", "city"],
    "racing": ["racing", "driving"],
    "park": ["casual", "city"],
    "sport": ["sports"],
    "puzzle": ["casual"],
    "platformer": ["platformer", "casual"],
    "strategy": ["strategy", "tower_defense"],
    "factory": ["industrial", "strategy", "management"],
    "prototype": ["casual", "platformer"],
    "survival": ["survival"],
    "horror": ["horror", "graveyard"],
    "winter": ["winter", "snow"],
    "castle": ["castle", "medieval", "rpg", "fantasy"],
    "village": ["medieval", "rpg", "fantasy"],
    "dungeon": ["dungeon", "rpg", "fantasy", "horror"],
    "pirate": ["pirate", "ocean", "beach"],
    "space": ["space", "scifi", "space_station"],
    "farm": ["farming", "management"],
    "items": ["pickup", "rpg", "fantasy"],
    "board": ["board_game", "casual"],
    "sea": ["underwater", "ocean", "pirate"],
    "wear": ["wearable", "rpg", "customizable"],
    "effects": ["vfx", "action", "rpg"],
    "places": ["playable_map"],
}


def compute_tags(d: dict, kit_pieces: list[str]) -> list[str]:
    tags = set()
    mid = d["id"].lower()
    name_en = d.get("name_en", "").lower()
    kind = d["kind"]
    style = d["style"]
    era = d["era"]
    group = d.get("group", "").lower()
    clips = set(d.get("clips", {}).keys())
    text = f"{mid} {name_en} {group}"

    # Base dimensions
    tags.update([style, era, kind])

    # Licence
    lic = d.get("licence", "").lower()
    if "cc0" in lic or "ديالنا" in lic:
        tags.add("cc0")
    if "mit" in lic:
        tags.add("mit")

    # Group mapping
    if group in GROUP_TAGS:
        tags.update(GROUP_TAGS[group])

    # Arabic games prose mapping
    games_str = str(d.get("games", ""))
    for ar, gtags in AR_GENRES.items():
        if ar in games_str:
            tags.update(gtags)

    # Era-derived defaults
    if era == "past":
        tags.add("medieval")
    elif era == "future":
        tags.update(["scifi", "space"])

    # Kind-specific & semantic rules
    if kind == "people":
        if group != "hands":
            tags.update(["hero", "npc"])
        if style == "anime":
            tags.update(["story", "education", "rpg"])
        if re.search(r"soldier|army|guard|marine|commando|trooper", text):
            tags.update(["military", "fps", "action", "strategy"])
        if re.search(r"police|cop|swat|officer", text):
            tags.update(["police", "fps", "action", "city"])
        if re.search(r"doctor|nurse|medic|surgeon|patient", text):
            tags.update(["medical", "hospital", "story", "city"])
        if re.search(r"worker|carpenter|mechanic|chef|cook|firefighter|lumberjack|builder|farmer|waiter|seller|merchant|craftsman|nomad", text):
            tags.update(["worker", "civilian", "city", "management"])
        if re.search(r"merchant|nomad|medina", text):
            tags.update(["market", "desert", "rpg", "story"])
        if re.search(r"boy|girl|kid|child|teen|student", text):
            tags.update(["child", "story", "education", "school"])
        if re.search(r"old|elder|grand", text):
            tags.update(["elder", "civilian", "story"])
        if re.search(r"knight|mage|wizard|witch|barbarian|ranger|rogue|cleric|viking|elf|rpg_|archer|samurai", text):
            tags.update(["rpg", "fantasy", "medieval", "combat"])
        if re.search(r"ninja|kimono|boxer|fighter|martial", text):
            tags.update(["fighting", "action", "combat"])
        if re.search(r"pirate", text):
            tags.update(["pirate", "ocean", "rpg"])
        if re.search(r"sport|tracksuit|athlete|player", text):
            tags.update(["sports"])
        if re.search(r"hands_|fps_arms", text):
            tags.update(["fps_hands", "fps", "action"])
            tags.discard("npc")
        if style == "realistic" and group != "hands" and not re.search(r"boy|girl|child|kid", text):
            tags.update(["civilian", "city", "open_world", "survival", "story"])
        if style == "cartoon" and era == "present":
            tags.update(["platformer", "casual"])

    elif kind == "creatures":
        tags.update(["enemy", "monster", "action", "combat"])
        if re.search(r"zombie|burnt|skeleton|undead|lich", text):
            tags.update(["zombie", "undead", "horror", "survival"])
        if re.search(r"stalker|brute|demon|ghost|bat|spider|werewolf|mimic", text):
            tags.update(["horror"])
        if re.search(r"dragon|slime|ogre|skeleton|demon|goblin|spider|golem|werewolf|lich|mimic", text):
            tags.update(["rpg", "fantasy", "dungeon"])
        if re.search(r"alien", text):
            tags.update(["alien", "scifi", "space"])
        if re.search(r"boss|king|golem|lich", text) or group == "boss":
            tags.add("boss")
        if style == "cartoon":
            tags.add("tower_defense")

    elif kind == "animals":
        if re.search(r"cow|bull|sheep|goat|pig|hog|horse|donkey|chicken|hen|rooster|duck|goose|llama", text):
            tags.update(["farm_animal", "farming", "survival"])
        if re.search(r"dog|cat|beagle|shepherd|pet_", text):
            tags.update(["pet", "city", "story"])
        if re.search(r"wolf|deer|fox|boar|zebra|camel|eagle|crow|sparrow|giraffe|elephant|bear", text):
            tags.update(["wildlife", "survival", "forest"])
        if re.search(r"shark|dolphin|fish|piranha|whale|octopus|crab|turtle", text) or group == "water":
            tags.update(["marine", "underwater", "ocean"])
        if re.search(r"eagle|crow|sparrow|bird|rooster|hen|duck|goose", text) or d.get("flies"):
            tags.add("bird")
        if re.search(r"camel|zebra", text):
            tags.add("desert")

    elif kind == "machines":
        tags.update(["robot", "scifi", "space", "action", "enemy"])
        if "mech" in text:
            tags.update(["mech", "combat", "hero"])
        if "drone" in text:
            tags.add("drone")
        if "turret" in text:
            tags.update(["tower_defense", "strategy", "fps"])
        if "friend" in text:
            tags.update(["hero", "npc"])

    elif kind == "vehicles":
        tags.add("vehicle")
        if "wreck" in text or "covered" in text:
            tags.update(["wreck", "zombie", "horror", "survival", "urban"])
        elif re.search(r"ship|boat", text):
            tags.update(["ship", "pirate", "ocean"])
        elif re.search(r"plane|aircraft|jet|shuttle", text):
            tags.update(["can_fly", "action", "open_world"])
        elif re.search(r"hover|rover", text):
            tags.update(["scifi", "space", "driving", "racing", "drivable"])
        elif re.search(r"cart", text):
            tags.update(["medieval", "market", "rpg"])
        elif re.search(r"train|metro", text):
            tags.update(["urban", "city", "open_world"])
        else:
            tags.update(["driving", "racing", "open_world", "city", "urban"])
            if d.get("paint") is not None:
                tags.update(["drivable", "paintable"])

    elif kind == "props":
        if re.search(r"pistol|rifle|gun|shotgun|blaster|plasma", text):
            tags.update(["weapon", "firearm", "fps", "action", "zombie", "survival"])
        if re.search(r"ammo|grenade|magazine", text):
            tags.update(["pickup", "fps", "action", "zombie", "survival"])
            tags.discard("weapon")
        if re.search(r"sword|axe|machete|bat$|mace|hammer|katana|shield|knife|crowbar|cannon|blade", text):
            tags.update(["weapon", "melee", "action", "rpg", "fighting"])
        if re.search(r"lamp|lantern|light|candle|torch|chandelier|flashlight", text):
            tags.update(["lighting", "horror", "indoor"])
        if re.search(r"apple|banana|bread|onion|potato|lemon|lime|pear|avocado|pomegranate|tea|kettle|pan|pot", text):
            tags.update(["food", "survival", "management"])
        if re.search(r"chair|table|sofa|bed|desk|cabinet|shelf|bookshelf|drawer|bench|stool|clock|tv|mirror", text):
            tags.update(["furniture", "indoor", "story"])
        if re.search(r"barrier|crate|fence|barrel|sandbag|hydrant|trash|cone|sign|utility|generator|tyre", text):
            tags.update(["urban", "city", "fps", "survival", "zombie"])
        if re.search(r"medkit|wheelchair|extinguisher", text):
            tags.update(["medical", "hospital", "survival"])
        if re.search(r"chest|coin|book|vase|jug|statue", text):
            tags.update(["rpg", "fantasy", "pickup"])
        if re.search(r"school|chalkboard", text):
            tags.update(["school", "education"])

    elif kind == "buildings":
        tags.update(["urban", "city", "open_world"])
        if "fort" in text:
            tags.update(["castle", "medieval", "rpg", "fantasy"])
            tags.discard("city")
        if re.search(r"factory|warehouse", text):
            tags.update(["industrial", "survival", "fps"])

    elif kind == "nature":
        tags.add("survival")
        if re.search(r"fir|pine|olive|fern|moss|log|stump|branch|forest|oak|tree|bush|grass|flower|daisy|dandelion", text):
            tags.add("forest")
        if re.search(r"savanna|quiver|canyon|desert|cactus|sand", text):
            tags.add("desert")
        if re.search(r"coast|shore|beach", text):
            tags.add("beach")
        if re.search(r"sakura|anime", text):
            tags.update(["story", "rpg"])
        if re.search(r"glow|moon", text):
            tags.update(["scifi", "space"])

    elif kind == "kits":
        tags.add("modular_kit")
        if mid == "wear":
            tags.update(["wearable", "customizable", "rpg", "action", "story"])
        elif mid == "effects":
            tags.update(["vfx", "action", "fps", "rpg", "horror", "racing"])
        elif mid == "guns":
            tags.update(["weapon", "firearm", "fps", "action", "zombie"])
        elif mid == "blasters":
            tags.update(["weapon", "firearm", "scifi", "space", "fps"])
        elif mid == "rpg_items":
            tags.update(["pickup", "weapon", "rpg", "fantasy"])
        elif mid in ("anime_town", "anime_props"):
            tags.update(["urban", "school", "indoor", "story", "education", "furniture"])
        elif mid == "interactive":
            tags.update(["pickup", "dungeon", "rpg", "action", "platformer"])
        elif mid in ("cars", "toy_cars", "racing"):
            tags.update(["vehicle", "driving", "racing"])
        elif mid in ("boats", "old_ships", "pirate"):
            tags.update(["ship", "pirate", "ocean"])
        elif mid == "sea_floor":
            tags.update(["underwater", "ocean"])
        elif mid in ("space", "space_station", "scifi", "scifi_things", "spaceships"):
            tags.update(["space", "scifi", "space_station"])
        elif mid in ("castle", "dungeon", "village", "cave", "fantasy_town", "fantasy_props", "retro_medieval"):
            tags.update(["rpg", "fantasy", "medieval"])
            if mid == "dungeon":
                tags.add("dungeon")
            if mid == "castle":
                tags.add("castle")
        elif mid == "graveyard":
            tags.update(["horror", "graveyard", "zombie"])
        elif mid in ("city_commercial", "city_industrial", "city_roads", "city_suburban", "building", "buildings", "retro_urban", "transport", "trains"):
            tags.update(["urban", "city", "open_world"])
        elif mid in ("platformer", "prototype"):
            tags.update(["platformer", "pickup"])
        elif mid in ("tower_defense", "turrets", "hexagon"):
            tags.update(["tower_defense", "strategy"])
        elif mid == "factory":
            tags.update(["industrial", "strategy", "management"])
        elif mid in ("crops", "survival"):
            tags.update(["farming", "survival"])
        elif mid in ("food", "shop", "interior"):
            tags.update(["management", "indoor", "food" if mid == "food" else "furniture"])
        elif mid in ("sports", "minigolf", "skate"):
            tags.add("sports")
        elif mid == "board_games":
            tags.update(["board_game", "casual"])
        elif mid in ("arcade", "coaster", "marble"):
            tags.add("casual")
        elif mid == "holiday":
            tags.update(["winter", "snow"])

    elif kind == "places":
        tags.add("playable_map")
        place_map = {
            "place_souk": ["market", "medieval", "urban", "action", "zombie", "rpg", "story"],
            "place_street": ["urban", "city", "open_world", "action", "zombie", "fps", "driving"],
            "place_house": ["indoor", "horror", "zombie", "stealth", "story"],
            "place_metro": ["indoor", "urban", "horror", "zombie", "fps", "stealth"],
            "place_workshop": ["industrial", "indoor", "action", "zombie", "survival"],
            "place_hospital": ["hospital", "medical", "indoor", "horror", "zombie", "stealth", "story"],
            "place_market": ["market", "indoor", "management", "zombie", "story"],
            "place_prison": ["indoor", "stealth", "horror", "action", "zombie"],
            "place_petrol": ["urban", "driving", "survival", "zombie", "action"],
            "place_office": ["indoor", "urban", "stealth", "story", "action"],
            "place_classroom": ["school", "indoor", "education", "story"],
            "place_fort": ["castle", "medieval", "rpg", "fantasy", "action"],
            "place_harbour": ["beach", "ocean", "pirate", "medieval", "rpg"],
            "place_forest": ["forest", "survival", "horror", "rpg"],
            "place_canyon": ["desert", "survival", "driving", "racing", "action"],
            "place_beach": ["beach", "ocean", "survival", "pirate"],
            "place_snowpass": ["snow", "winter", "survival", "driving"],
            "place_country": ["forest", "driving", "racing", "survival", "open_world"],
            "place_ring": ["arena", "indoor", "fighting", "sports"],
            "place_anime_street": ["urban", "story", "rpg"],
            "place_anime_school": ["school", "story", "education", "fighting"],
            "place_anime_class": ["school", "indoor", "story", "education"],
            "place_anime_cafe": ["indoor", "story", "management", "food", "urban"],
            "place_anime_station": ["urban", "story", "city", "action"],
            "place_lab": ["indoor", "scifi", "space_station", "fps", "horror", "stealth"],
            "place_dungeon": ["dungeon", "indoor", "rpg", "fantasy", "horror"],
            "place_siege": ["castle", "medieval", "rpg", "fantasy", "strategy"],
            "place_village": ["medieval", "rpg", "fantasy", "story"],
            "place_graveyard": ["graveyard", "horror", "zombie", "rpg"],
            "place_pirates": ["pirate", "beach", "ocean", "rpg"],
            "place_station": ["space_station", "space", "scifi", "fps", "indoor"],
            "place_platformer": ["platformer", "casual"],
            "place_race": ["racing", "driving", "arena"],
            "place_defence": ["tower_defense", "strategy"],
            "place_farm": ["farming", "management"],
            "place_shop": ["market", "indoor", "management"],
            "place_town": ["urban", "city", "open_world", "casual"],
            "place_park": ["casual", "city"],
            "place_arcade": ["indoor", "casual"],
            "place_pitch": ["sports", "arena"],
            "place_snow": ["snow", "winter", "survival"],
            "place_seabed": ["underwater", "ocean", "survival"],
        }
        tags.update(place_map.get(mid, []))

    # Animation & capability tags
    if clips:
        tags.add("animated")
    if clips & {"walk", "walk_fast", "run", "sprint", "trot"}:
        tags.add("walkable")
    if clips & {"attack", "attack_chop", "attack_spin", "attack_fast", "punch", "kick", "bite", "pistol_shoot", "shoot", "cast", "cast_shoot"}:
        tags.add("combat")
    if clips & {"pistol_aim", "pistol_shoot", "shoot"}:
        tags.add("can_shoot")
    if clips & {"attack", "attack_chop", "attack_spin", "attack_fast", "punch", "kick", "bite"}:
        tags.add("can_melee")
    if clips & {"jump", "jump_start", "jump_air"}:
        tags.add("can_jump")
    if clips & {"sit", "sit_floor", "sit_down"}:
        tags.add("can_sit")
    if clips & {"talk", "wave", "cheer", "phone"}:
        tags.add("can_talk")
    if "fly" in clips or d.get("flies"):
        tags.add("can_fly")
    if "swim" in clips:
        tags.add("can_swim")
    if d.get("hair") is True:
        tags.update(["hair_dye", "customizable"])
    if d.get("face_shapes"):
        tags.add("blinks")
    if kind in ("people", "creatures") and clips:
        tags.add("customizable")
    if d.get("paint") is not None:
        tags.add("paintable")

    # Performance capability tags
    last = d["versions"][-1] if d.get("versions") else {}
    tris = int(last.get("tris", 0))
    vram_mb = float(last.get("vram", {}).get("total", 0)) / 1048576.0
    if kind not in ("kits", "places"):
        if tris <= 3000:
            tags.add("low_poly")
        if tris <= 6000 and vram_mb <= 1.8:
            tags.add("mobile_friendly")

    # Preserve any manual custom_tags
    for ct in d.get("custom_tags", []):
        ct = str(ct).strip().lower().replace(" ", "_")
        if ct:
            tags.add(ct)

    # Filter out unknown stray values only if empty
    return sorted(t for t in tags if t)


def main() -> None:
    idx = json.load(open(os.path.join(ML, "index.json"), encoding="utf-8"))
    by_tag = defaultdict(list)
    catalog = {}
    all_tags = set()

    for path in idx:
        mj = os.path.join(ML, path, "model.json")
        d = json.load(open(mj, encoding="utf-8"))
        mid = d["id"]
        kit_pieces = []
        if d["kind"] == "kits":
            kj = os.path.join(ML, path, "kit.json")
            if os.path.isfile(kj):
                kd = json.load(open(kj, encoding="utf-8"))
                kit_pieces = [p["id"] for p in kd.get("pieces", [])]

        tags = compute_tags(d, kit_pieces)
        if d.get("tags") != tags:
            d["tags"] = tags
            with open(mj, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=1)

        for t in tags:
            by_tag[t].append(mid)
            all_tags.add(t)

        last = d["versions"][-1] if d.get("versions") else {}
        entry = {
            "path": path,
            "kind": d["kind"],
            "style": d["style"],
            "era": d["era"],
            "name_en": d["name_en"],
            "name_ar": d["name_ar"],
            "tris": int(last.get("tris", 0)),
            "vram_mb": round(float(last.get("vram", {}).get("total", 0)) / 1048576.0, 2),
            "height": round(float(d.get("height", 0.0)), 2),
            "licence": d["licence"],
            "credit_required": bool(d.get("credit_required", False)),
            "clips": sorted(d.get("clips", {}).keys()),
            "tags": tags,
        }
        if kit_pieces:
            entry["pieces_count"] = len(kit_pieces)
        catalog[mid] = entry

    # Ensure taxonomy only lists tags that actually exist + note any extra custom tags
    known = {t for ts in TAXONOMY.values() for t in ts}
    extra = sorted(all_tags - known)
    tax = {k: [t for t in v if t in by_tag] for k, v in TAXONOMY.items()}
    if extra:
        tax["custom"] = extra

    out = {
        "version": APP_VERSION,
        "model_count": len(catalog),
        "tag_count": len(by_tag),
        "taxonomy": tax,
        "by_tag": {k: sorted(v) for k, v in sorted(by_tag.items())},
        "models": catalog,
    }
    out_path = os.path.join(ML, "tags.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))

    # Build kit-piece tag index (model_library/piece_tags.json) for all ~4,800+ individual kit pieces
    piece_rules = [
        (r"door|gate|arch|entrance", "door"),
        (r"wall|fence|hedge|barrier|pillar|column", "wall"),
        (r"floor|tile|ground|road|path|bridge|plank|pave|carpet", "floor"),
        (r"roof|ceiling|chimney|dome", "roof"),
        (r"stair|ladder|ramp|step", "stairs"),
        (r"window|glass", "window"),
        (r"sword|axe|dagger|spear|bow|mace|hammer|katana|blade|shield", "melee"),
        (r"gun|pistol|rifle|blaster|sniper|shotgun|cannon|turret|weapon|missile|laser|rocket", "firearm"),
        (r"coin|gem|jewel|heart|star|key|chest|treasure|potion|scroll|book|ring|crystal", "pickup"),
        (r"tree|pine|palm|bush|flower|grass|fern|mushroom|plant|crop|wheat|corn|kelp|seaweed", "plant"),
        (r"rock|stone|boulder|cliff|coral|anemone|shell", "rock"),
        (r"car|truck|van|bus|taxi|kart|tractor|train|locomotive|boat|ship|spaceship|rocket|bike", "vehicle"),
        (r"chair|table|desk|bed|sofa|bench|stool|cabinet|shelf|bookcase|drawer|lamp|candle|lantern|torch|barrel|crate|box|bucket|vase|bottle", "prop"),
        (r"lamp|light|candle|lantern|torch|fire|flame|glow", "lighting"),
        (r"apple|banana|bread|cake|pizza|burger|cheese|meat|fish|fruit|carrot|tomato|pumpkin|watermelon|drink|cup|plate|bowl|food", "food"),
        (r"head_|helm|hat|cap|crown|turban|tarboosh|beanie|headphones", "headgear"),
        (r"face_|glasses|mask|scarf|eye_patch", "facewear"),
        (r"back_|cape|pack|quiver|wings|tanks", "backwear"),
        (r"fire|smoke|explosion|spark|blood|muzzle|magic|heal|portal|shield|dust|hit", "vfx"),
        (r"ball|goal|hoop|net|pitch|club|skate|ramp|pipe", "sports"),
        (r"chess|card|dice|domino|checker|board", "board_game"),
        (r"tower|fort|castle|crypt|grave|coffin|altar", "structure"),
    ]
    p_by_tag = defaultdict(list)
    p_catalog = {}
    for path in idx:
        if not path.startswith("kits/"):
            continue
        kit_id = os.path.basename(path)
        kj = os.path.join(ML, path, "kit.json")
        if not os.path.isfile(kj):
            continue
        kd = json.load(open(kj, encoding="utf-8"))
        k_entry = catalog[kit_id]
        base_tags = set(k_entry["tags"]) - {"kits", "modular_kit"}
        for pc in kd.get("pieces", []):
            pid = pc["id"]
            spec = f"{kit_id}/{pid}"
            ptags = set(base_tags) | {kit_id, "kit_piece"}
            low = pid.lower()
            for pat, tg in piece_rules:
                if re.search(pat, low):
                    ptags.add(tg)
            # Also add meaningful name tokens (>= 3 chars)
            for tok in re.split(r"[_\-\s]+", low):
                if len(tok) >= 3 and tok.isalpha() and tok not in ("the", "and", "with", "for"):
                    ptags.add(tok)
            sorted_ptags = sorted(ptags)
            p_catalog[spec] = {
                "kit": kit_id,
                "piece": pid,
                "scene": f"res://model_library/kits/{kit_id}/pieces/{pid}.scn",
                "style": k_entry["style"],
                "era": k_entry["era"],
                "size": [round(float(x), 2) for x in pc.get("size", [0, 0, 0])],
                "tags": sorted_ptags,
            }
            for tg in sorted_ptags:
                p_by_tag[tg].append(spec)
    p_out = {
        "version": APP_VERSION,
        "piece_count": len(p_catalog),
        "tag_count": len(p_by_tag),
        "by_tag": {k: sorted(v) for k, v in sorted(p_by_tag.items())},
        "pieces": p_catalog,
    }
    p_out_path = os.path.join(ML, "piece_tags.json")
    with open(p_out_path, "w", encoding="utf-8") as f:
        json.dump(p_out, f, ensure_ascii=False, separators=(",", ":"))

    size_kb = os.path.getsize(out_path) / 1024.0
    p_kb = os.path.getsize(p_out_path) / 1024.0
    print(f"Tagged {len(catalog)} models ({len(by_tag)} tags) -> tags.json ({size_kb:.1f} KB)")
    print(f"Tagged {len(p_catalog)} kit pieces ({len(p_by_tag)} tags) -> piece_tags.json ({p_kb:.1f} KB)")
    for cat, ts in tax.items():
        print(f"  {cat:12s} ({len(ts):2d}): " + ", ".join(f"{t}({len(by_tag[t])})" for t in ts[:10]) + (" ..." if len(ts) > 10 else ""))


if __name__ == "__main__":
    main()
