# DOCUMENTATION

## How it works
1. A **Character** describes its bones and its body parts.
2. **Sculptor** joins the parts into one mesh. **Rig** makes the skeleton.
3. Each **Motion** gives the pose for any moment `u` from 0 to 1. `bake()` turns it into keyframes.
4. **Springs** add follow-through to loose parts (backpack, braids, ears, tail).
5. **Studio** renders. **assemble.py** makes sheets, previews and the video.

## Classes
| Class | File | Job |
|---|---|---|
| `Palette` | `palette.py` | All colours and materials |
| `Sculptor` | `sculptor.py` | Shapes: `blob`, `tube`, `ring`, `star`, `dome`, `decal` |
| `Rig`, `Pose` | `rig.py` | Skeleton, and one frame of movement |
| `Studio` | `studio.py` | Camera, lights, rendering |
| `Builder` | `build.py` | Builds, renders and exports |
| `MotionCheck` | `check.py` | Tests feet and loops |
| `Clip`, `CharacterMedia`, `Showcase` | `assemble.py` | Sprite sheets, previews, video |
| `LogBook` | `logbook.py` | Writes `LOG.md` |
| `CharacterSheet` | `illustrator/CharacterSheet.jsx` | Illustrator sheet |

## Characters (`characters/`)
```
Character
├─ Farmer ─ Boy, Girl
├─ Sheep ─ Lamb
└─ SpaceChicken ─ Chick
```
| Class | Look |
|---|---|
| `Farmer` | Shared body in layers: body, suit, gear, helmet. Hidden props: watering can, star berry, water drops |
| `Boy` | Brown hair, mint details |
| `Girl` | Copper braids, pink details, star flower on the helmet |
| `Sheep` | Cloud wool, ram horns like little moons, star antenna, star bell |
| `Lamb` | Small sheep with a big head and no horns |
| `SpaceChicken` | Mint alien bird: planet ring with a moon, glowing antennas instead of a comb, comet tail |
| `Chick` | Round and yellow, wearing its spotted eggshell as a hat |

## Motions (`motions/`)
| Character | Motion | Loops | Notes |
|---|---|---|---|
| Farmer | `Idle` | yes | Breathing, blink |
| Farmer | `Walk`, `Run` | yes | Planted feet. Run is a `Walk` with bigger numbers |
| Farmer | `Wave` | yes | |
| Farmer | `Water` | yes | Pours, with falling drops |
| Farmer | `Harvest` | **no** | Crouch, pick, show the star berry |
| Farmer | `Cheer` | yes | Jump with happy eyes |
| Sheep | `Idle`, `Walk`, `Eat`, `Jump` | yes | |
| Bird | `Idle`, `Walk`, `Peck`, `Flutter` | yes | The moon circles the ring |

Babies use the same motions, but faster (`pace`) and with smaller steps (`scale_of`).

## Add something
- **Motion:** write a class with `name`, `seconds` and `pose(p, u, ch)`, then add it to `ALL` in that file.
- **Character:** extend `Character` (or an existing one), then add it to `characters/__init__.py`.
- Then run `check.py`, render, look at it, and update this file and `LOG.md`.

## Good to know
- Characters face -Y in Blender. Their left side ends in `.L`.
- Animations play in place. The game moves the character.
- The outline appears in renders and `.blend` files, but not in FBX or GLB. Unity needs its own outline shader.
- Sprites show one three-quarter view. Mirror them for the other side, or render more with `build.py --turn`.

## Home page (`src/homepage/`)
- `Build`: one `.apk` or `.zip` file and its button.
- `Game`: one folder in `builds/`, with its title, text, icon and builds.
- `Library`: finds the games and fills in `page.html`.
- `Handler`: answers the browser. Only private network addresses are answered, and only listed game files can be downloaded.
- `HomeServer`: starts the server (port 8090) and prints the phone address.

## Game art for Unity
- `game_export.py`: `GameMesh` bakes colour, corner shading, outline and glow into one light mesh. `GameExporter` writes the `.fbx` files and icons.
- `props/`: `Prop` is the base class. `land.py` (islands, trees, fence), `structures.py` (house, windmill, screen, bridge), `crops.py` (soil, three crops with three stages), `sky.py`, `icons.py`.
- `sounds.py`: `SoundBook` makes all sounds and the music from simple waves. `ui_art.py`: `UiArt` draws buttons, bubbles, particles and the app icon.
- App icon: `GameExporter.hero` renders the boy (`app_icon_front.png`), `UiArt.app_icon` adds the space background, a close-up for tiny sizes and a one-colour version. `GameBuilder.Icons` puts them in the Android and Windows builds. Copies are in `media/icon/`.

## Unity code (`src/unity/SpaceFarm/Assets/Scripts`)
- **Core:** `World` (connects everything), `Ground` (where you can walk), `Goals`, `SaveGame`, `SoundBox`, `Effects`, `SelfPlay` (test only, not in the released game).
- **Farmer:** `Farmer` (walking and doing tasks, remembers an early button press), `CharacterView` (matches steps to real speed).
- **Farm:** `FarmTask` with `PlantTask`, `WaterTask`, `HarvestTask`, `PetTask` (command pattern), `Plot`, `CropKind`.
- **Animals:** `Animal` with `Sheep` and `SpaceChicken`.
- **World:** `FollowCamera`, `Bubble`, `Pop` (squash and stretch), `Floater`.
- **UI:** `Stick`, `ActionButton`, `Hud`, `SafeArea`.
- **Editor:** `ArtImporter`, `SceneBuilder`, `HudBuilder`, `GameBuilder`.
- **Shaders:** `Toon` (soft light, rim light, outline, wind), `Sky`, `Sprite`.

`SceneBuilder` rebuilds the whole scene, so changes made by hand in `Farm.unity` are lost when it runs.
