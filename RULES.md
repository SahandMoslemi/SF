# RULES

## Everytime rules
Read these at every new command from the owner, and before every action.

1. **Read this section first.**
2. **Log every step in `LOG.md`** with date, time, what was done and the result. Log failures too.
   `python src/spacefarm/logbook.py "what I did" "result"`
3. Keep answers to the owner **short**.
4. `idea/1.jpg` is the **style** reference. The `idea/teach*.mp4` videos are for **technique only**, never design.
5. Code goes in `src/`, finished art in `media/`, dependencies in `requirements/`. Never edit `idea/`.
6. Keep code **object oriented**: one class per character, one class per motion.
7. When a character, motion or class changes, update `DOCUMENTATION.md`. When a tool changes, update `TOOLS.md`.
8. Look at the rendered result before calling something done.
9. Ask before deleting the owner's files, spending money or using a paid service.

## Decisions
- 2026-12-30: the game is **3D** in Unity. Use the `.fbx` files; sprites are only for icons and previews.
- 2026-12-31: Unity uses light models with one shared material (`game_export.py`), not the full `media/*.fbx`. New models must go through it.
- 2026-12-31: run the self-playing test and look at its pictures before giving the owner a new build.

## Style rules (from `idea/1.jpg`)
- Chibi: the helmet is about half of the body height. Round shapes, no sharp corners.
- Soft pastels: cream suits, warm brown leather, mint, lavender, peach. No pure black or white.
- Thin warm-brown outline, soft warm key light, lavender fill light.
- Camera looks down from a three-quarter angle.
- The space chicken must not look like a real chicken.

## Advices
Taken from the 14 teaching videos.

### teach1: directing scale
| Keyword | How to use it |
|---|---|
| Low angle | Look up at something to make it feel big |
| Slow steps | Big things move slowly, small things move quickly |
| Tiny things | Put birds, a cabin or a boat nearby to show scale |
| Haze | Fade far parts |
| Ground shake | A heavy hit moves the camera |
| Late sound | See the hit first, hear it a moment later |

Lesson: do not ask for "make it huge". Describe the camera, timing and surroundings.
**Here:** the chick and lamb use quicker steps than the adults. Use the rest for planets and big creatures.

### teach2: ten animation keywords
| Keyword | How to use it |
|---|---|
| Motion capture | Copy real movement; the CMU library is free |
| Foot planting | A foot on the ground must not slide |
| Follow-through | The body moves first, loose parts arrive later |
| Contact sparks | Small particles where things touch |
| Cloth simulation | Clothing reacts to the body |
| Rim light | A light from behind separates the character from the background |
| Smoke trail | Fast moves leave a trail |
| Hit stop | Freeze about 3 frames on impact |
| Speed ramp | Mix slow and fast inside one move |
| Orbit camera | Move the camera around a frozen moment |

**Here:** foot planting, follow-through, rim light and speed ramp are used now.
Contact particles and hit stop belong in Unity (digging, watering, harvesting).

### teach3: clothes in layers
1. Body first. 2. Cloth over the body. 3. Armor or gear over the cloth. 4. Then make it walk, so everything moves together.
Clothes that are only painted on look fake.
**Here:** body, then suit, then belt, helmet and backpack as real geometry on one skeleton.

### teach4: a character made entirely by code
- Make a character sheet first, then build from it.
- Blender + Python can make the mesh, bones, hair and wind.
- Heavy renders can go to a rented GPU. Colour and sound are done last.
- The video uses Higgsfield and Epidemic Sound. **These may cost money and are not used here.**

### teach5: responsive controls (for Unity)
- **Command pattern:** turn each action (water, dig, plant) into an object.
- **Input buffer:** if an action is blocked, queue it and run it as soon as possible.
- The same objects give delay, cancel, undo, redo and replay. Useful for placing farm items.
- Skip it when something only needs to happen right now; just call the function.

### teaching6: better animal motion
Order of work: study how the animal moves, set speed and step length, set joint limits, lock planted paws,
turn hips and chest in opposite directions, offset the joint timing, then check for slides and snaps.
- Compare joint angles with a real animal. Move the whole body: the chest breathes and the spine bends.
- Hunt down every pop: plot how suddenly each joint moves and smooth the worst one.
- Fix the timing last. In the video 0.53 s per stride looked rushed and 0.80 s looked natural.

**Here:** planted feet, offset timing and breathing are done. Still to add: a "pop" test in `check.py`, and a bending spine for the sheep.

