# 参考视频动作复刻与「交代背景」提示词手册

本手册专用于 **「给定参考视频 → 角色复刻动作 / 角色替换」** 工作流（适配即梦动作模仿 / Seedance 2.0 多参考、可灵 `motion_control`、Wan Animate、Viggle 等模型）。

---

## 一、模型/主体图准备清单（已自动生成）

动作复刻模型在追踪参考视频骨架时，最容易出现**「抬手/跳跃出画」「边缘截断」「三合一图长出分身」**三个问题。因此我们已为 8 位可驱动角色专门生成了带**安全头顶留白 + 宽幅动作边距**的 `motion-ready/` 专用图：

- **横屏 / 4:3 视频复刻（如跑圈系列）**：使用 `characters-cinema/<角色>/motion-ready/front_4x3.png`（1280×960，人物占画高约 64%）
- **竖屏 / 9:16 抖音动作复刻**：使用 `characters-cinema/<角色>/motion-ready/front_9x16.png`（1080×1920，人物占画高约 58%，给举手/跳跃留足上下空间）

### 各角色「参考视频动作复刻」适配分级

| 适配等级 | 角色 | 推荐喂入的参考视频类型 | 关键注意事项 |
| :---: | :--- | :--- | :--- |
| **S 级（最稳）** | **西格玛奶蛙** | 任意真人全身动作、健身、武术、魔性舞蹈、走秀 | 肩宽、四肢与关节比例最接近真人，骨骼对齐几乎零畸变 |
| **A 级（主力）** | **奶蛙、奶粉、奶鼠、奶鸡** | 真人跑步、摆手、摇头、鼓掌、捂肚大笑、轻量魔性舞 | 腿偏短、躯干圆，避免给高难度劈叉/大幅度交叉腿视频；奶鸡务必约束「无鸡嘴」 |
| **B 级（需注意）** | **豆奶** | 端东西跑步、小碎步、轻晃摇头 | 当前图双手端着不锈钢饭盆，做**大幅度挥手/跳舞**前建议先补一张「空手版豆奶」 |
| **专用（四足）** | **奶狗、奶猫** | **仅限四足动物/宠物参考视频**（小狗小跑、猫咪蹦跳/伸懒腰） | **严禁喂真人站立视频**，否则会被强行掰成直立畸变 |
| **不适用** | **奶蛋、奶屎** | 不走骨骼动作复刻 | 无四肢，改用 `views/front.png` + `action_prompts.md` 图生视频写弹跳/滚动 |

---

## 二、「交代背景」提示词模板库（中英双语，直接复制）

> **核心原则**：复刻参考视频动作时，**不要只写“换成 XXX 背景”**，必须同时交代 **① 场景与材质 ② 环境光方向与色温 ③ 角色与背景的光影融合 + 地面接触阴影 ④ 镜头与画质稳定性**，否则角色会像廉价绿幕贴片。

### 场景 0：直接沿用参考视频原背景（仅替换角色，最省心）
- **中文（即梦 / 可灵）**：
  > 将参考视频中的人物完整替换为图1中的哑光磨砂硅胶角色，严格复刻原视频的肢体动作、节奏、镜头运镜与机位。完整保留参考视频的真实背景环境、建筑与路人，并让原视频中的环境光自然照亮角色的磨砂硅胶表面，脚底与地面产生真实的接触阴影与环境反射，保持35mm实拍电影质感与微弱胶片颗粒，无贴片感，无闪烁，无文字水印。
- **英文（Kling / Seedance / Wan）**：
  > Replace the subject in the reference video with the velvety-matte silicone character from Image 1, strictly matching the original body motion, timing, and camera movement. Preserve the exact real-world background and lighting of the reference video, seamlessly integrating the character with matching ambient light wrap, natural ground contact shadows under its feet, subtle 35mm film grain, zero plastic gloss, zero flickering, no text or watermark.

---

### 场景 1：傍晚城市塑胶跑道（跑圈系列主力背景）
- **中文**：
  > 图1哑光磨砂硅胶角色严格复刻参考视频的动作，背景交代为傍晚时分的室外城市体育场红色塑胶跑道：脚下是带细微颗粒感与白色分道线的暗红塑胶跑道，背景远处是虚化的看台、葱郁绿树、城市居民楼与亮起的暖黄色路灯。夕阳金色逆光从侧后方勾勒角色轮廓，天空呈蓝紫暮色冷光柔和照亮正面，脚底在跑道上投下真实自然的接触阴影；35mm电影镜头f/2.0浅景深，真实户外实拍质感，微弱胶片颗粒，背景稳定不闪烁，无文字水印。
- **英文**：
  > The velvety-matte silicone character from Image 1 performs the exact motion from the reference video on an outdoor urban stadium red tartan rubber running track at dusk. Textured dark-red track with crisp white lane lines beneath its feet, soft blurred bleachers, trees, city apartment buildings, and glowing warm streetlamps in the background. Golden sunset rim light wraps the character from behind while cool twilight blue sky fills the front, with realistic ground contact shadows on the track. Shot on 35mm f/2.0 cinema lens, shallow depth of field, candid film grain, stable background, no plastic shine, no text.

---

