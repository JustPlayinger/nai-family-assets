# 奶娃（Naiwa）电影级实拍视觉资产规范（Style Bible）

本资产包采用 **「实拍级哑光磨砂硅胶实体角色 + 真实电影自然光影」** 路线（锚定雨窗公交图质感），默认 **4:3 画幅**，可直接用于跑圈系列及后续短视频的图生图、图生视频（Kling AI `omni_ref_video` / `element_create`）与剪辑插图。

## 一、核心锚点参考图（每次生图/生视频必挂）
- **全身与材质总锚点**：`pack/01_studio_turnaround.jpg`（正/侧/背高定棚拍三视图，含站姿与蹼足）
- **情绪与真实布光锚点**：`refs/bus_lookdev_ref.jpg`（雨窗公交耳机图）
- **大笑表情锚点**：`pack/03_laughing_cafe_window.jpg`

## 二、可复用 Style Bible（英文 Prompt 锚点块）

后续制作任意新场景（如跑鞋测评、雨夜跑步、吃夜宵、健身房打卡）时，直接在场景描述后拼接以下锚点块即可锁定 100% 角色与质感一致：

```text
[Character Anchor]
The exact chubby pear-shaped yellow frog-like creature from the reference images: plush wide melon-dome head seamlessly flowing into shoulders, velvety-matte soft-touch mustard-golden yellow silicone skin with subtle micro-grain texture, large matte warm-ivory oval belly patch, short chubby arms tapering smoothly into muted olive-moss-taupe 4-fingered rounded hands, short legs with muted olive-moss-taupe three-toed webbed frog feet, flush-nested misty sage-mint green eyes with large deep pure-black pupils and a single crisp specular catchlight, subtle thin deadpan mouth slit.

[LookDev & Photography Anchor]
Shot on 35mm cinema lens f/2.0, candid real-life film photography look, authentic natural ambient occlusion and ground contact shadows, rich shadow depth, subtle film grain, shallow depth of field. 4:3 aspect ratio. No plastic gloss, no cartoon outlines, no text, no watermark.
```

## 三、已入库资产清单（`pack/`）

| 文件名 | 画面内容 | 适用用途 |
| :--- | :--- | :--- |
| `01_studio_turnaround.jpg` | 深灰棚拍高定三视图（侧/正/背） | 角色总设定图、Kling AI `element_create` 主图、后续 Tripo 3D 多视图输入 |
| `02_running_track_dusk.jpg` | 傍晚塑胶跑道认真慢跑（3/4 侧面跟拍） | 跑圈系列核心画面、Kling 图生视频跑步镜头首帧 |
| `03_laughing_cafe_window.jpg` | 雨窗咖啡馆卡座捧腹大笑 | 吐槽/反转/搞笑桥段高定表情画面 |
| `04_exhausted_bench_postrun.jpg` | 跑后暮色长椅戴耳机瘫坐 | 跑圈收尾/自嘲/emo 情绪镜头 |