### teach7: stylized water effects (no speech, watched only)
Bright core, darker see-through edge, droplets breaking off the end, a short flash on contact, then a quick fade.
**Here:** use the same recipe, small and soft, for the watering can splash. The video advertises an effects pack; it is not used.

### teach8, teach12, teach13: words that make a scene look good
| Keyword | What it does | On a phone |
|---|---|---|
| Soft shadows | No hard shadow edges | Yes, one light only |
| Ambient occlusion | Dark corners, so things do not float | Bake it |
| Procedural noise / textures | Ground is never one flat colour | Yes, bake to a texture |
| Alpha masking | Leaves and grass cut from flat cards | Few only, overlap is slow |
| GPU instancing | One plant drawn many times | **Yes, for crops and grass** |
| Emissive + bloom | Lamps, stars and crystals glow | Yes, low quality, bright things only |
| Fresnel rim light | The hero stands out from the background | **Yes, cheap in a shader** |
| Fog / haze | Far islands fade, the world feels big | Simple distance fog, not volumetric |
| Tone mapping (ACES) | Film-like final colours | Test it, it can dull our pastels |
| Particles | Mist, spray, rain | Yes, small numbers |
| Flow map | Water texture follows the current | Yes, for a stream or waterfall |
| Depth absorption | Deeper water looks darker | Fake it with a colour gradient |
| Roughness map | Decides what shines | Yes |
| Normal map | Bumps without geometry | Rarely, our style is smooth |
| Subsurface scattering | Light glows through leaves | Fake it with a lighter leaf colour |
| Inverse kinematics | Hands and feet reach a target | Yes |
| Cloth simulation | Moving cloth | Use our springs instead |
| Planar reflection, caustics, displacement mapping | Realistic water and rock | Too heavy or not our style |
| Gerstner waves, buoyancy, Jacobian foam, raymarched clouds, fractal lightning, Voronoi fracture, fractal trees | Oceans, storms, destruction, realistic trees | Not needed now |

Lesson: name the exact technique instead of saying "make it epic".

### teach9: layered sound
One strong action is several sounds stacked: swing, fire, hit, boom, growl, embers.
**Here:** watering = can tilt + pour + drops on soil + small sparkle. Harvest = rustle + pop + happy chime.

### teach10: speed without losing the look
1. Measure first (GPU timers). In the video, night fog alone took about 30% of the GPU time.
2. Fix the biggest cost, not a guess.
3. Write down what must **not** change in the look.
4. Change the resolution in small steps, up and down.
5. Compare before and after with the same test, by day and by night.

**Here:** target a stable 60 FPS on a real phone. Measure with the Unity Profiler.

### teach11: edge decals
Thin strips of geometry along edges add worn, detailed borders without modelling them.
**Here:** mostly for realistic art. Could be used for grass edges on the islands. The add-on is only offered for a comment, so it is not used.

### teaching-important-repos: game building blocks
The video names five repositories. The other five are only offered for a comment, so they are not listed here.

| Repository | What it does | For this Unity game |
|---|---|---|
| https://github.com/jrouwe/JoltPhysics | Physics engine | Not needed, Unity has physics |
| https://github.com/TokisanGames/Terrain3D | Large landscapes for Godot | No, Godot only |
| https://github.com/effekseer/Effekseer | Particle effects editor | **Useful:** water, sparkles, harvest pops |
| https://github.com/effekseer/EffekseerForUnity | Plays those effects in Unity | **Useful** (found separately, not in the video) |
| https://github.com/Zylann/godot_voxel | Diggable worlds for Godot | No, Godot only |
| https://github.com/recastnavigation/recastnavigation | Path finding and crowds | Try Unity's own NavMesh first for animals |

### Useful repositories
| Repository | Use |
|---|---|
| https://github.com/ahujasid/blender-mcp | Control an open Blender from an AI chat |
| https://github.com/makehumancommunity/mpfb2 | MakeHuman bodies inside Blender |
| https://github.com/makehumancommunity/makehuman | Standalone human body maker |
| https://github.com/una-dinosauria/cmu-mocap | CMU motion capture as BVH files |
| https://github.com/KhronosGroup/glTF-Blender-IO | Blender's GLB exporter |
| https://github.com/atteneder/glTFast | Load GLB files in Unity |
| https://github.com/Unity-Technologies/InputSystem | Unity input |
| https://github.com/Unity-Technologies/game-programming-patterns-demo | Command pattern example in Unity |

Check each licence before shipping anything from them. None of them are used in the current characters.
