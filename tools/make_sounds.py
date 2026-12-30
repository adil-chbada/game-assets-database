#!/usr/bin/env python3
"""Procedural zero-license SFX & ambient audio generator for Kawakib and starter games.
Pure Python stdlib (no numpy/scipy required). Outputs 32 kHz 16-bit WAVs.
"""
import math
import os
import random
import shutil
import struct
import wave

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SOUNDS = os.path.join(ROOT, "sounds")
SHARED_SFX = os.path.join(ROOT, "model_library", "shared", "sfx")
R = 32000


def save_wav(path: str, samples: list[float], peak: float = 0.72, stereo: bool = False) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if stereo:
        l, r = samples
        mx = max(max(abs(v) for v in l), max(abs(v) for v in r), 1e-6)
        sc = peak / mx
        buf = bytearray()
        for a, b in zip(l, r):
            buf += struct.pack("<hh", int(max(-1, min(1, a * sc)) * 32767), int(max(-1, min(1, b * sc)) * 32767))
        ch = 2
    else:
        mx = max((abs(v) for v in samples), default=1.0) or 1.0
        sc = peak / mx
        buf = bytearray()
        for a in samples:
            buf += struct.pack("<h", int(max(-1, min(1, a * sc)) * 32767))
        ch = 1
    with wave.open(path, "wb") as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(R)
        w.writeframes(buf)


def lowpass(xs: list[float], alpha: float) -> list[float]:
    y = 0.0
    out = []
    for x in xs:
        y += alpha * (x - y)
        out.append(y)
    return out


def highpass(xs: list[float], alpha: float) -> list[float]:
    y = prev = 0.0
    out = []
    for x in xs:
        y = alpha * (y + x - prev)
        prev = x
        out.append(y)
    return out


