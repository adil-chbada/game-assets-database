# library -> the folder that other projects take models from: model_library without the heavy originals, take.py, check.gd, GUIDE.md
import os,json,shutil,subprocess,sys
W='/home/user/world/model_library/'; L='/home/user/world/library_tools/'; O=sys.argv[1]; V=sys.argv[2]
if os.path.isdir(O): shutil.rmtree(O)
shutil.copytree(W,O+'/model_library',ignore=shutil.ignore_patterns('original'))
for f in('take.py','check.gd'): shutil.copyfile(L+f,O+'/'+f)
shutil.copytree(L+'starter',O+'/starter',ignore=shutil.ignore_patterns('*.uid'))
D=[json.load(open(f'{W}{p}/model.json')) for p in json.load(open(W+'index.json'))]
mb=lambda b:f'{b/1048576:.1f}'
KN={'people':'People','animals':'Animals','creatures':'Creatures','machines':'Machines','nature':'Nature','props':'Things','buildings':'Buildings','vehicles':'Vehicles'}
size=lambda d:sum(os.path.getsize(os.path.join(a,f)) for a,_,c in os.walk(f'{O}/model_library/{d["path"]}') for f in c)
for d in D: d['path']=d.get('path') or f"{d['kind']}/{d['id']}"
s=f'''# Taking models out of the library

Version {V}. {sum(d['kind'] not in('kits','places') for d in D)} models, {sum(d['kind']=='kits' for d in D)} kits with {sum(d.get('pieces',0) for d in D):,} pieces and {sum(d['kind']=='places' for d in D)} ready places, ready for Godot 4 (made and checked with Godot 4.8). Read this folder, do not change it: take copies with `take.py`.

## Three steps

```
python3 take.py --list creatures realistic          # what is there (kind, style, era, licence or a clip name)
python3 take.py /path/to/project zombie_man soldier # copies them, the shared shaders and the credit lines
godot --headless --path /path/to/project --import   # or just open the project once
```

Then in the game:

```gdscript
var z := preload("res://model_library/creatures/zombie_man/zombie_man.tscn").instantiate()
add_child(z)
var ap: AnimationPlayer = z.get_node("Model/AnimationPlayer")
ap.play("walk", 0.2)      # clips that repeat already loop
```

To test what arrived: copy `check.gd` in the project and run `godot --headless --path /path/to/project -s check.gd`.
`take.py <project> --check` says which copies were edited in the project and which have a newer version here. A copy that was edited is never overwritten without `--replace`.

## A small game in one command

```
python3 take.py /path/to/new_game --start third     # third: from behind, top: from above, first: through the eyes, side: from the side, drive: in a car
python3 take.py /path/to/new_game --start third --place place_dungeon --hero knight --foe skeleton_warrior --item fantasy_props/coin_pile
```

Open the folder in Godot and press play. It has a hero (keys and mouse, a pad or a touch screen), foes that find their way and fight, things to pick up, health, and it starts again when it is over. Any place goes with any hero, any foe with moves and any piece. `--gun pistol` puts a gun in the hand of people who know the pistol moves, `--gun none` takes it away.
The scripts are in `starter/`, short and yours to change: `take.py` never writes over them. In a project that exists already it adds the scene `starter/<view>.tscn` and touches nothing else.
`--start drive` takes a car as the hero; `LibraryCar.paint(car, Color.WHITE)` (in `shared/car.gd`) gives a car any colour.
`LibraryHold.gun(person, scene)` (in `shared/hold.gd`) works alone too: the grip in the palm, the barrel where the person aims. `LibraryHold.tool(person, scene)` does the same for a sword, an axe or a bat, and `LibraryHold.wear(person, piece)` puts on a piece of the kit `wear` (a helmet, a turban, glasses, a backpack), measured to that person. In one command: `--gun axe --wear head_turban`.

## What every model is

- **Format:** GLB (glTF 2.0) with its pictures beside it, and a ready scene `<id>.tscn`. Load the scene, not the GLB: the scene has the right hair, leaf and drawn-line materials.
- **Place:** always `res://model_library/<kind>/<id>/`. The scenes point to that path, so keep the folder name.
- **Size and side:** metres, feet at 0, facing +Z. If your character code looks at -Z, turn the model half a turn inside its parent.
- **People (realistic and anime):** the names of the bones are those of Godot's `SkeletonProfileHumanoid`, so one clip can move another person through a `BoneMap`. Hands: `RightHand`, `LeftHand` (use a `BoneAttachment3D` for a pistol or a torch).
- **Clips:** `model.json` beside each model lists them with `seconds`, `loop` and `speed`. `speed` is how fast the body must travel in m/s so that the feet do not slide: play with `speed_scale = your speed / speed`.
- **Far away:** Godot makes the lighter shapes (LOD) by itself at import.
- **Weight:** MB VRAM is what the pictures and the shape take on the card, as Godot counts it.

## Whole places

`python3 take.py /path/to/project place_street` brings the place and everything it is built of. The scene has:

- walls and things you cannot walk through, and `Walk`, a baked navigation region: a `NavigationAgent3D` works at once.
- spots for your game: `place.spots("start")`, `place.spots("enemy")`, `place.spots("item")`, `place.spots("way")` give the markers.
- for games seen from above: `place.show_roof(false)` takes the ceiling away.
- no sun and no sky: light is yours to choose. Lamps inside are part of the place.

## Kits

A kit is a box of pieces in one style, in metres, each with its body. `pieces.jpg` in the folder of the kit shows them all with their names.

```gdscript
const Kit := preload("res://model_library/shared/kit.gd")
add_child(Kit.piece("city_roads", "road_straight"))   # one piece
print(Kit.find("door"))                                 # every piece with this word, as [kit, piece]
```

To paint a map with the mouse: a `GridMap` node with `mesh_library` = `res://model_library/kits/<kit>/grid.meshlib`.
Only one piece? `python3 take.py /path/to/project sports/goal_small`. Looking for something? `python3 take.py --find door`.

## Effects

```gdscript
LibraryEffect.at(self, "explosion", where)        # shows it once and cleans up
var fire := LibraryEffect.at(self, "fire", where) # goes on until fire.stop()
```

## Hands for games seen through the eyes

`hands_hoodie`, `hands_soldier` and `hands_woman`: add the scene under your `Camera3D` with no offset, play `pistol_idle`, `pistol_aim`, `pistol_shoot`, `pistol_reload`, `punch` or `throw`, and hang the weapon on `RightHand`.

## Licence

Everything may be used in a game that is sold. Two cases:

- **MIT (Microsoft Rocketbox):** all realistic people, animals and zombies. The game must show this line in its credits and carry the licence text (`model_library/shared/LICENCE-MIT-Rocketbox.txt`): *Microsoft Rocketbox Avatar Library, Copyright (c) 2020 Microsoft, MIT License*.
- **CC0 and our own:** the rest. No credit is asked.

`take.py` writes `model_library/CREDITS.md` in the project for exactly the models that were taken.
'''
for K,N in KN.items():
    s+=f'\n## {N}\n\n| id | what | style, era | tris | MB VRAM | MB files | height | licence |\n|---|---|---|---|---|---|---|---|\n'
    for d in D:
        if d['kind']==K: v=d['versions'][-1]; s+=f"| `{d['id']}` | {d['name_en']} | {d['style']}, {d['era']} | {v['tris']:,} | {mb(v['vram']['total'])} | {mb(size(d))} | {d['height']:.2f} m | {d['licence'] if d['licence']!='ديالنا' else 'ours'} |\n"
