# The 20 rounds

Each round: test, find, fix, check again. Figures come from a software renderer unless it says otherwise.

## Round 1: how the realistic planet looks
- Tested: 8 views of the realistic planet, close and far, 1280x720.
- Found: white lines in the curly hair, mustard ground, red gravel used as rock, dark thin grass, tree names lost in the leaves.
- Fixed: a hair material of its own (soft edges, little shine, colour spread under the see-through part), greener ground, grey stone, lighter grass, tree names at eye level and always visible.
- After: hair clean from behind and from the side; ground reads as grass. Still dark: the lower branches of the fir.

## Round 2: every model against its own data
- Tested: a new check loads all 54 models and compares triangles, draws, bones, height, clip names, lengths, loops, licence and history with model.json.
- Found: 28 problems. The originals of the KayKit characters were listed with weapons we had left out, hats were not in the heights, two grass models had no video memory figure.
- Fixed: figures are now read from the file by Godot itself, never typed. History of the KayKit characters says the extra weapons were left out.

## Round 3: the browser
- Tested: the build in a real Chromium (software WebGL2), landing, walking, travel to the second planet.
- Found: one file of 108 MB; washed colours, since a browser keeps no light above full white; the sky read darker there.
- Fixed: 40 MB to start (22 MB of it the cartoon planet), each planet comes the first time you land on it, in parts of 24 MB with its progress; light set again for the simple renderer.
- After: both planets look like the desktop. Speed on a real card still unknown.

## Round 4: phone and tablet
- Tested: 700x390 and 390x760 with touch.
- Found: no way to walk without a keyboard, text too small to read.
- Fixed: a stick under the left thumb (push to the edge to run), jump button, drag to look, two fingers to zoom, text never smaller than a set size, keys not written on the buttons.
- Not tested: a real phone.

## Round 5: how they move
- Tested: cartoon people running, seen from the side.
- Found: their lower legs and shoes came apart from the body. Our own mistake: every bone was pinned to where it stands at rest.
- Fixed: only the hips travel, all other bones turn. The three cartoon people rebuilt.
- After: legs whole in walk and run.

## Round 6: the anime planet
- Added: 5 anime people from the VRoid Studio beta samples. Licence read on the VRoid help page and inside each file: CC0.
- Before and after: 14 to 17 materials became 2, 91 to 149 bones became 64, 25-40 thousand triangles became 17-20 thousand. Skin hidden under clothes removed. 6 face shapes kept, they blink.
- Added: a drawn look (clear shade, dark line), cherry trees, falling petals, grass made here.

## Round 7: past and future
- Added: planet of the past (knights, mages, skeletons, 4 older characters, evening light, old pillars) and planet of the future (4 mechs, 3 drones, 2 aliens, night, glowing plants, lamps). All CC0, licence file read in each pack.
- Fixed: the future planet was one flat blue; ground and light calmer, plants glow.
- Not found: realistic people or animals of the past or future with a free licence. Those two planets are cartoon only.

## Round 8: do the feet slide
- Tested: a new check walks all 116 gaits and compares the speed in the data file with the speed of the soles on the ground.
- Found: 19 off by more than 12%. Cartoon sprint said 5.6 m/s, the feet do 3.7.
- Fixed: 12 corrected. The 7 left are the mechs and the crab drone, whose clips do not keep one speed; their feet slip a little.

## Round 9: what a planet costs
- Tested: draws, triangles and video memory from 4 views on each planet, 1280x720 (these figures do not depend on the machine).
- Realistic: 227-329 draws, 0.68-0.83 M triangles, 212 MB. Cartoon: 187-326, 0.43-0.62 M, 118 MB. Anime: 165-276, 0.55-0.77 M, 175 MB.
- Past: 172-531 draws, 0.45-0.75 M, 117 MB. Future: 96-195, 0.33-0.44 M, 123 MB.

## Round 10: settings, sound, far bones
- Added: a settings panel with three qualities, sound on or off, frames per second. In the first seconds the world watches its own speed and lowers the quality by itself on a slow machine, unless you chose one.
- Added: wind, birds, crickets, steps on grass and stone, landing, small signs. All made here from numbers (tools outside the project), no licence to follow.
- Faster: models far away or behind you move their bones less often.

## Round 11: change a person
- Added: body, belly, shoulders, head, height and hair colour with sliders, for 16 people of 3 styles; pieces on and off for 12 cartoon fighters. It costs nothing per frame: only the skin's rest is changed.
- Tested: both extremes of all 16 without errors; pictures of 3 of them.
- Found: too weak on cartoon bodies. Fixed: wider range there.
- An export carries it: `<id>_mine.tscn`.

