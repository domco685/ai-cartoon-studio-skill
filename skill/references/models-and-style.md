# Models, Style Block, Character Refs (Higgsfield)

## Models
- **Stills:** `nano_banana_pro` — resolution `2k`, aspect `9:16`, image-to-image. Pass the
  character ref(s) with role `image`. ≈2 cr each.
- **Animation:** `wan2_7` — start_image (the still, or a prior generation job_id works directly)
  + audio (uploaded ElevenLabs mp3). 720p default. **Max 2 medias** (so start+end OR
  start+audio, not all three). Cap 15s. Directable expression via prompt — this is why we keep
  talking shots on Wan (omnihuman on fal can't act).
- **Music:** `sonilo_music` (duration in seconds) — gentle storybook bed, ~2 min.
- Submit via Higgsfield MCP `generate_image` / `generate_video`; poll `job_status(sync:true)`;
  download the `rawUrl`. If a `preset_recommendation` notice returns, resubmit with
  `declined_preset_id` set. Plan cap: ~6 concurrent video jobs.
- **Avoid `seedance_2_0`** (expensive; audio-reference lip-sync fails).

## 3D Pixar style block (prefix every still prompt)
"High-end Pixar / DreamWorks 3D animated render, soft glossy plush subsurface feathers/fur,
soft global-illumination + gentle rim light, shallow depth of field, big sparkling expressive
eyes, feature-film quality; keep the character's identity, colors and markings exactly as the
reference." For dialogue shots add: open beak / talking mouth. Describe Hoots explicitly:
"round orange owl, green knitted acorn-cap hat, green leaf bandana, big warm brown eyes, small
yellow beak and yellow feet" (+ signature accessory in finale shots).

## Character reference media IDs (Higgsfield) — reuse for consistency
| Character | Media ID |
|---|---|
| <CHARACTER_NAME> (standing 2D ref) | `<CHARACTER_REF_MEDIA_ID>` |
| <CHARACTER_NAME> (flying 2D ref)   | `<CHARACTER_REF2_MEDIA_ID>` |
| Henrietta Hoot                  | `<MENTOR_REF_MEDIA_ID>` |
| J.J. Owlington                  | `<SUPPORTING1_REF_MEDIA_ID>` |
| Mindy                           | `<SUPPORTING2_REF_MEDIA_ID>` |
| 3D Hoots talking keyframe (open mouth) | `<CHARACTER_TALKING_KEYFRAME_ID>` |

3D character look sheet + more IDs: `3d/style-bible-3d.md`. Source art: `<your-character-art-folder>/`.
Multi-character stills: pass both refs (role `image`) and call them "reference 1 / reference 2".

## Lip-sync recipe (Wan 2.7)
Open-mouth keyframe + "big, exaggerated, CONTROLLED beak movements synced to the voice; beak
moves ONLY while words are spoken, closed during pauses, emoting with eyes/brows" + an
expression arc matching the line. Verify with the `lipsync-qa` skill.
