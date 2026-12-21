[English](./README.md) · [Русский](./README.ru.md) · [Español](./README.es.md) · **简体中文** · [Português (Brasil)](./README.pt-BR.md) · [Deutsch](./README.de.md)

![MotionKit — 从视频捕捉动作](./motionkit-cover.jpg)

# MotionKit 0.1.0

在 Windows 电脑上，把一段单人视频转换为 3D 动画。选取视频片段和接触校正预设，即可导出 FBX、BVH、关节坐标以及用于核对动作的同步对比视频。

**Windows x64 · NVIDIA 显卡 · RGB MoCap + GEM-X · 30 帧/秒**

MotionKit 按顺序执行处理步骤，应用所选预设，启动导出并核对时长。它还会将骨骼的两个投影视图与原视频并排显示。[toyxyz 开发的 RGB MoCap](https://github.com/toyxyz/toyxyz_RGBMocap) 和 GEM-X 负责姿态估计、接触校正和骨骼动画导出。

视频在本机处理。你需要单独安装 RGB MoCap 并下载模型文件。本仓库不包含拍摄素材、模型权重或成品动画。

## 快速上手

如果已安装 RGB MoCap 并配置好 GEM-X，请直接从第 3 步开始。桌面界面使用俄语。下文保留了界面中的俄语原文，并附上中文说明。你也可以[使用 PowerShell 运行](#使用-powershell-运行)。

1. 将 Windows 版 RGB MoCap 安装到路径较短且有写入权限的文件夹。运行 `install.cmd`。关闭 RGB MoCap 后再运行 `Setup_GEMX.cmd`。请阅读各第三方组件的使用条款。
2. 运行 `RGBMoCap.cmd`，选择 **GEM-X → Model Manager → Download All**。下载完成后，选择 **Help → Check System** 检查环境。安装和下载模型时需要联网。详见 [GEM-X 配置指南](https://github.com/toyxyz/toyxyz_RGBMocap/blob/main/docs/models/GEMX.md)。
3. 将 `MotionKit` 文件夹放在与 `RGBMoCap` 或 `toyxyz_RGBMocap` 同级的目录下。运行 `Start.cmd`。如果程序提示选择路径，请选中安装目录中的 `RGBMoCap.cmd` 文件。也可以将环境变量 `RGBMOCAP_HOME` 设为该文件所在的目录。MotionKit 使用 RGB MoCap 自带的 Python 运行环境。
4. 点击 **Проверить установку**（检查安装）。在 **Видео**（视频）中选择文件，在 **Куда сохранить**（保存位置）中选择输出文件夹。用秒数填写 **Начало, с**（开始时间）和 **Конец, с**（结束时间）。结束时间留空时，程序会一直处理到视频结尾。首次测试建议选用 2 到 5 秒的固定机位连续镜头，确保双手和双脚清晰可见。
5. 在 **Движение**（动作）中选择预设，在 **Экспорт**（导出）中选择目标骨骼。勾选 **Добавить меш манекена в FBX** 可将人偶网格一并写入 FBX。点击 **Обработать видео**（处理视频），完成后点击 **Открыть результат**（打开结果）。先查看 `export/review.mp4`，再将 FBX 导入动画编辑器。

## 接触校正预设

| 预设 | 界面名称 | `--preset` 参数值 | 平滑强度 | 接触方式 |
| --- | --- | --- | --- | --- |
| 行走 | Ходьба | `ground` | 标准 | 双脚接触同一平面 |
| 跑酷 | Паркур | `parkour` | 弱 | 脚和手掌可接触不同高度的表面 |
| 翻滚 | Перекаты | `floorwork` | 弱 | 脚、手掌和身体接触同一平面 |
| 不校正 | Без коррекции | `raw` | 关闭 | 保留 GEM-X 的原始动作 |

每次处理一个连续镜头，长度为 4 到 1800 帧，最长 60 秒。视频较长时，请指定时间范围。如果有剪辑切点，请将不同镜头分开处理。

如果出现脚底滑动、快速转身或肢体被遮挡的情况，建议对比校正前后的动作。接触位置是估算值。动画师仍需根据障碍物的实际形状调整接触点，补全被遮挡的姿势，并精修复杂动作。

## 输出文件

每次运行都会新建一个 `take_…` 文件夹，之前的结果会保留。

| 文件 | 内容 |
| --- | --- |
| `export/soma.fbx`、`export/soma.bvh` | SOMA 骨骼动画。BVH 兼容 Generic / Blender 配置。FBX 可能包含辅助骨骼。 |
| `export/manny.fbx` 或 `export/quinn.fbx` | 所选 UE5 人偶的动画，可包含网格。使用 UEFN 骨骼时需要单独进行动画重定向。 |
| `export/review.mp4` | 无声对比视频，展示重定向到人偶之前的 SOMA 姿态。XY 和 ZY 两个视图都让骨盆保持在水平方向的中心。青绿色表示表演者的左侧，橙色表示右侧。 |
| `export/joints.csv` | 从 0 开始的帧号、时间（秒）和 77 个 SOMA 关节的世界坐标（厘米，Y 轴向上）。坐标记录于导出时将骨骼移至原点之前。 |
| `export/solver.json` | 启用接触校正后生成的解算报告。 |
| `report.json` | 本次运行的参数、帧数、文件大小和 SHA-256 校验值。 |
| `capture/`、`process.log` | 本地 RGB MoCap 工程和诊断日志。请保留这些文件，便于后续修改。 |

**请勿将 `take_…` 文件夹提交到代码仓库。** 其中包含原视频帧和本地路径。

要调整接触点，请在 RGB MoCap 中打开 `capture/project.json`，检查手脚与物体接触的时间段，应用校正后重新导出。若要在 Cascadeur 中手动编辑，可导出带网格的人偶，再单独创建控制绑定。

## 使用 PowerShell 运行

在 `MotionKit` 文件夹中运行以下命令。示例假设 `RGBMoCap` 是同级文件夹。命令会先检查安装环境，再用跑酷预设和 Manny 骨骼处理 `clip.mp4` 第 1 秒到第 4 秒之间的片段。

```powershell
$env:RGBMOCAP_HOME = (Resolve-Path '..\RGBMoCap').Path
$python = Join-Path $env:RGBMOCAP_HOME 'runtime\python.exe'
& $python -I -B -X utf8 .\motionkit.py --check
& $python -I -B -X utf8 .\motionkit.py .\clip.mp4 --start 1 --end 4 --preset parkour --target manny --out .\output
```

| 选项 | 可选值或作用 |
| --- | --- |
| `--preset` | `ground`、`parkour`、`floorwork` 或 `raw` |
| `--target` | `soma`、`manny` 或 `quinn` |
| `--mesh` | 导出时包含人偶网格 |
| `--rgb` | 指定 RGB MoCap 的安装路径 |

退出码 0 表示运行成功。处理失败时，请查看本次输出文件夹中的 `process.log`。如果启动器无法打开，请确认 Windows 版安装目录中有 `runtime/python.exe` 和 `cli_boot.py`。

## 存储空间与兼容性

在配备 RTX 3080 的 Windows 测试电脑上，RGB MoCap 和 GEM-X 模型共占用约 23.6 GB。统计时，硬链接指向的同一文件只计算一次，下载缓存和视频素材不计入。全新安装建议预留 45 至 50 GB 可用空间。实际占用量取决于软件版本和文件系统。

在一次启用接触校正的测试中，3 秒视频生成了约 45 MB 的工作数据，包括导出文件。处理更长的视频时请预留更多空间。

已在本机分别处理 90 帧和 30 帧的片段，并在 Blender 4.5 中重新导入 FBX。测试使用的 Windows 版 RGB MoCap 的清单日期为 2026-11-25。如果命令行接口或 SOMA 缓存格式发生变化，MotionKit 可能需要相应更新。

使用 MotionKit 无需安装 Unreal Editor、Houdini、Kimodo、MotionBricks 或 Cascadeur。
