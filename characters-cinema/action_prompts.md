# 奶家军（Nai-Family）动作制作指南与 Prompt 模板库

本手册用于配合各角色的独立单视角图（`characters-cinema/<角色>/views/{left,front,back}.png`），在 **即梦（Seedream / Seedance）**、**可灵（Kling AI）**、**Nano Banana** 与 **Tripo 3D** 中稳定生成各种动作、表情与多人同框镜头，避免常见「三合一分身」「四足变直立」「比例崩坏」等问题。

---

## 一、10 角色相对身高比例尺与物理结构分类

多人同框时，务必在 Prompt 中显式引用下表的相对身高关系与体型分类：

| 编号 | 角色 | 目录名 | 物理结构 | 相对身高 | 防穿模 / 保形铁律（必写约束） |
| :--- | :--- | :--- | :--- | :---: | :--- |
| No.10 | **西格玛奶蛙** | `sigmanaiwa` | 两足（肌肉猛男） | **1.35×** | 保持削骨下颌、八块奶油腹肌与橄榄炭灰手脚，姿态沉稳有压迫感 |
| No.00 | **奶蛙** | `naiwa` | 两足（梨形主角） | **1.00×** | 保持三趾蛙蹼、橄榄灰绿四指手、无脖颈梨形大肚 |
| No.04 | **奶粉** | `naifen` | 两足（草莓粉梨形） | **1.00×** | 保持通体草莓粉红 + 浅粉奶油肚 + 深炭灰手脚，不要变黄 |
| No.03 | **奶鼠** | `naishu` | 两足（大耳长尾） | **0.88×** | 保持超大圆形招风耳、**无老鼠鼻子和胡须**、细长弯曲黄尾 |
| No.08 | **豆奶** | `dounai` | 两足（短发混血） | **0.85×** | 保持棕色波波头女孩头 + 奶蛙黄身子，常端拉丝不锈钢饭盆 |
| No.09 | **奶鸡** | `naiji` | 两足（无嘴禽类） | **0.85×** | **严禁长出鸡嘴**（保留奶蛙绿眼微笑）、保留红三瓣冠与 7 瓣大扇尾 |
| No.05 | **奶狗** | `naigou` | **四足着地** | **0.55×** | **严禁两脚直立**；无狗鼻、橄榄棕垂耳、四条短腿踩地、眯眼大笑 |
| No.11 | **奶猫** | `naimao` | **四足低蹲** | **0.48×** | **严禁两脚直立**；尖三角黄耳、**无猫鼻子和胡须**、四趾圆爪贴地 |
| No.02 | **奶蛋** | `naidan` | **无四肢** | **0.42×** | **严禁长出手脚**；仅通过弹跳、左右摇晃、滚动作出物理位移 |
| No.07 | **奶屎** | `naishi` | **无四肢** | **0.42×** | **严禁长出手脚**；四层螺旋软胶弹跳、微晃、软Q挤压形变 |

---

## 二、参考图喂法规范（避免“分身”和“崩形”）

| 目标工具 | 推荐喂入文件 | 注意事项 |
| :--- | :--- | :--- |
| **即梦画布 / Seedream 生图** | 角色 `views/front.png`（图1，锁外形）+ 目标场景/风格参考（图2） | **不要**把三合一图直接用于单人剧情图，否则容易意外画出 2–3 个分身 |
| **可灵 Kling AI 主体（Element）** | 主图：`views/front.png`；辅助图：`views/left.png` + `views/back.png` | 建好 Element 后直接绑定 `<<<element_id>>>` 即可在任意动作镜头复用 |
| **即梦视频 / 可灵图生视频** | 先用单视角图生成「动作首帧 4:3 剧照」，再将剧照作为首帧生视频 | 单镜头（5 秒）只写 **1 个清晰主体动作 + 1 种克制运镜** |
| **Tripo 3D 多视图转 3D** | 依次上传 `views/front.png`、`views/left.png`、`views/back.png` | 1024×1024 居中对齐，可直接导出高精 PBR `.glb` 进 Blender 绑骨 |

---

## 三、即拿即用动作 Prompt 模板（按体型分组）

> 每次使用时，在场景动作后拼接公共质感锚点：
> **中文质感锚点**：`保持图1角色的高级哑光磨砂硅胶手办微颗粒材质与真实自然冷暖光影，35mm电影镜头浅景深，真实地面接触阴影，微弱胶片颗粒感，无塑料油光，无文字，无水印，4:3画幅。`

### 1. 两足角色动作模板（奶蛙 / 奶粉 / 奶鼠 / 豆奶 / 奶鸡 / 西格玛奶蛙）