### 场景 2：阴雨城市街头 / 公交站台（复刻“雨窗奶蛙”高定电影感）
- **中文**：
  > 图1哑光磨砂硅胶角色严格复刻参考视频的动作，背景交代为阴雨黄昏的城市街头人行道与公交站台：脚下是微微潮湿反光的深灰色柏油与地砖，背景是虚化的雨中都市楼宇、缓缓驶过的车灯尾灯散景与微暗冷蓝天空。柔和的阴天冷灰自然光从侧上方包裹角色，远处霓虹与车灯在角色暗部边缘带出微弱暖色反光，脚底有真实的潮湿地面投影与倒影；35mm电影镜头实拍质感，浓郁暗部层次，微弱胶片颗粒，背景连贯稳定，无文字水印。
- **英文**：
  > The velvety-matte silicone character from Image 1 replicates the exact motion from the reference video on a rain-dampened urban city sidewalk beside a bus stop at overcast dusk. Wet dark-gray pavement with subtle reflections underfoot, blurred rainy city buildings, glowing car headlights and red taillight bokeh in the background. Soft cool overcast daylight wraps the character with subtle warm ambient bounce in the shadows and authentic wet-ground contact shadows. Shot on 35mm cinema lens, rich moody shadows, subtle film grain, zero plastic gloss, stable background, no text.

---

### 场景 3：雨窗复古咖啡馆 / 室内桌面（吐槽 / 表情包 / 剧情对话）
- **中文**：
  > 图1哑光磨砂硅胶角色严格复刻参考视频的动作，背景交代为安静有氛围感的雨天复古咖啡馆室内：角色位于温润深棕色木质卡座与木桌旁，右侧是挂满细密雨滴的落地玻璃窗，窗外是虚化的雨天街景；室内后方是暖黄色复古吊灯散景与暗木吧台。右侧窗外冷白自然光与左侧室内暖钨丝灯光在角色磨砂表面形成高级冷暖明暗过渡，接触面有真实柔和阴影；50mm f/1.8电影特写镜头，真实胶片颗粒，无塑料油光，无文字水印。
- **英文**：
  > The velvety-matte silicone character from Image 1 performs the exact motion from the reference video inside a moody vintage coffee shop beside a rain-streaked glass window. Warm dark-wood booth and table, blurred rainy street outside the right window, warm tungsten pendant light bokeh and espresso bar softly out of focus in the dark background. Cool overcast window daylight from the right contrasts with warm interior rim light from the left, creating soft ambient occlusion and realistic contact shadows. Shot on 50mm f/1.8 cinema lens, authentic film grain, no text.

---

### 场景 4：日常写实卧室 / 书房（居家自嘲 / 宅家生活流）
- **中文**：
  > 图1哑光磨砂硅胶角色严格复刻参考视频的动作，背景交代为干净真实的现代年轻人家中卧室/书房：浅木色地板或微皱浅灰地毯，背景是虚化的原木书桌、电脑显示器微光、绿植与透进午后柔光的纱帘窗户。自然柔和的窗边散射光包裹角色全身，色彩克制偏日系/电影写实色调，脚底与地板间有清晰的自然接触阴影；35mm电影镜头自然浅景深，生活化实拍颗粒感，背景空间结构稳定不变形，无文字水印。
- **英文**：
  > The velvety-matte silicone character from Image 1 performs the exact motion from the reference video inside a realistic, cozy modern bedroom/study. Warm oak flooring and soft gray rug underfoot, softly blurred wooden desk, subtle monitor glow, potted plant, and sheer-curtained window diffusing soft afternoon daylight in the background. Natural soft window lighting wraps the matte silicone figure with realistic floor contact shadows. Shot on 35mm cinema lens, candid documentary film look, stable room geometry, no text.

---

### 场景 5：高级极简深灰影棚（纯展示 / 抠像叠层 / 舞步精修）
- **中文**：
  > 图1哑光磨砂硅胶角色严格复刻参考视频的动作，背景交代为极简高端的深炭灰色无影棚（Dark-Slate Studio Cyclorama）：干净无杂物的深灰哑光地面与柔和渐变背景墙，右侧柔和电影主柔光箱打亮角色立体体积，左后方微弱暖色轮廓光勾边，脚底在深灰地面上投下柔和真实的接触阴影；50mm棚拍定焦镜头，Pop Mart 高定潮玩实拍级质感，背景绝对纯净稳定，无文字水印。
- **英文**：
  > The velvety-matte silicone character from Image 1 performs the exact motion from the reference video inside a minimalist dark-slate studio cyclorama. Clean seamless charcoal-gray studio floor and softly graded dark backdrop, soft directional cinema key softbox from the right and subtle warm rim light from the back-left, crisp soft ground contact shadows directly beneath its feet. Shot on 50mm studio prime lens, luxury collectible figure photography look, rock-solid clean background, no text.

---

## 三、挑选「参考视频」的 4 条防崩铁律

1. **单人完整全身入画**：参考视频里最好只有 1 个人，从头到脚完整可见，不要被桌子/前景遮挡下半身。
2. **机位克制少狂晃**：固定机位或匀速平滑跟拍的复刻成功率最高；剧烈运镜/频繁切镜容易让角色脸部漂移。
3. **单段 3–8 秒最佳**：把长动作按节拍切成 3–8 秒单段分别复刻，最后用剪映/FFmpeg 拼接，稳定度远高于一次生成 15 秒。
4. **画幅一致**：参考视频是竖屏（9:16）就配 `motion-ready/front_9x16.png`；参考视频是横屏/4:3 就配 `motion-ready/front_4x3.png`。
