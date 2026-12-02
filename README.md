# 像素人生 · Pixel Life (`pixel-life`)

**中文** | [English](./README.en.md)

一套可复用的 Agent Skill：将真实日常照片延展为**风格高度统一、配色随场景演化、去模板化真实风景**的极简复古像素风「1:1 头像 + 16:9 背景」个人成长系列。

> **核心特色**：
> - **无五官极简人格锁死**：不画眼睛/鼻子/嘴巴，只保留本人最具辨识度的真实面部标志（如固定坐标与精确 `8×8` 尺寸的痣、或眉钉/耳饰），不同时期头像来回切换时标志纹丝不动；
> - **逐张照片微调真实发型**：拒绝千篇一律套壳头发，从短毛寸、压帽狼尾、短碎刘海到柔顺直发按照片独立刻画；
> - **真实场景去模板化背景**：只锁像素工艺，不套固定模板（不强塞贩卖机/长椅/弯月），将校园、草坪、海滨、西湖落日、高楼夜景与雨天古城街景直接转译为克制的 lo-fi 像素画；
> - **附带确定性像素脚本**：内置 [`scripts/align_pixel_marks.py`](./scripts/align_pixel_marks.py)，一键检测下巴锚点、清除模型误画的眼睛/漂移噪点，并把标志坐标与方块尺寸精确锁死到原版比例。

---

## 开源成品示例（7 组不同人生阶段与城市切片）

以下全部像素画成品均由作者无偿开源，可直接作为风格锚点（Style Anchor）供你的 Agent 参考生图（不含任何真实原照）：

| 主题与配色 | 1:1 像素头像 | 16:9 真实场景像素背景 |
| :--- | :---: | :---: |
| **01 · 高中时期**<br>晴空蓝 × 爬山虎绿<br>短毛寸 + 校服叠穿 | <img src="./examples/01_highschool/avatar.png" width="160" /> | <img src="./examples/01_highschool/bg.jpg" width="320" /> |
| **02 · 大学草坪午后**<br>鼠尾草绿 × 暖米白<br>格纹棒球帽 + 华夫格卫衣 | <img src="./examples/02_college_lawn/avatar.png" width="160" /> | <img src="./examples/02_college_lawn/bg.jpg" width="320" /> |
| **03 · 大学大连海边**<br>冬日晴空蓝 × 燕麦大地<br>短碎发 + 拼色棉服 | <img src="./examples/03_college_dalian/avatar.png" width="160" /> | <img src="./examples/03_college_dalian/bg.jpg" width="320" /> |
| **04 · 五一西湖玩**<br>落日琥珀金 × 克莱因蓝<br>清爽短发 + 星星插肩袖 | <img src="./examples/04_westlake/avatar.png" width="160" /> | <img src="./examples/04_westlake/bg.jpg" width="320" /> |
| **05 · 福州出差**<br>暮色炭蓝 × 暖琥珀灯火<br>直短发 + 绞花开衫星星背带 | <img src="./examples/05_fuzhou/avatar_clean.png" width="160" /><br><sub>（另有 [自拍拿手机版](./examples/05_fuzhou/avatar_selfie.png)）</sub> | <img src="./examples/05_fuzhou/bg.jpg" width="320" /> |
| **06 · 重庆玩**<br>午夜靛蓝 × 霓虹玫粉<br>圆润短狼尾 + 条纹针织衫 | <img src="./examples/06_chongqing/avatar.png" width="160" /> | <img src="./examples/06_chongqing/bg.jpg" width="320" /> |
| **07 · 广西雨天街景**<br>雨天鼠尾草灰绿 × 拱辰门红<br>奶牛纹 Polo + 雨天南宁街头 | <img src="./examples/07_guangxi/avatar.png" width="160" /> | <img src="./examples/07_guangxi/bg.jpg" width="320" /> |

---

## 快速安装为 Agent Skill

### Antigravity（全局可用）
```bash
git clone https://github.com/bihangchi9-creator/pixel-life.git \
  ~/.gemini/config/skills/pixel-life
```

### 项目级（`.agents/skills/`）
```bash
git clone https://github.com/bihangchi9-creator/pixel-life.git \
  .agents/skills/pixel-life
```

### Claude Code / Codex / 其他支持 SKILL.md 的客户端
将本仓库放到对应的 `skills/pixel-life/` 目录即可自动发现，在对话里直接说「用像素人生 / Pixel Life 根据我的照片生成像素头像和背景」即可触发。

---

## 目录结构

```text
pixel-life/
├── SKILL.md                       # Skill 主指令（生图 SOP、无五官铁律、配色与验收流程）
├── README.md                      # 中文说明与 7 组示例画廊
├── README.en.md                   # English documentation & gallery
├── references/
│   └── prompt-patterns.md         # 头像/背景提示词模板、发型词表与踩坑修复指南
├── scripts/
│   └── align_pixel_marks.py       # 像素级下巴锚点测量 & 标志/痣位精确对齐工具
├── examples/                      # 7 套开源像素风头像 + 真实场景背景参考图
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

## 像素标志对齐脚本用法

当 AI 生图把痣画偏、画大（误画成 `16×16` 眼睛）或顺手补出右眼时，运行：

```bash
# 1. 测量基准头像的下巴锚点与面部标志相对偏移
python3 scripts/align_pixel_marks.py measure \
  --image examples/01_highschool/avatar.png

# 2. 自动擦除新图里漂移的黑点/误画眼睛，并按原版精确偏移与 8×8 尺寸对齐
python3 scripts/align_pixel_marks.py align \
  --baseline examples/01_highschool/avatar.png \
  --input draft_avatar.jpg \
  --output aligned_avatar.png
```

---

## 许可协议

本项目（含 Skill 规范、脚本与 `examples/` 中的全部像素风示范图）采用 [MIT License](./LICENSE) 开源，欢迎自由使用、二次创作与分享。
