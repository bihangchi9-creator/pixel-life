# Prompt Patterns & Visual Debugging Guide

Battle-tested prompt templates and failure-mode fixes for `pixel-life` (像素人生 / Pixel Life).

---

## 1. Avatar Prompt Template (1:1 Square)

Use this structure when invoking an image generation tool/subagent. Always pass:
1. A clean **Pixel Style Reference** (either the user's baseline pixel avatar or one of `examples/*/avatar.png`).
2. The **Real Photo Subject Reference** (for hairstyle and outfit).

```text
Generate ONE 1:1 square minimalist retro pixel art avatar.

Reference images:
- Pixel Style & Proportion Anchor: <path_to_style_anchor_avatar>
- Real Photo Subject Reference: <path_to_real_photo>

CRITICAL STYLE RULES:
- Exact same minimalist retro pixel art craft as the Pixel Style Anchor: crisp visible
  square pixels (8x8 cell scale on 1024x1024), clean 1-pixel dark outlines, flat color
  fills with minimal shading, NO smooth gradients, NO anti-aliasing, NO glossy anime
  shading, NO realistic facial features.
- Cohesive restrained 5-6 color palette: <list 5-6 hex tones>.

FACE RULES (CRITICAL):
- COMPLETELY FACELESS BLANK SKIN: NO eyes, NO eyebrows, NO nose, NO mouth!
- Preserve ONLY the subject's signature facial marks:
  - [For mole persona]: Two tiny single-cell (1px grid) dark moles on the left cheek/jaw
    matching the Pixel Style Anchor. The right half of the face MUST be 100% blank skin.
  - [For piercing persona]: Preserve ONLY the vertical silver eyebrow piercing (two
    stacked crisp silver pixel studs on the viewer's left brow) on completely blank skin.

HAIRSTYLE (MATCH REAL PHOTO, NOT GENERIC TEMPLATE):
- Crown profile: <e.g., low natural close-fitting crown / softly rounded short spiky crew-cut / cap pulled low>
- Bangs: <e.g., exposed forehead with irregular short hairline / airy wispy straight bangs / soft side-swept bangs>
- Ears & nape: <e.g., cleanly exposed ears with straight dark nape hair peeking behind neck>

OUTFIT & BACKDROP:
- Outfit: <specific knit textures, stripes, collar patterns, backpack straps, zip hoodies, logos un-mirrored>
- Background: Completely flat solid <color name + hex> harmonizing with the paired 16:9 background.
```

---

## 2. Real-Scene Background Prompt Template (16:9 Widescreen)

Always explicitly forbid copying template props from previous banners.

```text
Generate ONE 16:9 widescreen minimalist retro pixel art background.

Reference images:
- Pixel Rendering Craft Anchor ONLY (match pixel grid density and crisp 1px outlines —
  DO NOT reuse its layout, lake, vending machine, bench, moon, or birds!): <path_to_style_bg>
- Real Scene Photo Reference: <path_to_real_scene_photo>

CRITICAL STYLE & PALETTE RULES:
- Exact same minimalist retro pixel art craft: crisp visible square pixels, clean 1px
  dark outlines, flat low-to-medium saturation color blocks, NO smooth gradients, NO
  anti-aliasing, NO blurry glow filters, NO cluttered crowds.
- Cohesive palette harmonizing with the paired 1:1 avatar backdrop: <5-6 hex colors>.

REAL SCENE COMPOSITION (TRANSLATE THE PHOTO DIRECTLY):
- Omit distracting foreground elements (people blocking the frame, legs/shoes, giant
  commercial signboards) so the 16:9 frame works cleanly as a calm profile banner.
- Foreground: <e.g., blue-and-white striped bridge railing / sunlit grass slope / wet
  pavement with parked e-scooters / red-brown brick coastal walkway>
- Midground: <e.g., calm river with vertical stepped pixel reflections / park road with
  tiny parked cars / deep coastal sea>
- Landmark & Horizon: <e.g., faceted magenta theater / ancient ivy-draped city gate
  with red lanterns / distant hill with slender pagoda spire / flat-topped cliff island>
- Sky & Upper Framing: <e.g., arching banyan canopy / stepped dithered sunset bands /
  clean winter sky / uncluttered deep night sky>
```

---

## 3. Hairstyle Vocabulary Cheat Sheet

Small wording changes dramatically alter pixel silhouettes:

| Real Hair Type | What to Write | What to Explicitly Avoid |
| :--- | :--- | :--- |
| 中学生短毛寸 (Short spiky crew-cut) | "softly rounded top silhouette with fine short upright pixel tufts, irregular natural short forehead hairline, naturally tapered short sides" | Avoid "flat-top" alone (causes boxy Minecraft rectangle) or "buzz cut" alone (causes bald round egg) |
| 顺直自然短发 + 小狼尾 (Sleek straight short hair + nape) | "low-profile natural crown hugging the head, airy wispy straight bangs, cleanly exposed ears, sleek straight dark nape hair peeking behind the neck" | Avoid "full rounded volume" (causes giant round mushroom/coconut helmet) |
| 鸭舌帽 + 碎发 (Cap + mullet) | "cap pulled low with thinner wispy straight bangs peeking just under the brim, distinct feathered nape tail behind ears" | Avoid leaving wide puffy anime side chunks under the cap |
| 清爽前梳短发 (Short two-block crop) | "naturally fluffy short two-block forward crop, soft downward-brushing textured bangs, neatly trimmed short sides above ears" | Avoid "side-parted" without restraint (causes dramatic emo triangular forehead split) |

---

## 4. Common Failure Modes & Fixes

1. **Image model turns a left-cheek mole into an eye (and adds a second eye on the right)**
   - *Cause*: Whenever a hairstyle exposes the forehead, models assume a mid-face dot is an eye and symmetrically add a second eye.
   - *Fix*: State `COMPLETELY FACELESS BLANK SKIN — ZERO EYES, ZERO EYEBROWS, RIGHT HALF OF FACE 100% BLANK`, then run `scripts/align_pixel_marks.py` to deterministically erase any stray dots and stamp exact `8×8` marks.
2. **Draft Silhouette Anchoring ("越改越怪")**
   - *Cause*: Passing a flawed previous draft (e.g., giant mushroom hair) as a reference when asking for a hairstyle fix causes the model to trace the bad silhouette.
   - *Fix*: Remove the bad draft from the reference list entirely. Pass only the clean baseline style anchor + real photos (or an earlier draft that already had good head proportions).
3. **Mirrored Text on Selfies**
   - *Cause*: Mirror selfies flip chest logos (e.g., `I ❤️ NY` appears as `❤️ I / YN`).
   - *Fix*: Explicitly instruct `un-mirrored, reading cleanly left-to-right` in the prompt.
4. **Partner Avatar Eyebrow-Bang Seam Cleanup**
   - *Cause*: When converting a generated partner avatar to faceless mode by erasing eyebrows, any eyebrow pixel touching the underside of bangs can leave a horizontal notch.
   - *Fix*: Flood-fill connected hair pixels from the crown (`y=200`), erase only non-hair facial features, and inspect the 8×8 grid along the bang underside to restore a clean 1-cell continuous curve.
