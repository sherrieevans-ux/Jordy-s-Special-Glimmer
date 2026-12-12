# Jordy's Cartoon Project Standard

This is the portable production specification for a child-led anime-style cartoon project. It can be supplied as project context in ChatGPT; the installed **Jordy's Storyboard Director** skill also reads it. A Markdown document sets instructions, not an animation engine. Rendering requires an available image/video tool and may use paid credits.

## Contents
1. Child-facing workflow
2. Project folders
3. Canon and assets
4. Scene records
5. Production and quality
6. Persistence and handoff
7. Repositories

## 1. Child-facing workflow

Offer three big story cards: **Beginning → A little problem → How it ends**. Ask one question at a time: Who is your hero? What do they want? What gets in their way? How do they solve it? Offer choices without replacing the child's ideas. Accept rough drawings or dictated answers. Grow to six or more cards only when useful.

On each card show a character, place, action, feeling, and a short line of dialogue. Keep paths, licensing, model settings and payment controls in the grown-up view. These cards can be Excalidraw frames; saving a board does not automatically generate animation.

## 2. Project folders

Use one root per series or separate story world, with separate episode roots when needed. Do not mix another child's project or private family media into it.

| Project path | Keep here |
|---|---|
| `project.json` | Project identity, active canon revision, dimensions, frame rate, provider and budget |
| `canon/v001/story.json` | Approved premise, goal, ending and story rules |
| `canon/v001/brand.json` | Art direction, exact palette, line weight, shading, font and brand asset IDs |
| `canon/v001/characters.json` | Stable character IDs, immutable design facts, outfits, voice direction, reference IDs |
| `canon/v001/locations.json` | Stable place IDs, descriptions, layout anchors and reference IDs |
| `canon/v001/props.json` | Stable object IDs, design, ownership and reference IDs |
| `canon/v001/asset_manifest.json` | Allowed asset IDs, file paths, approval, checksums and rights |
| `brand/` | Logo, title cards, palette swatches and visual samples |
| `characters/CH001/` | Turnarounds, expressions, poses, outfits and scale chart |
| `locations/LOC001/` | Approved backgrounds and layout maps |
| `props/PR001/` | Reusable object sheets |
| `imagery/drafts/` | Unapproved visual ideas; never silently use as production references |
| `imagery/approved/` | Registered supporting imagery |
| `fonts/` and `fonts/licenses/` | Exact font files and their licenses |
| `audio/voices/` | Authorized recordings or voice configuration references |
| `audio/music/` and `audio/sfx/` | Licensed music and effects |
| `storyboards/board.json` | Ordered scene cards; canonical storyboard order |
| `storyboards/` | Editable `.excalidraw` board and PNG/PDF board exports |
| `scenes/SC001/spec.json` | Editable scene contract |
| `scenes/SC001/production/` | Compiled prompt, input manifest and preflight report |
| `scenes/SC001/takes/SC001-t001/` | Immutable generated stills, clips, audio, prompts and settings |
| `exports/` | Reviewed final MP4, subtitles and thumbnails |
| `checks/decisions.json` | Creative decisions and exact scope of approval |
| `checks/` | Visual checks, continuity notes, selected takes and handoff |
| `archive/` | Superseded project material; never a default reference source |

Initialize a fresh project using the installed skill's `scripts/studio_project.py init PROJECT_ROOT --title "My story"`. It refuses an existing directory and creates a three-card draft. It does not invent approved characters, generate art, download fonts, or charge for rendering. Character-specific folders are created as characters are added.

## 3. Canon and assets

Treat `project.json`'s `active_canon` as the only active revision. Preserve older revisions for recovery. A later chat message becomes canon only when the relevant records and decision log have been updated. If a rule changes, create `v002`, record why, update the active revision, and review affected scenes. Retain their old takes and mark them stale.

Write `status: "draft"` until the user accepts a concrete proposal. Record who decided, what scope they accepted and when in `checks/decisions.json`. Existing explicit authorization counts; do not ask for repeated permission to do already authorized work.

### Character record example

This is a schema example, **not Jordy's chosen protagonist or an approved design**. Put records in `characters.json` under a `characters` array. Replace every example fact with the child's accepted design.

```json
{
  "id": "CH001",
  "status": "draft",
  "name": "Suggested flower hero",
  "description": "An original flower character; exact design to be chosen.",
  "identity_lock": "Specify petal count, face shape, eye geometry, colors and distinguishing marks.",
  "proportions": "Specify head/body ratio, stem length, leaf placement and size relative to other characters.",
  "voice_direction": "Specify delivery and an authorized voice or recording; do not invent a clone.",
  "reference_asset_ids": ["IMG-CH001-MODEL-v001"],
  "outfits": [{
    "id": "LOOK001",
    "status": "draft",
    "description": "Specify exact default appearance, including no clothing if appropriate.",
    "reference_asset_ids": ["IMG-CH001-LOOK001-v001"]
  }]
}
```

Make a real visual model sheet before scene art: front, side, three-quarter, expressions and size comparison. Preserve limb/petal counts, shape, eye spacing, markings, hair silhouette, skin/fur/petal colors and costumes. Use descriptive anime art direction rather than borrowed franchise characters. Never substitute a new hero generated independently for each scene.

Locations and props follow the same basic shape: `id`, `status`, `description`, `reference_asset_ids`; include layout anchors, scale and ownership in their written design facts. Store them under `locations` and `props` arrays in their respective files.

### Asset allowlist example

Put records in `asset_manifest.json` under `assets`. Register real files only. Compute SHA-256 from file bytes; never fill in a made-up hash.

