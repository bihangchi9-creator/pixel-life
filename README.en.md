# Pixel Life · 像素人生 (`pixel-life`)

[中文](./README.md) | **English**

A reusable Agent Skill for turning real-life photos into a cohesive, minimalist retro pixel-art personal chronicle — pairing **1:1 faceless pixel avatars** with **16:9 real-scene lo-fi pixel backgrounds** across life chapters, seasons, and cities.

> **Highlights**:
> - **Faceless Identity Lock**: Strips away eyes, nose, and mouth to preserve *only* each person's iconic real facial signatures (such as fixed-coordinate `8×8` moles, eyebrow piercings, or ear studs) so switching avatars across life stages feels unmistakably like the same person.
> - **Per-Photo Hairstyle Fidelity**: Adapts every era's real hair silhouette (short spiky crew-cut, cap-tucked mullet, short two-block crop, sleek straight hair + wolf tail) instead of copy-pasting one generic hair dome.
> - **Non-Template Real-Scene Banners**: Locks only the crisp retro pixel-art craft while translating real places directly — school gates, sunny campus lawns, winter coastlines, West Lake sunsets, high-rise night skylines, and rainy streets.
> - **Deterministic Pixel Alignment Script**: Ships with [`scripts/align_pixel_marks.py`](./scripts/align_pixel_marks.py) to measure chin-relative facial mark coordinates, cleanly erase drifted dots or accidental eyes, and lock mark positions & pixel-block sizes across an entire series.

---

## Open-Source Showcase (7 Life & Travel Chapters)

All 15 pixel-art assets below are open-sourced under MIT and can be used directly as style anchors for your own Agent runs (no original real-life photos included):

| Chapter & Palette | 1:1 Pixel Avatar | 16:9 Real-Scene Pixel Banner |
| :--- | :---: | :---: |
| **01 · High School**<br>Clear Sky Blue × Ivy Green<br>Short Crew-Cut + Uniform | <img src="./examples/01_highschool/avatar.png" width="160" /> | <img src="./examples/01_highschool/bg.jpg" width="320" /> |
| **02 · College Lawn**<br>Meadow Sage × Warm Cream<br>Plaid Cap + Waffle Hoodie | <img src="./examples/02_college_lawn/avatar.png" width="160" /> | <img src="./examples/02_college_lawn/bg.jpg" width="320" /> |
| **03 · College Dalian Coast**<br>Winter Sky Blue × Oat Earth<br>Tousled Short Hair + Color-Block Jacket | <img src="./examples/03_college_dalian/avatar.png" width="160" /> | <img src="./examples/03_college_dalian/bg.jpg" width="320" /> |
| **04 · West Lake Sunset**<br>Amber Sunset × Klein Blue<br>Two-Block Crop + Star Raglan | <img src="./examples/04_westlake/avatar.png" width="160" /> | <img src="./examples/04_westlake/bg.jpg" width="320" /> |
| **05 · Fuzhou Business Trip**<br>Twilight Slate × Warm Amber<br>Sleek Straight Hair + Cable-Knit Cardigan | <img src="./examples/05_fuzhou/avatar_clean.png" width="160" /><br><sub>(Also includes [Mirror-Selfie Variant](./examples/05_fuzhou/avatar_selfie.png))</sub> | <img src="./examples/05_fuzhou/bg.jpg" width="320" /> |
| **06 · Chongqing Night**<br>Midnight Indigo × Muted Magenta<br>Rounded Wolf Mullet + Striped Knit | <img src="./examples/06_chongqing/avatar.png" width="160" /> | <img src="./examples/06_chongqing/bg.jpg" width="320" /> |
| **07 · Rainy Guangxi Street**<br>Overcast Sage × Lantern Red<br>Cow-Print Polo + Rainy Ancient Gate | <img src="./examples/07_guangxi/avatar.png" width="160" /> | <img src="./examples/07_guangxi/bg.jpg" width="320" /> |

---

## Quick Install as an Agent Skill

### Antigravity (Global)
```bash
git clone https://github.com/bihangchi9-creator/pixel-life.git \
  ~/.gemini/config/skills/pixel-life
```

### Workspace-Level (`.agents/skills/`)
```bash
git clone https://github.com/bihangchi9-creator/pixel-life.git \
  .agents/skills/pixel-life
```

### Claude Code / Codex / Other SKILL.md-Compatible Agents
Clone this repository into your agent's `skills/pixel-life/` directory and invoke it naturally (e.g., *"Use Pixel Life to turn my photos into a minimalist pixel-art avatar & banner series"*).

---

## Repository Layout

```text
pixel-life/
├── SKILL.md                       # Main Agent Skill instructions & workflow
├── README.md                      # Chinese README & showcase gallery
├── README.en.md                   # English README & showcase gallery
├── references/
│   └── prompt-patterns.md         # Avatar/banner prompt templates, hair vocabulary & fixes
├── scripts/
│   └── align_pixel_marks.py       # Chin-anchored pixel mark measurement & alignment CLI
├── examples/                      # 7 open-source pixel-art avatar & banner style anchors
│   ├── 01_highschool/
│   ├── 02_college_lawn/
│   ├── 03_college_dalian/
│   ├── 04_westlake/
│   ├── 05_fuzhou/
│   ├── 06_chongqing/
│   └── 07_guangxi/
└── LICENSE                        # MIT License
```

---

## Pixel Mark Alignment CLI

When an image model drifts facial moles, inflates them into `16×16` dots, or accidentally draws eyes on a faceless avatar:

```bash
# 1. Measure chin anchor & exact facial mark offsets from a baseline avatar
python3 scripts/align_pixel_marks.py measure \
  --image examples/01_highschool/avatar.png

# 2. Erase drifted dots/accidental eyes and stamp locked 8×8 marks onto a new avatar
python3 scripts/align_pixel_marks.py align \
  --baseline examples/01_highschool/avatar.png \
  --input draft_avatar.jpg \
  --output aligned_avatar.png
```

---

## License

Released under the [MIT License](./LICENSE). Feel free to use, adapt, and share both the skill and all pixel-art examples in `examples/`.