g={}
for d in D:
    if d['clips']: g.setdefault(', '.join(sorted(d['clips'])),[]).append(d['id'])
for K,N,h in(('kits','Kits','| id | what | pieces | MB files | made by |\n|---|---|---|---|---|\n'),('places','Places','| id | what | style, era | good for | tris | MB VRAM |\n|---|---|---|---|---|---|\n')):
    s+=f'\n## {N}\n\n'+h
    for d in D:
        if d['kind']!=K: continue
        v=d['versions'][-1]
        s+=f"| `{d['id']}` | {d['name_en']} | {d['pieces']} | {mb(size(d))} | {d['author'] if d['origin']!='made' else 'us'} |\n" if K=='kits' else f"| `{d['id']}` | {d['name_en']} | {d['style']}, {d['era']} | {d['games']} | {int(v['tris']):,} | {mb(v['vram']['total'])} |\n"
s+='\n## Clips\n'
for c,i in g.items(): s+=f"\n**{', '.join(i)}**: {c}\n"
i=s.index('\n## People\n'); open(O+'/GUIDE.md','w').write(s[:i]+'\nEvery model, kit and place with its figures and clips: `LIST.md`. What each kind of game needs and what is there for it: `GAMES.md`.\n'); open(O+'/LIST.md','w').write('# Everything in the library\n'+s[i:]); shutil.copyfile('/home/user/world/docs/GAMES.md',O+'/GAMES.md'); print(len(D),'models',sum(size(d) for d in D)/1048576,'MB')