def main() -> None:
    # 1. Snow footsteps (crunchy mid-high burst + soft thump)
    for i in range(4):
        rng = random.Random(300 + i)
        n = int(0.18 * R)
        raw = [rng.gauss(0, 1) for _ in range(n)]
        crunch = highpass(lowpass(raw, 0.45), 0.72)
        thump = lowpass(raw, 0.04)
        out = []
        for k in range(n):
            t = k / R
            env = min(1.0, t / 0.014) * math.exp(-t / 0.045)
            grain = 0.55 + 0.45 * abs(math.sin(2 * math.pi * (42 + i * 7) * t + rng.uniform(-0.2, 0.2)))
            out.append(crunch[k] * env * grain + thump[k] * min(1.0, t / 0.005) * math.exp(-t / 0.025) * 1.4)
        save_wav(os.path.join(SOUNDS, f"step_snow_{i}.wav"), out, 0.62)

    # 2. Sand / underwater seabed footsteps (soft granular swish)
    for i in range(4):
        rng = random.Random(400 + i)
        n = int(0.17 * R)
        raw = [rng.gauss(0, 1) for _ in range(n)]
        swish = highpass(lowpass(raw, 0.28), 0.80)
        low = lowpass(raw, 0.03)
        out = []
        for k in range(n):
            t = k / R
            env = min(1.0, t / 0.022) * math.exp(-t / 0.042)
            out.append(swish[k] * env * 0.9 + low[k] * env * 1.3)
        save_wav(os.path.join(SOUNDS, f"step_sand_{i}.wav"), out, 0.55)

    # 3. Looping car engine hum (seamless 2.0s)
    n = int(2.0 * R)
    out = []
    rng = random.Random(501)
    for k in range(n):
        t = k / R
        f0 = 54.0
        s = (
            0.55 * math.sin(2 * math.pi * f0 * t)
            + 0.35 * math.sin(2 * math.pi * f0 * 2.0 * t + 0.4)
            + 0.18 * math.sin(2 * math.pi * f0 * 3.0 * t + 1.1)
            + 0.08 * math.sin(2 * math.pi * f0 * 4.0 * t)
            + 0.05 * rng.gauss(0, 1)
        )
        out.append(s)
    save_wav(os.path.join(SOUNDS, "car_engine.wav"), lowpass(out, 0.18), 0.48)

    # 4. Sword / melee swing whoosh
    rng = random.Random(601)
    n = int(0.26 * R)
    raw = [rng.gauss(0, 1) for _ in range(n)]
    mid = highpass(lowpass(raw, 0.35), 0.78)
    out = []
    for k in range(n):
        u = k / n
        env = math.sin(math.pi * u) ** 1.7
        tone = math.sin(2 * math.pi * (240 + 380 * (1 - u)) * (k / R)) * 0.25
        out.append((mid[k] * 0.9 + tone) * env)
    save_wav(os.path.join(SOUNDS, "sword_swing.wav"), out, 0.70)

    # 5. Firearm gunshot (sharp crack + deep punch)
    rng = random.Random(701)
    n = int(0.32 * R)
    raw = [rng.gauss(0, 1) for _ in range(n)]
    crack = highpass(raw, 0.65)
    boom = lowpass(raw, 0.05)
    out = []
    for k in range(n):
        t = k / R
        e1 = math.exp(-t / 0.018)
        e2 = math.exp(-t / 0.075)
        punch = math.sin(2 * math.pi * (140 * math.exp(-t * 18) + 45) * t) * e2
        out.append(crack[k] * e1 * 1.1 + boom[k] * e2 * 1.5 + punch * 0.8)
    save_wav(os.path.join(SOUNDS, "gun_shot.wav"), out, 0.85)

    # 6. Combat hit impact
    rng = random.Random(801)
    n = int(0.20 * R)
    raw = [rng.gauss(0, 1) for _ in range(n)]
    thud = lowpass(raw, 0.08)
    snap = highpass(raw, 0.70)
    out = []
    for k in range(n):
        t = k / R
        s = math.sin(2 * math.pi * (130 * math.exp(-t * 22) + 40) * t) * math.exp(-t / 0.045)
        out.append(s * 0.9 + thud[k] * math.exp(-t / 0.035) * 1.2 + snap[k] * math.exp(-t / 0.012) * 0.5)
    save_wav(os.path.join(SOUNDS, "hit_impact.wav"), out, 0.80)

    # 7. Pickup coin chime
    n = int(0.38 * R)
    out = []
    for k in range(n):
        t = k / R
        s = math.sin(2 * math.pi * 987.77 * t) * math.exp(-t / 0.09)
        if t >= 0.075:
            dt = t - 0.075
            s += 0.9 * math.sin(2 * math.pi * 1318.5 * dt) * math.exp(-dt / 0.14)
        out.append(s)
    save_wav(os.path.join(SOUNDS, "pickup_coin.wav"), out, 0.65)

    # 8. Door slide/open
    rng = random.Random(901)
    n = int(0.34 * R)
    raw = [rng.gauss(0, 1) for _ in range(n)]
    wood = lowpass(highpass(raw, 0.88), 0.14)
    out = []
    for k in range(n):
        u = k / n
        t = k / R
        env = math.sin(math.pi * u) ** 1.1
        creak = math.sin(2 * math.pi * (190 + 95 * u) * t) * 0.25
        out.append((wood[k] * 1.1 + creak) * env)
    save_wav(os.path.join(SOUNDS, "door_open.wav"), out, 0.60)

    # Copy gameplay SFX to model_library/shared/sfx so take.py & starters carry them automatically
    os.makedirs(SHARED_SFX, exist_ok=True)
    for name in ("sword_swing.wav", "gun_shot.wav", "hit_impact.wav", "pickup_coin.wav", "door_open.wav", "car_engine.wav"):
        shutil.copyfile(os.path.join(SOUNDS, name), os.path.join(SHARED_SFX, name))

    print("Generated 14 new WAVs in sounds/ and synced 6 gameplay SFX to model_library/shared/sfx/")


if __name__ == "__main__":
    main()
