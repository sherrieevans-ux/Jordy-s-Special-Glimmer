# Master Doll — Created in Blender Python (2026-12-16)

Blender 4.0.2 installed free via apt; doll built programmatically by `../build_master_doll.py` (rerun: `blender -b --python build_master_doll.py`, `SKIP_RENDER=1` to skip Cycles renders). VRoid Studio not used (no GUI/desktop session on this VM).

## Asset
- `assets/master-doll.glb` — 4,844,792 bytes, sha256 c88d9f057f99519514d239f2bbf31ac8317f2177b438b82bae3a44468ffaa6e5
- `assets/master-doll.blend` — editable source
- Default look: deep brown skin, large expressive eyes with lashes/highlights, black curly hair with rainbow streak curls, oversized pink bow, gold crown, fuchsia gown with light-pink scalloped underskirt + gold trim, pink shoes.
- Rig: 17 joints (Hips, Spine, Chest, Neck, Head, UpperArm/ForeArm/Hand L+R, UpperLeg/LowerLeg/Foot L+R), skinned meshes.
- Named customizable meshes: Body_Skin, Hair_Curls, Gown_Fuchsia, Shoes_Pink, Accessory_Bow, Accessory_Crown, Eyes_Expressive, Face_Details. Named materials (Skin_DeepBrown, Hair_Black, Gown_Fuchsia, Shoes_Pink, Bow_PinkSatin…) for runtime tinting.
- Animations in GLB: Walk, Dance, Wiggle, Jump, Twirl, Wave, Idle — genuine articulated bone keyframes (alternating legs/arms, knee bend, hip roll, jump crouch/air/land, full 360° twirl).

## Preview
`preview/index.html` (three.js GLTFLoader) loads `../assets/master-doll.glb`, animation buttons, skin/hair/gown/shoe color pickers, bow/crown toggles, drag to rotate. Local HTTP test: preview 200, GLB 200.
Renders: `preview/renders/master-doll.png`, walk/dance/wiggle frames, `master-doll-animation.gif` (Cycles CPU renders of the actual rig).

## Honest limits
- Procedural Blender doll: dimensional and cute, but not yet the photographic detail of the nine signature portraits; hair is sculpted curl spheres, gown is lathe geometry without cloth simulation, fingers/toes simplified.
- Skinning is rigid per-part (each part 100% one bone) — joints overlap to hide seams; elbows/knees bend cleanly, shoulders/hips may show seams at extremes.
- 4.7MB GLB — acceptable for preview; optimize (Draco/meshopt) before production.
- Next: refine sculpt/textures toward signature portraits, add hairstyle/outfit variant meshes sharing this skeleton, spring bones for hair/skirt, then nine presets.
- Not pushed to GitHub / not published from this task (parent to push to preview/dream-closet-3d).
