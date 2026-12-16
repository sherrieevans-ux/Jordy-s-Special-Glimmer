# Jordy's Dream Closet — Master 3D Doll: Findings (2026-12-16)

## Honest conclusion
No free/open-source download found that is BOTH (a) beautiful dimensional chibi doll matching the nine signature portraits AND (b) rigged with interchangeable clothing/hair/skin + walk/dance/jump/hip clips. Claiming otherwise would repeat the flat-doll mistake. The doll must be CREATED once (free tools below), then everything else is reusable.

## Verified options
| Option | License | Rig/clips | Modular? | Verdict |
|---|---|---|---|---|
| VRoid Studio (pixiv) create own avatar, export VRM | Free; own creations usable commercially; pixiv preset content terms apply, AvatarSample A-C are NOT CC0 and must not power a character-creation service — do NOT use samples as master | Humanoid bones, spring hair/clothes, expressions/blink | Yes in Studio: hair, outfits, skin, eyes; export variants or separate meshes in Blender | BEST route to beauty: large eyes, dimensional hair/clothes. Anime proportions, chibi-ize via face/body sliders |
| VRoid CC0 base/hair samples (beta) | CC0 per pixiv FAQ (base models, hair samples, Shino/Fumiriya) | VRM 0.x, ~54 bones, spring bones | Starting point in Blender only; Studio cannot reopen VRM | Possible Blender base; verify each file's embedded meta before use |
| Quaternius Casual Female / Ultimate Modular Women | CC0 1.0 | 23 joints, 17 clips (Casual Female GLB 1.7MB, 6,624 tris); Modular Women separate parts | Modular pack parts swap | Best CC0 animation/modular PROOF, but adult low-poly — fails visual standard |
| Quaternius Universal Animation Library | CC0 1.0 | 120+ clips incl walk/dance/jump/hip/emotes, GLB/FBX/.blend | Retarget to humanoid rig | Use for clips |
| Kenney Mini Characters Female A | CC0 1.0 | GLB 273KB, 876 tris, 7 joints, 32 clips incl walk/jump | Palette texture only | Chibi proportions but primitive — prohibited look; pipeline test only |
| MakeHuman + MPFB2 Blender | Software AGPLv3; generated meshes/assets CC0 | Game-engine/Mixamo rigs, clothing/hair proxies | Yes | Realistic human, not chibi doll; useful skin/clothing reference only |
| Mixamo animations | Free Adobe ID; royalty-free personal/commercial/non-profit incl games | Walk/dance/jump/hip-hop etc FBX | Retarget; three-vrm has Mixamo rig map (MIT) | Good clip source; account needed, no API |
| three.js / @pixiv/three-vrm | MIT / MIT | VRM loader, humanoid bones, expressions, spring bones | Runtime attach accessories to bones | Runtime stack |

Sources: shapeweld.com/free-vrm-models/vroid-samples; github.com/madjin/vrm-samples (AvatarSample not CC0 warning); app.cinevva.com/guides/free-character-animations-rigging (Quaternius/Kenney CC0, sizes/clips); kenney.nl/assets/mini-characters; quaternius.com packs; makehumancommunity.org.

## Recommended build (one doll, nine presets)
1. Create master in VRoid Studio: childlike proportions (large head/eyes, short body), deep brown skin default, black curly hair + pink bow, fuchsia gown = Princess Jordy preset. Export VRM.
2. Blender (free): split/keep named meshes Body/Hair/Outfit/Shoes/Accessory; add sockets (Head, Chest, Hip, FootL/R, Back for wings); export GLB with skin weights preserved. Clothing/hair variants as separate GLBs sharing same skeleton — swap mesh, never character.
3. Animations: Quaternius UAL CC0 clips retargeted in Blender (walk, dance, jump, hip sway/wiggle, wave, idle, pose) + procedural twirl = root Y rotation WITH skirt/hair spring bones (not flat image). Export clips in master GLB.
4. Runtime: three.js + three-vrm (MIT), preview/index.html in this folder loads assets/master-doll.glb, clip buttons, skin tint on Body material, accessory attach demo.
5. Nine presets = saved JSON {skin, hairMesh, hairColor, outfitMesh, shoes, accessory} applied to same doll.

## Acceptance test before wardrobe work
One doll on phone: walk (legs alternate, moves forward), dance (arms/legs/hips), jump (knees bend/land), wiggle (hips), twirl (body+skirt/hair), wave, idle blink. Change skin/hair/outfit/shoes one at a time — identity and other choices unchanged. Screen-record it.