## Round 12: a walk of 75 minutes
- Tested: a program walked, ran and jumped at random 15 minutes on each planet (simulated time), 15 km in all.
- Result: never stuck, never under the ground, never outside.

## Round 13: all of it, in an empty project, and memory
- Tested: all 88 models and 2 changed people exported (780 files, 163 MB), put in an empty Godot project, imported, loaded, every clip looked for.
- Result: 90 scenes, 0 problems, 0 errors.
- Tested: three tours around all five planets. Memory came back to the same figure each time (154, 89, 122, 88, 89 MB), no nodes left behind.

## Round 14: before and after, all models
- `docs/MODELS.md` is written from the data files: 70 models that came from outside went from 4.86 M to 0.36 M triangles, 265 to 113 draws, 519 to 135 MB of video memory.
- Honest: the triangles come almost only from 8 realistic plants; people kept their triangles and lost texture size, parts and bones.

## Round 15: the interface with 88 models
- Found: too many tiles to scroll; the open story card touched the row of buttons.
- Fixed: search by name, kind or author in Arabic or English; the card is shorter.

## Round 16: the stress test itself
- Found: on a machine that is slow even with an empty stage, the cost of one copy was read from only 4 copies, so it jumped around.
- Fixed: it keeps doubling until the copies are a real part of the frame.
- Read here without a graphics card, 640x360: wizard 5.8 to 5.0 ms a copy, mage 13.2 to 6.7 ms.

## Round 17: all planets in a browser, and touch
- Tested in Chromium: the five planets open and are walked in; on a 390x700 touch screen the stick walks and runs, a drag turns the camera.
- Found: fine waves on the ground from the shadows, and the anime and cartoon paths too bright. Fixed both.
- The quality lowered itself on this slow machine, as it should.
- Added: `?planet=anime` in the address opens that planet.

## Round 18: the three qualities
- Realistic planet, 1280x720: light 214 draws, 0.49 M triangles, 194 MB; middle 238, 0.54 M, 217 MB; high 332, 0.83 M, 291 MB. Pictures of the three compared: the light one keeps its look, with less grass.

## Round 19: how long a new planet takes
- Tested: a sixth planet, snow, from a copy of the cartoon file: colours, plants, light, and a list of 12 models. A few minutes, no scene work.
- Found: a planet could only take whole styles. Added: `only`, a list of ids; `snow` in the leaves shader, so any tree of the library can carry snow in other games too.
- Found: a flake right at the camera covered the view. Fixed.
- Added: the keys are told on the first landing.

## Round 20: everything once more
- Found while filming: a person vanished while the sliders moved, because each step gave the mesh a new skin. Fixed: one skin per person, changed in place.
- Found: light hair colours did nothing on dark hair. Fixed: the strands keep their light and dark and take the new colour; blue added.
- Found: the side by side view had the original for only 7 models in the installed build. Fixed: all originals come with it, in `originals.pck` beside the program.

# Second stage: the weak ones, version 1.1

## Round 21: a tool that looks for the weak models
- Added `tools/audit.tscn`: for each model it reads the weight, the shapes drawn far away, loops that jump, feet under the ground and limbs that snap. It takes a few seconds. `tools/sheets.tscn` gives a strip of pictures per model, `tools/peek.tscn` looks at any GLB before it enters.
- Read: 53 of 88 models had a note. The weakest: the cat (walked sideways, plain white, 2 clips), the two aliens (1 clip each), the five anime people (17 to 20 thousand triangles, head hanging, a purple patch at the nape of one), the skeletons and the cactus (8 to 9 cm under the ground).

## Round 22: the cat and the aliens
- The cat looks ahead, has colours, eyes and a nose, and 10 clips; its walk and run are ours and its feet stay where they land. The aliens have 7 clips each: they move, strike, are hit, look, cheer and die.

## Round 23: the anime people
- 16,700 to 20,200 triangles became 12,400 to 13,000. The head looks ahead. The nape has the colour of the hair.
- Found on the way: thinning the body also opened holes in the short hair on the skin. That hair is left as it is now.

## Round 24: blows, and the ground
- The source of the clips moves a hand up to 95 cm in one picture in some blows. They are given the time they need: 30 to 46 cm now.
- Clips that went under the ground are lifted, a loop as a whole and an action only where it needs it.
- Found: raising a run by the tip of the shoe made the cartoon people float 10 cm. Fixed: what counts is where the body stands most of the time.
- The old wizard and the swordsman have eyes. The drones take less memory for the same look.

