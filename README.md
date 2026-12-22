# 特雷森学院 4.11 · 全校光影与材质

Blender 4.5 LTS · Cycles · 离线生成

![主楼林荫道 · 正午晴](docs/preview_avenue.jpg)

这是一个非官方的特雷森学院 Blender 场景研究项目。4.11 版包含全校外景、原位室内、昼夜与天气系统、分区夜灯、4K 草皮、砖墙提取纹理和雨痕玻璃。生成器可以在一台安装了 Blender 4.5 LTS 的 Windows 机器上从零重建工程。

> 本项目为个人粉丝向技术研究，与 Cygames 或《赛马娘 Pretty Derby》官方无关。

## 下载

前往 [Releases · v4.11](https://github.com/wqqxszk/tracen-academy-411/releases/tag/v4.11) 获取：

- `Tracen-411-Windows.zip` — 4.11 Windows 本地生成包
- `Tracen-Campus-411.blend` — 已生成好的 4.11 工程，约 333 MiB
- `Tracen-411-Exterior-Showcase.zip` — 10 张 1080p 外景图、60 秒展示视频和对比图

Release 附件还包含 `SHA256SUMS.txt`，可用于校验上述三个文件。

> `.blend` 体积超过 GitHub 普通文件限制，因此作为 Release 附件发布，不直接提交到 Git 历史。

## 快速开始

### 直接打开工程

1. 下载 Release 中的 `Tracen-Campus-411.blend`。
2. 使用 Blender 4.5 LTS 打开。
3. 按 `F12` 渲染；默认以宿舍街机位打开。

工程内的天气、时间和季节控制位于对象 `环境 · 天气、时间与季节` 的自定义属性中。时间轴 `1601–1615` 为外景区域，`1621–1634` 为原位室内。

### 从生成器重建

1. 解压 `Tracen-411-Windows.zip`，保留 `Data/`、`Upgrade-4103.py` 与 `Build-411.py` 在同一目录。
2. 双击 `Build-Windows.cmd`；也可以把 Blender 4.5 LTS 的 `blender.exe` 拖到该 `.cmd` 文件上。
3. 等待 `release/Tracen-Campus-411.blend` 生成。

也可以在 Blender 中新建空白工程，打开脚本工作区，用文本编辑器打开 `Build-411.py`，按 `Alt + P`，选择一个可写目录。生成器会在该目录下创建一个新的独立子目录，不会修改当前工程。

### 内置对照页

解压后直接用浏览器打开 `Compare.html`，可离线查看 4.11 的日夜、雨后与训练场对照。

## 4.11 主要内容

- 校园总图与设施、宿舍、主楼、钟塔、拱廊、训练场等外景。
- 原位室内样间，与 4.11 外景场景共用工程。
- 昼夜循环、天气、雨膜、积雪与 82 个分区夜灯数据。
- 4K 草皮、Bricks016 提取砖面、2K 雨痕玻璃 Coat/Height，贴图已打包在工程内。
- 可切换的钟塔屋面与内建设置说明。
- 内置 `00_README`、`01_Campus_Control.py` 等文本说明（工程内可查看）。

## 同机位天气对比

![同一机位天气时间对比](docs/preview_same_camera.jpg)

完整对比包含主楼林荫道、宿舍街、训练场看台三组；另有校区全景和前庭喷泉两张单独外景。

## 工程规模与注意项

- 4.11 外景场景约 **1.4 亿三角面**，主要用于乔木、绿篱和草丛；适合离线静态渲染，不适合直接作为 Unity 实时资产。
- 尺度仍为**相对校区单位**，主楼名义跨度 100，真实朝向和米数待核。
- 楼内为原位样间，尚未打通全部楼层；附属建筑位置与部分灯光、雨雪表现仍为美术推定。
- 不含碰撞体、导航网格或 LOD。
- 生成器内置的控制面板只用于当前 Blender 会话，需手动运行脚本；模型渲染本身不依赖自动执行脚本。
- 完整限制说明见工程内 `00_README` 以及 `使用说明.txt`。

## 仓库结构

```text
Build-411.py            场景生成器
Build-Windows.cmd       Windows 快捷生成入口
Upgrade-4103.py         生成器内部依赖
Data/                   生成器数据与贴图
Compare.html            离线渲染对照页
先读我.txt              快速说明
使用说明.txt            详细说明
docs/                   本仓库 README 使用的预览图
```

## 素材与权利说明

- ambientCG / Bricks016 — CC0 1.0，提取砖面细节。
- Poly Haven / Grass Bermuda 01 — CC0 1.0，草地颜色和草叶数据。
- LivePBR / Rain-Streaked Clear Architectural Window Glass — CC0 1.0，雨痕玻璃贴图。
- 4.11 未加载外部树模型。
- 以上标注只适用于对应素材；不改变原作、角色或相关标志的权利归属。
- 原始 4.11 包未附带独立的代码/模型许可文件。本仓库不对生成器代码、场景模型或预览图另行授予开源许可；如需再分发或商用，请先确认权利归属。

## Credits

- 制作：粉丝向技术研究 / 非官方项目
- 渲染与生成环境：Blender 4.5 LTS、Cycles
- 参考与待核记录：工程内 `00_README`、`01_GAPS` 及 `使用说明.txt`
