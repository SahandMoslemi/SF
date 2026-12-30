# Space Farm

A cute farming game for phones, set on small floating islands in space. It will be made in Unity.
This folder currently holds the first animated characters.

## Characters
| Character | Motions |
|---|---|
| Boy, Girl | idle, walk, run, wave, water, harvest, cheer |
| Space sheep, Lamb | idle, walk, eat, jump |
| Space chicken, Chick | idle, walk, peck, flutter |

Start with `media/showcase.mp4` and `media/character_sheet.png`.

## Folders
| Path | Contents |
|---|---|
| `idea/` | Style picture and teaching videos |
| `media/<character>/` | Finished files for each character |
| `src/spacefarm/` | Python code that builds and animates the characters |
| `src/illustrator/` | Script that draws the character sheet |
| `requirements/` | Python packages |

Each character folder has:
- `.fbx` for Unity (3D model, skeleton and all motions)
- `.glb` for other engines and web viewers
- `.blend` to edit in Blender
- `sprites/` transparent sprite sheets for a 2D game
- `animated/` moving previews (open them in a browser)
- `motions.json` frame counts, sheet layout and walking speed

## Use in Unity
**3D:** drag the `.fbx` into `Assets`. Rig: Generic. Turn on *Loop Time* for looping motions.
**2D:** import a sheet from `sprites/`, set *Sprite Mode* to Multiple, and slice by cell size 256 x 256.
Move a walking character at `speed_m_per_s` from `motions.json`, or its feet will slide.

## Build again
Run these in PowerShell from this folder. `FRAMES` is any temporary folder.
```powershell
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
& $blender -b --factory-startup -P src/spacefarm/check.py
& $blender -b --factory-startup -P src/spacefarm/build.py -- --frames FRAMES --export
requirements\.venv\Scripts\python.exe src/spacefarm/assemble.py FRAMES
requirements\.venv\Scripts\python.exe src/spacefarm/assemble.py FRAMES --showcase
powershell -ExecutionPolicy Bypass -File src/illustrator/make_sheet.ps1
```

## Other files
[RULES.md](RULES.md) · [TOOLS.md](TOOLS.md) · [DOCUMENTATION.md](DOCUMENTATION.md) · [LOG.md](LOG.md)

## Download the games on your phone
1. Double-click `start_server.bat` and keep its window open.
2. On a phone on the same Wi-Fi, open the "On your phone" address it shows.
3. Tap the download button.

Each folder in `builds/` is one game: put its `.apk` (Android) or `.zip` (Windows) there. The page shows the newest of each.
Optional: `game.json` (title, about) and `icon.png`.

## The game (Unity)
The Unity project is `src/unity/SpaceFarm` (Unity 6.7). Open it from Unity Hub with **Add project from disk**, then open `Assets/Scenes/Farm`.

**How to play:** walk with the left stick. The big button plants, waters, harvests or says hello, depending on what is near. Tap the face to switch between boy and girl. 5 harvests bring a lamb, 12 bring a chick. The farm is saved.
On a PC: arrow keys or WASD, and Space.

**Build it again** (close Unity first, in Git Bash):
- `src/unity/unity.sh Android` makes `Build/Android/*.apk`. Copy it to `builds/space_farm/`.
- `src/unity/unity.sh SelfPlay`, then `src/unity/selfplay.sh`: three games play themselves at once, check the rules and take pictures.