## Round 25: people and zombies for a story game
- New: four realistic zombies (5,000 triangles, one or two draws, 2.2 to 2.7 MB each, 10 clips), a soldier, a police officer and a firefighter. The realistic people have 36 clips now: pistol, torch, push, kneeling work, knocked down and up again.
- Same library and same licence as the other realistic people. The zombie skin, wounds and dirt are painted by our own code.

## Round 26: nothing is lost
- 33 models have a second version. The first one stays beside the original, with its own story and figures, and the side by side view shows either.
- Found: with two stories the panel ran out of the screen. Fixed: it scrolls.

## Round 27: taking models out
- New folder `library/`: the models without the heavy originals, `take.py` that copies what you name with its shaders and credit lines, `check.gd` that tests it there, and `GUIDE.md`.
- Tested: all 95 models in an empty project, 1,108 clips played, 0 problems. A copy edited in the project is left alone.

## Still open
- 48 of 95 models have a note left. Most are fast blows that still look like snaps to the tool; the rest are small: two trees at 4.2 MB, some small animals and bushes with no lighter far shape, the police officer at 12,400 triangles.
- The feet of three robots and of the legged drone slide a little: the tool cannot read their steps well.

## Round 28: the dead, seen from above
- Tried in a copy of the zombie game: from its camera the wounds on the chest cannot be seen, too many shirts were white, and the fast ones could not be told apart.
- Added: a wound at the shoulder with blood down the back, colours for what is worn, and three more: in a qamis, with a cap, and a runner in red. 98 models.
- Same place, same ten: about the same triangles and memory as the ones the game has now.

# The night of December 28: many more models, and places for maps

## Round 29: hair colour, and the other sliders
- Reported: choosing a hair colour does not change the hair.
- Tested: the heads of everyone who offers it, in every colour, side by side (tools/looks.tscn).
- Found: only the strips on top took the colour. The hair painted on the head's own picture stayed, so short hair, tied hair and black hair hardly changed. Anime and cartoon people had hair but no choice. Belly and shoulders did next to nothing on the realistic people: they were stretched along the bone instead of outwards.
- Fixed: a small picture per head says where hair is painted, and the whole hair takes the colour. 33 people offer it now; heads that are covered (scarf, cap, helmet) do not. Belly, shoulders and build are measured from the person, not from the bone.

## Round 30: people and animals
- Added: 32 realistic people (older people, children, office, hospital, kitchen, sport, police) and 11 animals (cow, bull, sheep, pig, donkey, two-humped camel, beagle, hen, duck, goose, sparrow). Children have no weapon or fighting clips.

## Round 31: things for maps
- Added: 167 props (street, market, house, kitchen, workshop, school, lamps, weapons, food), 16 buildings put together from wall kits, 58 shared surfaces for floors and walls. All CC0, licence and author on every one.
- Each came with 700 to 100,000 triangles and now has 700 to 6,000 for its size; what stops the player is built in.

## Round 32: kits
- Added: 47 kits with 4,573 pieces (city, race, trains, dungeon, castle, village, space, farm, shop, food, weapons and more), one scene per piece in metres with its body, one set of surfaces per kit, a grid for painting maps. All CC0.
- Fixed on the way: pale colours in three kits, lost colours in five, sizes in six.

## Round 33: places
- Added: 8 realistic and 15 cartoon places put together from the library: walls that stop you, a way for enemies, spots for the start, the enemies and the things. Two planets show the kits and the places; T takes you inside.

## Round 34: nature
- Added: 37 realistic rocks, trees and plants; forest, desert canyon, beach, country road, snowy pass. Real ground with hills, a path and rock where it is steep.
- Weak and fixed: the specimen of a 92 m cliff hid half of the realistic planet. The biggest rocks are now only in the places and the list.

## Round 35: cartoon people, animals, fish, monsters
- Added: 38 cartoon people, 8 land animals, an eagle, 7 for the sea, bat, red dragon, slime, a friendly robot; a sea planet for the fish.
- Fixed on the way: four farm animals had no walk (borrowed from the cow of the same pack and fitted), a dog, wolf and fox without colours or eyes, eyes that floated beside two monsters, white eagle and piranha.
- 27 of the new people can change the colour of their hair, checked with the renderer that browsers use.

## Round 36: what every kind of game needs
- New: docs/GAMES.md, counted from the library itself: 21 kinds of games, 76 needs. At the start 59 were met.
- Added for it: board games (116 pieces), sports (41), the bottom of the sea (35), 32 effects, all made here; spaceships and old ships; 53 little people, blocky people and cube animals with their own planet; two bosses; a football pitch, a boxing hall and a sea bed; hands for games seen through the eyes. Now 75 of 76 are met. Missing: realistic cars, no free ones found.

