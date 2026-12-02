---
name: pixel-life
description: >-
  像素人生 (Pixel Life) — Generate cohesive, minimalist retro pixel-art personal
  avatars (1:1) and matching real-scene widescreen backgrounds (16:9) from
  real-life photos. Preserves a consistent faceless pixel identity (locking only
  signature facial marks such as fixed-position moles or piercings instead of
  full eyes/mouth), adapts each photo's real hairstyle and outfit, translates
  real places into non-template lo-fi pixel banners, and enforces pixel-exact
  facial mark alignment across a multi-era series. Trigger when the user
  mentions 像素人生、Pixel Life、像素头像、像素风背景、根据照片生成像素风头像与背景,
  wants to create or extend a minimalist pixel-art avatar & banner series from
  real photos, recolor/adapt an existing pixel persona across life stages or
  trips, or make matching faceless couple/pair pixel avatars.
---

# 像素人生 · Pixel Life (`pixel-life`)

Create a unified **minimalist retro pixel-art identity series** ("像素人生 / Pixel Life") from real-life photos:
- **1:1 Square Avatars**: Centered front-facing bust on a flat solid backdrop, crisp 1px dark outlines, visible square pixel grid (`8×8` cell scale on `1024×1024`), restrained 5–6 tone flat shading, and **faceless minimalism** that keeps *only* the person's real iconic facial marks (moles, piercings, ear studs).
- **16:9 Widescreen Backgrounds**: Real-life places translated into the exact same lo-fi pixel craft and palette — **never** reusing a generic static banner template across unrelated trips.

Built-in visual style anchors live in [`examples/`](./examples/) (7 complete themed sets of pure pixel-art avatars & real-scene backgrounds). Detailed prompt templates and failure-mode fixes live in [`references/prompt-patterns.md`](./references/prompt-patterns.md).

---

## Core Design Principles / 核心原则

1. **Faceless Identity Lock — Never Mistake Moles for Eyes (无五官人格锁死)**
   - Keep the face completely blank (**zero eyes, zero eyebrows, zero nose, zero mouth**) unless the user explicitly asks for full facial features.
   - Preserve **only** the subject's unmistakable signature facial markers at consistent positions and pixel-block sizes:
     - **Moles / Beauty Marks (痣)**: Fixed relative offset from chin-center `(dx, dy)` and fixed `1×1` pixel-art cell size (`8×8` px on `1024×1024`).
     - **Piercings / Accessories (眉钉/耳饰)**: E.g. vertical silver eyebrow piercing (two stacked crisp silver pixel studs), ear hoops, or studs — rendered cleanly on the same blank faceless canvas so partner/secondary avatars belong to the exact same visual universe.
2. **Per-Photo Hairstyle Fidelity — Anti-Template Hair (逐张照片还原真实发型)**
   - Never copy-paste the same hair silhouette across every photo. Inspect each photo for:
     - **Crown profile**: low close-fitting crown vs. softly rounded vs. natural spiky short crew-cut (毛寸) vs. cap-tucked crown. Avoid inflating straight hair into a giant round mushroom dome.
     - **Bangs**: open forehead, light airy straight bangs, wispy cap-brim fringes, or soft side-swept bangs.
     - **Ears & nape**: exposed vs. partially covered ears; clean tapered nape vs. straight dark wolf/mullet tail.
3. **Real-Scene Backgrounds — Anti-Template Banners (真实场景去模板化)**
   - Reuse **only** the pixel-art rendering craft (pixel grid scale, crisp 1px dark outlines, flat color blocks, uncluttered calm atmosphere).
   - **Never** repeat a fixed layout template (such as copying the same vending machine, bench, moon, and 3 birds onto unrelated cities).
   - Translate the user's real scene photo directly: extract iconic landmarks, local trees, railings, street furniture, and lighting, while omitting distracting foreground crowds, legs, or giant billboards.