```json
{
  "id": "IMG-CH001-MODEL-v001",
  "type": "image",
  "path": "characters/CH001/model-v001.png",
  "sha256": "REPLACE_WITH_ACTUAL_SHA256",
  "status": "draft",
  "provenance": "Describe who created it, tool if used, and source.",
  "license": "Record actual rights or mark unknown.",
  "commercial_use": null
}
```

Asset types include `image`, `font`, `audio` and `video`. Paths must stay inside this project; disallow traversal and external symlinks. Every used font is an approved `font` asset with its license; a system fallback must be explicitly declared in the brand specification. Do not download random fonts or borrow a look from another project when a reference is missing.

The allowlist means **use these approved files and written design facts as creative references**. It does not erase a model's training data or mechanically guarantee identical images. Attach actual reference images to tools; a local filename written in a prompt is not an attachment.

## 4. Scene records

Use permanent IDs (`SC001`, `SC002`) independent of card order. Keep the desired order in `storyboards/board.json`:

```json
{
  "status": "draft",
  "cards": [
    {"scene_id": "SC001", "label": "Beginning", "summary": "Child's chosen opening."},
    {"scene_id": "SC002", "label": "A little problem", "summary": "Child's chosen obstacle."},
    {"scene_id": "SC003", "label": "How it ends", "summary": "Child's chosen resolution."}
  ]
}
```

For each card create a specification. This example remains a proposal, not an approved story:

```json
{
  "scene_id": "SC001",
  "canon_version": "v001",
  "status": "draft",
  "purpose": "Introduce the hero's wish.",
  "characters": [{"id": "CH001", "outfit_id": "LOOK001"}],
  "location_id": "LOC001",
  "prop_ids": [],
  "imagery_asset_ids": [],
  "action": "The hero looks toward a place they want to visit.",
  "feeling": "Curious",
  "dialogue": [{"character_id": "CH001", "text": "What is over there?"}],
  "camera": "Steady medium shot; no sudden cuts.",
  "duration_seconds": 5,
  "entry_state": {"location": "LOC001", "hero_position": "left", "held_props": [], "mood": "curious"},
  "exit_state": {"location": "LOC001", "hero_position": "left", "held_props": [], "mood": "curious"},
  "transition_reason": ""
}
```

State keys can include screen position, facing, clothing, held/placed objects, object condition, emotion, time and weather. Carry exit state into the next scene's entry. Explain every intentional difference through `transition_reason`. The helper checks declared state consistency, not whether all narrative facts were supplied or drawn correctly. Review that separately.

## 5. Production and quality

1. Draft plot, characters and cards before using video credits.
2. Resolve the visual canon with actual reference sheets and recorded creative decisions.
3. Fill and approve a scene. Run `studio_project.py compile PROJECT_ROOT SC001`.
4. The compiler blocks unknown IDs, unapproved records, stale revisions, missing images, changed file hashes, invalid paths, missing design fields and unexplained state changes.
5. Read the scoped prompt and input manifest. Attach only their approved visual files to the image/video tool. Do not improvise missing assets from online searches or other projects.
6. Create a preview still, inspect it against the character sheet, then animate. Match face, proportions, petal/limb count, palette, outfit, layout and story state. Repair only the failed scene.
7. Keep takes immutable, select one explicitly, and record generation settings and reference hashes. Do not present a prompt as a finished cartoon.
8. Treat audio as a production asset. Use licensed voices/music or authorized recordings, not unapproved voice clones. Review generated speech and captions for the child's intended meaning.
9. Record the budget and the exact scope of authorized spending. Do not automatically buy credits, subscriptions, or retries. Planning does not incur third-party video costs; rendering may.
10. Mark final delivery separately from a preview. Unknown asset rights block a commercial-ready claim. A provider's commercial-use permission does not guarantee monetization approval or exclusive rights.

The helper always reports `commercial_ready: false` and requires visual review. It does not determine legal rights, automatically approve output, render media, or certify professional quality. Verify final MP4 dimensions, duration, audio and playback with available media tools before marking it delivered. Adapt clip duration and reference count to the actual provider; report limits instead of quietly dropping character sheets.

## 6. Persistence and handoff

Save canon, references, board, scene specs, accepted takes, license records and a short `checks/handoff.md` together. Record what exists, what is draft, current canon, chosen takes, remaining budget and next action. Save durably with the file tools available in the session; an installed skill does not itself store all subsequent projects.

Do not place private story drafts into a public website deployment. Website updates must not overwrite the creative archive, diary or reading database. Publishing is a separate adult-authorized action. If a project is inaccessible in a new session, retrieve its exact saved revision or ask for the saved project; do not reconstruct an allegedly identical character from memory.

## 7. Repositories reviewed on December 12, 2026

- [Excalidraw](https://github.com/excalidraw/excalidraw): recommended browser drawing/frames foundation, MIT licensed. A child-friendly storyboard wrapper would be additional development, not something this document installs on the website.
- [Wonder Unit Storyboarder](https://github.com/wonderunit/storyboarder): purpose-built desktop storyboard/animatic alternative. Treat the repository pages as adult setup resources.
- [Community Storyboard Director](https://github.com/kevinchin12/storyboard-director): MIT-licensed Codex workflow for shot planning, line-art boards, review and ordered prompts. Its dependencies have not been installed or render-tested here. The installed Jordy skill is newly authored and uses a stricter image-reference workflow rather than importing this repository wholesale.

**Starting request:** “Use Jordy's Storyboard Director. Help us make a three-scene original anime cartoon. Ask Jordy one question at a time and keep the same character design in every scene.”