| 动作场景 | 即梦 / Seedream 静帧生图 Prompt（中文） | 图生视频（5 秒动态）Prompt（英文） |
| :--- | :--- | :--- |
| **傍晚跑道慢跑** | 图1角色正在傍晚室外红色塑胶跑道上认真慢跑，双臂屈肘自然前后摆动，短腿跨步奔跑，脚底带真实地面阴影；金色夕阳逆光勾边，虚化城市跑道与路灯背景 + `[质感锚点]` | `Smooth tracking shot moving alongside the matte-yellow silicone figure as it jogs earnestly forward along the red rubber running track, chubby arms pumping naturally, short legs striding with realistic ground contact shadows, subtle dusk breeze, 35mm cinema film look.` |
| **捂肚捧腹狂笑** | 图1角色在雨窗咖啡馆卡座里笑到前仰后合，双眼眯成弯月弧线、张大嘴露出上排白牙，双手紧紧捂住圆滚滚的奶油色肚皮并按出真实软胶凹陷感；窗外细雨街景与暖黄吊灯光斑 + `[质感锚点]` | `Slow push-in close-up, the figure leans forward and shakes heartily with unstoppable laughter, eyes squinted shut, mouth wide open, both olive-taupe hands patting and pressing softly against its round matte belly, raindrops sliding down the window glass behind.` |
| **震惊 / 破防石化** | 图1角色站在街头便利店门口，瞳孔微微缩小、僵在原地目瞪口呆，双手微微抬起不知所措，冷色阴天自然顶光与霓虹招牌散景 + `[质感锚点]` | `Locked-off static 35mm shot, the figure freezes in stunned disbelief, slight subtle tremble in its shoulders and hands, blinking once slowly while blurred pedestrians pass in the background.` |
| **拿道具 / 看配速表** | 图1角色低头抬起左手认真查看腕上的黑色运动手表，表情面无表情略显绝望，背景为清晨公园跑道与微光树影 + `[质感锚点]` | `Gentle handheld close-up, the figure slowly tilts its head down to inspect the black sports watch on its wrist, subtle sighing shoulder drop, soft morning sunlight filtering through trees.` |

### 2. 四足角色动作模板（奶狗 / 奶猫）

| 动作场景 | 静帧 / 动作核心约束 Prompt（中文） | 图生视频（5 秒动态）Prompt（英文） |
| :--- | :--- | :--- |
| **四足欢快小跑 / 陪跑** | 严格保持图1四足着地体态（严禁站立），图1角色在公园跑道边四脚迈开欢快小跑，耳朵与小尾巴随奔跑轻微颠动，脚爪带真实地面阴影 + `[质感锚点]` | `Low-angle tracking shot, the four-legged matte-yellow creature trots happily along the running track on all fours, floppy ears and short tail bouncing naturally with each stride, realistic ground shadows.` |
| **地上打滚 / 贴地瘫趴** | 严格保持图1四足体态，图1角色惬意地趴在傍晚公园草坪/跑道长椅旁晒夕阳，四爪自然伸展贴地 + `[质感锚点]` | `Static low-angle 35mm shot, the four-legged creature lazily shifts weight on the grass, tail gently wagging side to side, warm golden evening light.` |

### 3. 无四肢角色动作模板（奶蛋 / 奶屎）

| 动作场景 | 静帧 / 动作核心约束 Prompt（中文） | 图生视频（5 秒动态）Prompt（英文） |
| :--- | :--- | :--- |
| **软 Q 弹跳前进** | 严格保持图1无四肢完整造型（严禁长出手脚），图1角色像软胶不倒翁一样在塑胶跑道上轻盈弹跳离地，下方有清晰滞空投影 + `[质感锚点]` | `Smooth side tracking shot, the limbless matte-yellow silicone figure hops forward along the track with soft squash-and-stretch bounce on each landing, realistic contact shadows.` |
| **被捧在手心 / 放桌上当挂件** | 严格保持图1无四肢迷你体型，图1角色稳稳坐在木质咖啡桌/长椅上，旁边放着一杯冰美式，安静面无表情地望着镜头 + `[质感锚点]` | `Locked-off macro cinema shot, the tiny limbless figure gently rocks slightly side to side on the wooden table like a weighted tumbler, soft window light and warm bokeh.` |

### 4. 多人互动同框模板（身高比例防崩）

```text
图1（奶蛙，身高1.0x）与图2（西格玛奶蛙，身高1.35x）以及图3（奶狗，四足着地身高0.55x）同框出现在傍晚室外红色塑胶跑道旁的长椅区域：
- 西格玛奶蛙高大威猛地抱臂站在左侧；
- 奶蛙戴着黑色有线耳机瘫坐在长椅中间；
- 四足奶狗稳稳趴在右侧地面上眯眼大笑；
严格遵守三者的身高比例差异与各自原版特征，统一采用高级哑光磨砂硅胶手办微颗粒质感，35mm电影冷暖暮色光影，真实接触阴影，无文字，无水印，4:3画幅。
```
