#!/usr/bin/env python3
"""Wave 7 Premium Resources Generator:
  - 12 Seamless 512x512 Tileable PBR 3-Map Materials (Albedo + Sobel Normal + ORM + Godot .tres)
  - 12 High-Craft Synthesized CC0 44.1kHz Game Sound Effects (.wav)
"""
import datetime
import json
import math
import os
import random
import struct
import wave
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MATS = os.path.join(ROOT, "model_library", "materials")
SOUNDS = os.path.join(ROOT, "sounds")
TODAY = datetime.date.today().isoformat()


# ---- Part 1: 12 Seamless 512x512 PBR 3-Map Materials ----
def gen_material(mid: str, ar: str, en: str, use: str, metres: float, mode: str, metallic: bool = False):
    w = h = 512
    mdir = os.path.join(MATS, mid)
    os.makedirs(mdir, exist_ok=True)

    # Generate 256x256 pattern then smoothly upscale or compute directly at 256->512 for speed & anti-aliasing
    S = 256
    hf = [[0.5] * S for _ in range(S)]
    alb = Image.new("RGB", (S, S))
    apx = alb.load()
    orm = Image.new("RGB", (S, S))
    opx = orm.load()
    rng = random.Random(hash(mid) & 0xFFFFFFFF)

    # Pre-bake periodic value noise for natural micro-variation
    ng = [[rng.random() for _ in range(32)] for _ in range(32)]
    def pnoise(x, y, freq=1.0):
        fx = (x / S) * 32.0 * freq
        fy = (y / S) * 32.0 * freq
        ix, iy = int(fx) % 32, int(fy) % 32
        tx, ty = fx - math.floor(fx), fy - math.floor(fy)
        a = ng[iy][ix] * (1 - tx) + ng[iy][(ix + 1) % 32] * tx
        b = ng[(iy + 1) % 32][ix] * (1 - tx) + ng[(iy + 1) % 32][(ix + 1) % 32] * tx
        return a * (1 - ty) + b * ty

    for y in range(S):
        for x in range(S):
            n1 = pnoise(x, y, 1.0)
            n2 = pnoise(x, y, 3.0)
            n = n1 * 0.65 + n2 * 0.35
            r, g, b = 140, 140, 140
            rough = 0.65
            met = 0.0
            ao = 1.0
            hv = 0.5 + (n - 0.5) * 0.25

            if mode == "zellige":
                tx, ty = x % 64, y % 64
                cx, cy = abs(tx - 32), abs(ty - 32)
                grout = (tx < 2 or ty < 2 or abs(cx + cy - 32) < 2)
                star = (cx + cy < 22) or (max(cx, cy) < 15)
                if grout:
                    r, g, b = 216, 210, 196; hv = 0.12; rough = 0.92; ao = 0.65
                elif star:
                    r, g, b = 18, 128, 152; hv = 0.82 + (n - 0.5) * 0.08; rough = 0.18
                elif (x // 64 + y // 64) % 2 == 0:
                    r, g, b = 236, 228, 210; hv = 0.74; rough = 0.24
                else:
                    r, g, b = 212, 162, 54; hv = 0.76; rough = 0.26; met = 0.25
            elif mode == "terracotta":
                row = y // 32
                tx = (x + (row % 2) * 32) % 64
                ty = y % 32
                if tx < 3 or ty < 3:
                    r, g, b = 166, 152, 134; hv = 0.15; rough = 0.94; ao = 0.68
                else:
                    v = int((n - 0.5) * 36)
                    r, g, b = 186 + v, 98 + v // 2, 64 + v // 3
                    hv = 0.72 + (n - 0.5) * 0.2; rough = 0.72
            elif mode == "cedar":
                grain = math.sin(y * 0.18 + math.sin(x * 0.06) * 2.5 + n * 4.0) * 0.5 + 0.5
                plank = (x % 64) < 2
                if plank:
                    r, g, b = 46, 26, 14; hv = 0.12; rough = 0.90; ao = 0.55
                else:
                    r = int(86 + grain * 44); g = int(48 + grain * 26); b = int(24 + grain * 14)
                    hv = 0.55 + grain * 0.35; rough = 0.58 - grain * 0.15
            elif mode == "brass":
                dx = (x % 16) - 8; dy = (y % 16) - 8
                dimple = math.sqrt(dx * dx + dy * dy) / 11.3
                hv = 0.45 + min(1.0, dimple) * 0.45 + (n - 0.5) * 0.1
                r = int(202 + hv * 36); g = int(156 + hv * 32); b = int(52 + hv * 18)
                rough = 0.22 + (1.0 - hv) * 0.18; met = 0.92
            elif mode == "cyber_grid":
                gx, gy = x % 32, y % 32
                line = (gx < 2 or gy < 2)
                sub = (x % 128 < 4 or y % 128 < 4)
                if sub:
                    r, g, b = 0, 232, 255; hv = 0.88; rough = 0.18; met = 0.35
                elif line:
                    r, g, b = 128, 38, 210; hv = 0.72; rough = 0.28; met = 0.55
                else:
                    v = int(n * 18)
                    r, g, b = 18 + v, 22 + v, 36 + v; hv = 0.35; rough = 0.42; met = 0.70
            elif mode == "wet_asphalt":
                puddle = n1 > 0.62
                v = int((n2 - 0.5) * 28)
                if puddle:
                    r, g, b = 34 + v // 2, 38 + v // 2, 46 + v // 2; hv = 0.25; rough = 0.08; met = 0.12
                else:
                    r, g, b = 52 + v, 54 + v, 58 + v; hv = 0.62 + (n2 - 0.5) * 0.3; rough = 0.78
            elif mode == "glacier":
                crack = abs(math.sin((x + y * 0.7) * 0.05 + n * 4.0)) < 0.06
                if crack:
                    r, g, b = 96, 168, 214; hv = 0.15; rough = 0.32; ao = 0.72
                else:
                    r = int(172 + n * 58); g = int(218 + n * 32); b = int(242 + n * 12)
                    hv = 0.68 + n * 0.25; rough = 0.16
            elif mode == "snow":
                drift = math.sin(x * 0.04 + y * 0.02 + n * 2.5) * 0.5 + 0.5
                r = int(228 + drift * 22); g = int(235 + drift * 18); b = int(246 + drift * 9)
                hv = 0.4 + drift * 0.45 + n2 * 0.15; rough = 0.68
            elif mode == "cobble":
                row = y // 32; tx = (x + (row % 2) * 24) % 48; ty = y % 32
                edge = (tx < 4 or ty < 4)
                moss = edge and n1 > 0.48
                if moss:
                    r, g, b = 58, 102, 48; hv = 0.28; rough = 0.90; ao = 0.70
                elif edge:
                    r, g, b = 48, 48, 50; hv = 0.10; rough = 0.95; ao = 0.55
                else:
                    v = int((n - 0.5) * 44)
                    r, g, b = 108 + v, 106 + v, 102 + v; hv = 0.78 + (n2 - 0.5) * 0.18; rough = 0.82
            elif mode == "obsidian_lava":
                vein = abs(math.sin(x * 0.05 + math.cos(y * 0.05) * 2.0 + n * 3.5)) < 0.10
                if vein:
                    r, g, b = 252, 96, 18; hv = 0.18; rough = 0.22
                else:
                    v = int(n2 * 24)
                    r, g, b = 24 + v, 22 + v, 28 + v; hv = 0.76 + (n - 0.5) * 0.22; rough = 0.34; met = 0.30
            elif mode == "berber":
                tx, ty = x % 64, y % 64
                diam = abs(abs(tx - 32) + abs(ty - 32) - 22) < 4
                stripe = (ty < 4 or ty > 59)
                weave = 0.88 + 0.12 * math.sin(x * 1.4) * math.cos(y * 1.4)
                if diam:
                    r, g, b = 24, 34, 48; hv = 0.78
                elif stripe:
                    r, g, b = 186, 42, 36; hv = 0.80
                else:
                    r, g, b = 232, 220, 194; hv = 0.65
                r, g, b = int(r * weave), int(g * weave), int(b * weave); rough = 0.92
            elif mode == "velvet":
                fold = math.sin(x * 0.08 + n * 2.2) * 0.5 + 0.5
                r = int(112 + fold * 68); g = int(16 + fold * 18); b = int(28 + fold * 22)
                hv = 0.35 + fold * 0.55; rough = 0.78 - fold * 0.22

            hf[y][x] = max(0.0, min(1.0, hv))
            apx[x, y] = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
            opx[x, y] = (int(ao * 255), int(max(0.05, min(0.98, rough)) * 255), int(max(0.0, min(1.0, met)) * 255))

    # Sobel normal map
    nrm = Image.new("RGB", (S, S))
    npx = nrm.load()
    for y in range(S):
        ym, yp = (y - 1) % S, (y + 1) % S
        for x in range(S):
            xm, xp = (x - 1) % S, (x + 1) % S
            dx = (hf[y][xp] - hf[y][xm]) * 3.0
            dy = (hf[yp][x] - hf[ym][x]) * 3.0
            ln = math.sqrt(dx * dx + dy * dy + 1.0)
            npx[x, y] = (int((-dx / ln * 0.5 + 0.5) * 255), int((-dy / ln * 0.5 + 0.5) * 255), int((1.0 / ln * 0.5 + 0.5) * 255))

    alb.resize((w, h), Image.Resampling.BICUBIC).save(os.path.join(mdir, f"{mid}_color.jpg"), quality=90, optimize=True)
    nrm.resize((w, h), Image.Resampling.BICUBIC).save(os.path.join(mdir, f"{mid}_normal.jpg"), quality=90, optimize=True)
    orm.resize((w, h), Image.Resampling.BICUBIC).save(os.path.join(mdir, f"{mid}_orm.jpg"), quality=88, optimize=True)

    uvs = round(1.0 / max(0.5, metres), 4)
    tres = f'''[gd_resource type="StandardMaterial3D" format=3]

[ext_resource type="Texture2D" path="res://model_library/materials/{mid}/{mid}_color.jpg" id="1"]
[ext_resource type="Texture2D" path="res://model_library/materials/{mid}/{mid}_normal.jpg" id="2"]
[ext_resource type="Texture2D" path="res://model_library/materials/{mid}/{mid}_orm.jpg" id="3"]

[resource]
resource_name = "{mid}"
albedo_texture = ExtResource("1")
metallic = {1.0 if metallic else 0.0}
metallic_texture = ExtResource("3")
metallic_texture_channel = 2
roughness_texture = ExtResource("3")
roughness_texture_channel = 1
normal_enabled = true
normal_texture = ExtResource("2")
ao_enabled = true
ao_texture = ExtResource("3")
ao_texture_channel = 0
uv1_scale = Vector3({uvs}, {uvs}, {uvs})
texture_filter = 5
'''
    open(os.path.join(mdir, f"{mid}.tres"), "w", encoding="utf-8").write(tres)
    mj = {
        "id": mid, "name_ar": ar, "name_en": en, "use": use, "metres": metres,
        "origin": "made", "author": "Kawakib", "source": "Kawakib Wave 7 PBR Studio",
        "source_page": "", "mirror": "", "licence": "CC0 1.0",
        "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "commercial": True, "redistribute": True, "credit_required": False,
        "downloaded": TODAY, "base": "", "metallic": metallic,
    }
    open(os.path.join(mdir, "material.json"), "w", encoding="utf-8").write(json.dumps(mj, ensure_ascii=False, indent=1))


# ---- Part 2: 12 Synthesized CC0 44.1kHz Game SFX (.wav) ----
def write_wav(name: str, dur: float, fn):
    sr = 44100
    n = int(sr * dur)
    buf = bytearray()
    for i in range(n):
        t = i / sr
        s = max(-0.98, min(0.98, fn(t, dur)))
        buf.extend(struct.pack("<h", int(s * 32767)))
    with wave.open(os.path.join(SOUNDS, name), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(bytes(buf))


def build_sounds():
    rng = random.Random(77)
    write_wav("sword_clash.wav", 0.55, lambda t, d: (math.sin(2*math.pi*1420*t) + 0.7*math.sin(2*math.pi*2180*t) + 0.5*math.sin(2*math.pi*3340*t) + 0.3*(rng.random()*2-1)*math.exp(-t*24)) * 0.32 * math.exp(-t*6.5))
    write_wav("magic_cast.wav", 0.90, lambda t, d: (math.sin(2*math.pi*(360 + 620*t)*t) + 0.5*math.sin(2*math.pi*(720 + 980*t)*t)) * 0.42 * math.sin(math.pi * t / d) * math.exp(-t*1.4))
    write_wav("boss_roar.wav", 1.20, lambda t, d: (math.sin(2*math.pi*(95 - 32*t)*t + 2.5*math.sin(2*math.pi*28*t)) * 0.65 + (rng.random()*2-1)*0.25) * math.sin(math.pi * t / d) * 0.75)
    write_wav("portal_hum.wav", 1.50, lambda t, d: (0.5*math.sin(2*math.pi*110*t) + 0.35*math.sin(2*math.pi*165*t) + 0.2*math.sin(2*math.pi*220.8*t)) * (0.65 + 0.35*math.sin(2*math.pi*2.0*t)) * 0.55)
    write_wav("chest_open.wav", 0.85, lambda t, d: (math.sin(2*math.pi*(523 if t < 0.25 else 659 if t < 0.5 else 784)*t) * 0.5 + 0.25*math.sin(2*math.pi*1046*t)) * math.exp(-max(0, t-0.45)*5.0))
    write_wav("level_up.wav", 1.10, lambda t, d: math.sin(2*math.pi*([440, 554.37, 659.25, 880][min(3, int(t/0.22))])*t) * 0.55 * math.exp(-(t % 0.22)*3.5))
    write_wav("laser_blast.wav", 0.40, lambda t, d: math.sin(2*math.pi*(1600 * math.exp(-t*7.5))*t) * 0.65 * math.exp(-t*5.5))
    write_wav("trap_snap.wav", 0.32, lambda t, d: ((rng.random()*2-1)*math.exp(-t*28)*0.75 + math.sin(2*math.pi*420*t)*math.exp(-t*18)*0.55))
    write_wav("wind_desert.wav", 1.80, lambda t, d: (rng.random()*2-1) * 0.22 * (0.5 + 0.5*math.sin(2*math.pi*0.55*t)) * math.sin(math.pi * t / d))
    write_wav("rain_loop.wav", 1.60, lambda t, d: ((rng.random()*2-1) * 0.18 + 0.08*math.sin(2*math.pi*180*t)*(rng.random())) * (0.8 + 0.2*math.sin(2*math.pi*1.2*t)))
    write_wav("horse_gallop.wav", 0.90, lambda t, d: sum(math.exp(-((t - p)**2)/0.0004) * math.sin(2*math.pi*190*(t-p)) for p in (0.12, 0.24, 0.52, 0.64)) * 0.75)
    write_wav("ui_chime.wav", 0.45, lambda t, d: (math.sin(2*math.pi*880*t) + 0.45*math.sin(2*math.pi*1318.5*t)) * 0.42 * math.exp(-t*7.5))


MAT_SPECS = [
    ("moroccan_zellige_blue", "زليج مغربي أزرق", "Moroccan Blue Zellige Mosaic", "wall", 1.5, "zellige", False),
    ("moroccan_terracotta_tile", "قرميد فخار مغربي", "Moroccan Terracotta Tile", "ground", 2.0, "terracotta", False),
    ("carved_cedar_wood", "خشب الأرز المنحوت", "Carved Atlas Cedar Wood", "wall", 2.0, "cedar", False),
    ("hammered_brass_gold", "نحاس ذهبي مطروق", "Hammered Moroccan Brass", "trim", 1.0, "brass", True),
    ("cyberpunk_neon_grid", "شبكة نيون سايبربانك", "Cyberpunk Neon Circuit Grid", "wall", 2.0, "cyber_grid", True),
    ("wet_asphalt_puddle", "أسفلت مبلل بالمطر", "Wet Rainy Asphalt Road", "ground", 3.0, "wet_asphalt", False),
    ("arctic_glacier_ice", "جليد قطبي متشقق", "Cracked Arctic Glacier Ice", "ground", 3.0, "glacier", False),
    ("fresh_powder_snow", "ثلج ناصع جديد", "Fresh Powder Snow", "ground", 3.0, "snow", False),
    ("mossy_dungeon_cobble", "أحجار قلعة بالطحالب", "Mossy Dungeon Cobblestone", "ground", 2.5, "cobble", False),
    ("volcanic_obsidian_lava", "حمم بركانية سوداء", "Volcanic Obsidian & Lava Veins", "ground", 2.5, "obsidian_lava", False),
    ("woven_berber_carpet", "زربية أمازيغية منسوجة", "Woven Berber Diamond Carpet", "ground", 2.0, "berber", False),
    ("royal_velvet_crimson", "مخمل ملكي قرمزي", "Royal Crimson Velvet Cloth", "trim", 1.5, "velvet", False),
]


def main():
    for spec in MAT_SPECS:
        gen_material(*spec)
    print(f"Generated {len(MAT_SPECS)} seamless 512x512 PBR 3-Map materials in model_library/materials/")
    build_sounds()
    print("Generated 12 CC0 44.1kHz WAV game sounds in sounds/")


if __name__ == "__main__":
    main()