## Round 37: taking things out
- take.py brings a whole place with everything it is built of, a kit, or one piece; --find looks through all pieces. The game's own export does the same.
- Tested in empty projects: 560 entries, 4,814 pieces, 4,630 clips, 0 problems.
- Found: a kit and a kind had the same name (nature), so one hid the other. Fixed.

## Round 38: the browser build
- Weak: the real planet had grown to 361 MB, all of it before you could land. Now you land on 44 MB and the rest comes while you walk, the nearest first; what planets and places share comes once. All of it: 908 MB instead of 1.6 GB, the game file 9 MB instead of 40.
- Checked: every pack of the 10 planets and 31 places loads by itself (947 scenes, 0 missing). In a real browser: three planets, a place, and the hair colour changed with clicks.

## Round 39: from the library to a game that plays
- New: `take.py <folder> --start third|top|first|side` makes a small game with any place, hero, foe and thing to find. A gun sits in the hand by itself.
- Tested with a player that plays by itself in 7 games: it finds things, fights, wins or loses, 0 errors.
- Found by it: kerbs stopped the hero (also in this world). Kerbs and stairs are climbed now.

## Round 40: animals that can fight
- Weak: the 17 realistic animals only stood, walked and ran. Every one has an attack now (dogs and camels bite, bulls and goats butt, horses rear, birds peck), a hit and a death, with the feet held on the ground.
- Added from ours: a wolf, a wild boar with tusks, a zebra (the stripes are painted round the body itself), a crow, a white horse. 565 entries.

## Round 41: more real places
- Weak: realistic places had no hospital, shop, prison, petrol station or office, which horror, zombie, stealth and life games ask for most.
- Added: a hospital floor (three wards with beds, an operating room, stores, a wash room), a supermarket with full shelves, a prison block with 32 cells on two floors, a petrol station with its shop and road, offices with glass rooms. 36 places.

## Round 42: can everybody get there?
- New check: from the start of a place you must be able to walk to every enemy and every thing. 14 of 36 places failed: doors too narrow for the enemies' way, closed gates, a picture hanging in a doorway, a bed before a door, islands without a way, a pier with gaps.
- All fixed. Gates and doors open by themselves when somebody comes near (`shared/door.gd`, it can be locked for a key).

## Round 43: cars that look real
- The last missing thing on the list. No free realistic car was found, so six were made here from numbers: a small taxi, a saloon car, an off-road car, a pickup, a van and a city bus, 1.2 MB of video memory each. The wheels are separate, the paint takes any colour, the dust can be washed off. Five wrecks of them for zombie games.
- docs/GAMES.md: 76 of 76 needs are met.

## Round 44: a driving game, and which way you look
- `--start drive`: a car as the hero, foes to run into, things to find. Played by the test player in three places.
- Found on the way: in 9 places you began with your face to a wall or your back to the map. Fixed, and checked for every place from now on.

## Round 45: monsters that look real
- The realistic planet had zombies and nothing worse. Four more, made from our own zombies: a tall stalker, a brute, a burnt one whose cracks glow, a demon. The bones were made longer or wider and every move worked out again, so the feet stay on the ground.

## Round 46: everything alive can fight, and hold things
- 18 cartoon animals could only walk: now each attacks, gets hit and dies. The eagle flew backwards; it was turned round.
- `LibraryHold.tool()` puts a sword, an axe, a bat in anyone's hand, sized to the person. `--gun axe` in the starters. Played with an axe in the market against burnt zombies: works.

## Round 47: the anime planet
- It was the weakest planet: 5 people, 6 plants, no place. Now 12 people (four more samples of the same free set, three in other clothes and hair), three places made from scratch (a street in spring, a school, a classroom) and a kit of 45 pieces to build others.
- The walls, roofs and windows are drawn by the shader from their metres: no pictures, almost no video memory.
- The cherry trees were a dark pink; lighter now. Played: a sword fight in the school yard.

## Round 48: things to wear
- One person can now be ten: a kit of 28 things to put on, made from scratch: helmets, a turban, a tarboosh, hats, glasses, a gas mask, a backpack, a cape, wings. `LibraryHold.wear(person, piece)` measures the head or the back and sizes the thing, for realistic, cartoon and anime people alike.
- `--wear head_turban` in the starters. Played: a knight's helmet and a sword in the old fort against demons.
