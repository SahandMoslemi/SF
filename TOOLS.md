# TOOLS

| Tool | Version | Used for |
|---|---|---|
| Blender | 5.3.1 | Modelling, skeletons, animation, rendering, FBX and GLB export |
| Adobe Illustrator 2027 | 31.0.1 | Character sheet |
| FFmpeg | 9.1 (full build, gyan.dev) | Showcase video, audio from the teaching videos |
| Python | 3.12.10 | Sprite sheets, previews, log |
| Claude Code | model Claude Opus 5.6 | Wrote the code and documents |

## Python packages (`requirements/requirements.txt`)
| Package | Version | Used for |
|---|---|---|
| faster-whisper | 1.2.1 | Turning video speech into text (model: small) |
| numpy | 2.6.0 | Number handling |
| opencv-python-headless | 5.1.0.95 | Reading video frames |
| pillow | 13.0.0 | Sprite sheets and previews |

## Not installed yet
| Tool | Needed for |
|---|---|
| Unity Hub and Unity LTS with Android Build Support | The game itself |

## Home page server
Uses only Python's standard library, run with `requirements/.venv`. Port 8090, because another program uses 8080.
Windows Firewall rule "Space Farm home page (8090)": lets devices on the same Private Wi-Fi reach port 8090. The home Wi-Fi was set to Private for this.
To undo the rule, run in PowerShell as administrator: `Remove-NetFirewallRule -Name SpaceFarmHomePage`

## Game
- Unity 6.7 LTS (6000.7.1f1) with Android Build Support, Universal Render Pipeline and Input System.
- fonttools: made the bold font file. Font: Baloo 2, free under the Open Font License (`Assets/Fonts/Baloo2-LICENSE.txt`).