4. **Avatar–Background Palette Coupling (头像与背景配色联动)**
   - Derive a restrained **5–6 color low-saturation palette** from the real photo's outfit + environment.
   - Use the scene's dominant calm atmosphere color (sky, twilight slate, meadow sage, warm sunset sand, overcast gray-green) as the avatar's flat solid backdrop so every pair feels inseparable.

---

## End-to-End Workflow / 标准流程

### Step 1: Collect Inputs & Lock Rules
Confirm with the user before generating:
- **Style Anchor**: User's existing pixel avatar/background (if any), or use the bundled [`examples/`](./examples/) pairs as the style anchor.
- **Subject Photos & Chapters**: Real photos for outfits/hairstyles and real scene photos for backgrounds.
- **Facial Signature Spec**: Which non-eye facial marks to keep (e.g., exact mole coordinates from a baseline avatar, eyebrow piercing, ear jewelry). Ask explicitly rather than guessing whether dots are moles or eyes.

### Step 2: Plan Palette & Hair/Scene Breakdown
Before calling image generation, explicitly map each theme:
- **Palette (5–6 hex colors)**: Backdrop + primary clothing + accent + dark outline + skin tone.
- **Hairstyle delta**: Specific crown height, bang density, ear exposure, and nape length for *that* photo.
- **Real scene anchor**: Foreground edge, midground subject/water/street, landmark silhouette, sky tone (no template props).

Consult [`references/prompt-patterns.md`](./references/prompt-patterns.md) for copy-ready prompt structures.

### Step 3: Generate in Small Batches & Visually Inspect
- Generate **1–2 themes per batch** (avoid overloading concurrent image generation calls).
- **Always visually inspect every generated image** immediately after creation. Check specifically for:
  1. Accidental eyes / eyebrows / stray dots on a faceless avatar.
  2. Mole drift (>10px off baseline) or oversized `2×2` (`16×16`) mole blocks.
  3. "Mushroom dome" hair inflation or boxy flat-top hair artifacts.
  4. Leaked template elements in backgrounds (e.g., unwanted moon/birds/vending machine).
- **Critical Retry Rule**: When regenerating a flawed hairstyle, **do NOT pass the flawed draft back as an image reference** — image models anchor strongly to the draft's outer silhouette. Reset to the clean baseline style anchor + real photos instead.

### Step 4: Deterministic Pixel-Exact Mark Alignment
Image models almost always drift mole coordinates slightly across different avatars. Run [`scripts/align_pixel_marks.py`](./scripts/align_pixel_marks.py) to guarantee mathematical consistency across the entire series:

1. **Measure baseline offsets** from an approved anchor avatar:
   ```bash
   python3 scripts/align_pixel_marks.py measure --image <baseline_avatar.png>
   ```
2. **Align any target avatar** (erasing drifted dots or accidental eyes using local skin-ring sampling, then stamping exact `8×8` marks at the locked chin-relative offset):
   ```bash
   python3 scripts/align_pixel_marks.py align \
     --baseline <baseline_avatar.png> \
     --input <generated_avatar.jpg> \
     --output <aligned_avatar.png>
   ```
3. **Visually re-verify** every post-processed PNG to confirm zero JPEG halo artifacts and zero bang clipping.

---

## Bundled Resources / 内置资源

- [`references/prompt-patterns.md`](./references/prompt-patterns.md): Complete prompt templates for avatars, faceless couple/partner variants, real-scene 16:9 backgrounds, hairstyle vocabulary, and common failure-mode fixes.
- [`scripts/align_pixel_marks.py`](./scripts/align_pixel_marks.py): Python + Pillow utility to measure chin-relative facial mark coordinates and lock mark positions & pixel-block sizes across a full avatar series.
- [`examples/`](./examples/): 7 curated open-source pixel-art showcase sets (`01_highschool` through `07_guangxi`) demonstrating consistent faceless pixel identity across distinct hairstyles, outfits, color palettes, and real-world scenes.
