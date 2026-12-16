# 🐸 Nai-Family Assets（奶家军高定视觉与 3D 开源资产库）

一套面向短视频创作、AI 视频一致性生成（Seedream / Kling AI / Nano Banana）、Remotion 与 Blender 动画的高质感 **「奶家军」角色资产库**。

全系 2K 角色三视图均统一锁定 **哑光磨砂硅胶手办微颗粒材质 + 深灰影棚电影级布光 + 4:3 画幅**，开箱即可作为图生图、图生视频与分镜制作的角色一致性基准锚点；同时附带 **奶蛙（Naiwa）** 参数化 Blender 4.5 建模脚本与带骨骼 `.blend` / `.glb` 模型。

---

## ✨ 奶家军 10 大主力 · 2K 高定棚拍三视图（4:3）

| 奶蛙（No.00 · 主角锚点） | 奶蛋（No.02） |
| :---: | :---: |
| ![奶蛙](characters-cinema/naiwa/pack/01_studio_turnaround.jpg) | ![奶蛋](characters-cinema/naidan/pack/01_studio_turnaround_2k.png) |
| **奶鼠（No.03）** | **奶粉（No.04）** |
| ![奶鼠](characters-cinema/naishu/pack/01_studio_turnaround_2k.png) | ![奶粉](characters-cinema/naifen/pack/01_studio_turnaround_2k.png) |
| **奶狗（No.05 · 四足着地）** | **奶屎（No.07 · 四层螺旋）** |
| ![奶狗](characters-cinema/naigou/pack/01_studio_turnaround_2k.png) | ![奶屎](characters-cinema/naishi/pack/01_studio_turnaround_2k.png) |
| **豆奶（No.08 · 端饭盆）** | **奶鸡（No.09 · 7瓣大扇尾）** |
| ![豆奶](characters-cinema/dounai/pack/01_studio_turnaround_2k.png) | ![奶鸡](characters-cinema/naiji/pack/01_studio_turnaround_2k.png) |
| **西格玛奶蛙（No.10 · 肌肉猛男）** | **奶猫（No.11 · 四足低蹲）** |
| ![西格玛奶蛙](characters-cinema/sigmanaiwa/pack/01_studio_turnaround_2k.png) | ![奶猫](characters-cinema/naimao/pack/01_studio_turnaround_2k.png) |

---

## 🎬 奶蛙实拍电影风格剧照示例（4:3）

| 傍晚塑胶跑道慢跑 | 雨窗咖啡馆捧腹大笑 | 跑后暮色长椅戴耳机瘫坐 |
| :---: | :---: | :---: |
| ![跑道慢跑](characters-cinema/naiwa/pack/02_running_track_dusk.jpg) | ![咖啡馆大笑](characters-cinema/naiwa/pack/03_laughing_cafe_window.jpg) | ![跑后长椅](characters-cinema/naiwa/pack/04_exhausted_bench_postrun.jpg) |

---

## 📁 目录结构

```text
nai-family-assets/
├── characters-cinema/               # 电影级实拍风格视觉资产包（4:3 · 2K）
│   ├── action_prompts.md            # 10 角色身高比例尺 + 分体型动作/运镜 Prompt 模板库
│   ├── motion_and_background_prompts.md  # 参考视频动作复刻适配表 + 6大场景「交代背景」提示词库
│   ├── naiwa/                       # No.00 奶蛙（三视图 + 3张剧照 + Style Bible + 单视角 + 动作复刻专用图）
│   │   ├── style_bible.md           # 可复用英文 Prompt 风格锚点块
│   │   ├── pack/                    # 4:3 三视图与电影剧照
│   │   ├── views/                   # 1024×1024 独立单视角图（left / front / back）
│   │   └── motion-ready/            # 参考视频动作复刻专用安全留白图（front_4x3.png / front_9x16.png）
│   ├── naidan/{pack,views}/         # No.02 奶蛋
│   ├── naishu/{pack,views}/         # No.03 奶鼠
│   ├── naifen/{pack,views}/         # No.04 奶粉
│   ├── naigou/{pack,views}/         # No.05 奶狗（四足着地）
│   ├── naishi/{pack,views}/         # No.07 奶屎（四层螺旋）
│   ├── dounai/{pack,views}/         # No.08 豆奶（豆包短发头+不锈钢饭盆）
│   ├── naiji/{pack,views}/          # No.09 奶鸡（红三瓣冠+7瓣大扇尾）
│   ├── sigmanaiwa/{pack,views}/     # No.10 西格玛奶蛙（肌肉猛男）
│   └── naimao/{pack,views}/         # No.11 奶猫（四足低蹲）
├── characters-3d/
│   └── naiwa/                       # Blender 4.5 参数化 3D 建模工程与透明贴纸
│       ├── naiwa.blend              # A-pose 骨骼绑定 + Frame 1/10/20/30 关键帧姿势
│       ├── naiwa.glb                # glTF 2.0 通用 3D 模型（含骨骼动画）
│       ├── scripts/build_naiwa.py   # 一键复现与参数化微调脚本
│       └── renders/                 # Cycles 棚拍渲染图与 RGBA 透明底贴纸
├── scripts/
│   ├── split_turnarounds.py         # 三视图智能拆分为 1024×1024 单视角图脚本
│   └── prep_motion_ready.py         # 生成 4:3 与 9:16 动作复刻安全留白主体图脚本
├── LICENSE                          # MIT License
└── README.md
```

---

## 🚀 快速使用

### 1. 用于参考视频动作复刻 & AI 生图/生视频
- **给定参考视频复刻动作（即梦动作模仿 / 可灵 `motion_control` / Wan Animate）**：直接使用各角色 `motion-ready/front_4x3.png`（横屏/4:3）或 `motion-ready/front_9x16.png`（竖屏抖音），并直接复制 [`characters-cinema/motion_and_background_prompts.md`](characters-cinema/motion_and_background_prompts.md) 中的 **「交代背景」提示词**；
- **单人动作生图 / 绑定主体**：使用各角色 `views/front.png`（及 `left.png`、`back.png` 辅助视角），避免喂三合一图出现分身；
- **动作、身高比例与防穿模规范**：参考 [`characters-cinema/action_prompts.md`](characters-cinema/action_prompts.md) 与 [`characters-cinema/naiwa/style_bible.md`](characters-cinema/naiwa/style_bible.md)；
- **转真 3D 绑骨（Tripo 3D）**：直接把 `views/{front,left,back}.png` 喂入 Tripo 3D 多视图转 3D。

### 2. 用于 Blender / 3D 与剪辑贴纸
- 直接在 Blender 4.5+ 打开 [`characters-3d/naiwa/naiwa.blend`](characters-3d/naiwa/naiwa.blend)，拖动时间轴可在 **耳机听歌 / 捂肚大笑 / 奔跑跨步 / 标准站姿** 之间切换；
- 透明底 1024×1024 RGBA 贴纸位于 `characters-3d/naiwa/renders/stickers/`，可直接拖入剪映、Premiere、Remotion 或 FFmpeg 叠加。

---

## 📄 License & Disclaimer

- 本仓库中的原创生成资产与脚本采用 [MIT License](LICENSE) 开源。
- 角色设定源自中文互联网开源二创迷因文化（奶龙/奶蛙衍生社区二创），仅供学习交流与非商业趣味二创参考。
