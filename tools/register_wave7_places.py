#!/usr/bin/env python3
"""Register the 4 Wave 7 playable 3D Places into model.json, index.json, and needs.json."""
import datetime
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
TODAY = datetime.date.today().isoformat()
NOW_TS = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

PLACES_META = [
    {
        "id": "place_grand_riad",
        "name_ar": "ساحة الرياض المغربي الفخم",
        "name_en": "Grand Moroccan Riad Courtyard",
        "style": "realistic",
        "era": "past",
        "under": "realistic",
        "around": "#c99768",
        "height": 9.6,
        "games": "مغامرة، RPG، تراث، قتال",
        "verdict": "خريطة قصر ورياض مغربي فخم قابلة للعب بـ Zellige 512px ونوافير وأقواس و NavigationMesh",
    },
    {
        "id": "place_neon_tokyo",
        "name_ar": "شارع طوكيو السايبرنيتيك",
        "name_en": "Cyberpunk Neon Tokyo District",
        "style": "anime",
        "era": "future",
        "under": "anime",
        "around": "#11162a",
        "height": 16.6,
        "games": "أكشن، سايبر، سباق، أنمي",
        "verdict": "خريطة مدينة سايبر نيون يابانية قابلة للعب بأبراج مضيئة ومعبد باغودا وسيارة خارقة",
    },
    {
        "id": "place_frozen_fortress",
        "name_ar": "قلعة الجليد القطبية",
        "name_en": "Arctic Frozen Glacier Fortress",
        "style": "realistic",
        "era": "present",
        "under": "winter",
        "around": "#cfe4f2",
        "height": 7.5,
        "games": "نجاة، استكشاف، قتال، شتاء",
        "verdict": "خريطة قلعة ثلجية وجليدية قطبية قابلة للعب بكبائن ومركبات ثلجية ومخيم مضاء",
    },
    {
        "id": "place_haunted_abbey",
        "name_ar": "دير الكاتدرائية المسكون",
        "name_en": "Gothic Haunted Abbey & Cathedral",
        "style": "realistic",
        "era": "past",
        "under": "realistic",
        "around": "#1c202c",
        "height": 16.9,
        "games": "رعب، RPG، زنزانة، مغامرة",
        "verdict": "خريطة كاتدرائية قوطية ومقبرة مسكونة قابلة للعب بطاولة خيميائي وفخاخ وأضواء قمرية",
    },
]


def main() -> None:
    idx_path = os.path.join(ML, "index.json")
    idx = json.load(open(idx_path, encoding="utf-8"))
    by_id = {p.split("/")[-1]: p for p in idx}

    needs_path = os.path.join(ML, "needs.json")
    needs = json.load(open(needs_path, encoding="utf-8"))

    for meta in PLACES_META:
        pid = meta["id"]
        pdir = os.path.join(ML, "places", pid)
        pjson = os.path.join(pdir, "place.json")
        if not os.path.isfile(pjson):
            raise RuntimeError(f"Missing {pjson} — run make_places.gd first!")
        info = json.load(open(pjson, encoding="utf-8"))
        tscn_path = os.path.join(pdir, f"{pid}.tscn")
        fbytes = os.path.getsize(tscn_path) if os.path.isfile(tscn_path) else 0
        tris = int(info.get("tris", 0))
        draws = int(info.get("draws", 1))
        # Estimate VRAM for place meshes + referenced materials
        vram_mesh = tris * 36
        vram_tex = len(info.get("materials", [])) * 512 * 512 * 3
        mj = {
            "id": pid,
            "name_ar": meta["name_ar"],
            "name_en": meta["name_en"],
            "kind": "places",
            "style": meta["style"],
            "era": meta["era"],
            "origin": "made",
            "author": "Kawakib",
            "source": "Kawakib Wave 7 Premium Places (v2.6)",
            "source_page": "",
            "mirror": "",
            "source_file": "tools/places_wave7.gd",
            "downloaded": TODAY,
            "licence": "CC0 1.0",
            "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
            "commercial": True,
            "redistribute": True,
            "credit_required": False,
            "credit_text": "",
            "moves_from": [],
            "height": meta["height"],
            "flies": False,
            "clips": {},
            "face_shapes": [],
            "scene": f"{pid}.tscn",
            "verdict": meta["verdict"],
            "group": "places",
            "things": int(info.get("things", 0)),
            "around": meta["around"],
            "low": float(info.get("low", 0.0)),
            "under": meta["under"],
            "games": meta["games"],
            "versions": [{
                "v": 1.0,
                "label": "النسخة 1، Wave 7 Premium Map v2.6",
                "date": TODAY,
                "timestamp": NOW_TS,
                "file": f"{pid}.tscn",
                "bytes": float(fbytes),
                "changes": ["خريطة ثلاثية الأبعاد كاملة جاهزة للعب بـ NavigationMesh و Spots وخامات PBR 512px"],
                "clips": [],
                "tris": tris,
                "verts": float(tris * 2),
                "bones": 0,
                "surfaces": draws,
                "vram": {
                    "textures": vram_tex,
                    "meshes": vram_mesh,
                    "total": vram_tex + vram_mesh,
                    "texture_count": len(info.get("materials", [])),
                    "lods": 0,
                },
            }],
        }
        open(os.path.join(pdir, "model.json"), "w", encoding="utf-8").write(json.dumps(mj, ensure_ascii=False, indent=1))

        rel = f"places/{pid}"
        if rel not in idx:
            idx.append(rel)

        # Register place dependencies in needs.json
        deps = set()
        for m in info.get("materials", []):
            if os.path.exists(os.path.join(ML, "materials", m)):
                deps.add(f"materials/{m}")
        for u in info.get("uses", []):
            if u in by_id and os.path.exists(os.path.join(ML, by_id[u])):
                deps.add(by_id[u])
        needs[rel] = sorted(deps)
        print(f"  + {rel:30s} things={mj['things']:2d}  tris={tris:6d}  walk_polys={info.get('walk',0):4d}  deps={len(deps)}")

    open(idx_path, "w", encoding="utf-8").write(json.dumps(idx, ensure_ascii=False, indent=1))
    open(needs_path, "w", encoding="utf-8").write(json.dumps(needs, ensure_ascii=False, separators=(",", ":")))
    print(f"\nRegistered 4 Wave 7 Places -> {len(idx)} total entries in index.json")


if __name__ == "__main__":
    main()
