**English** · [Русский](./README.ru.md) · [Español](./README.es.md) · [简体中文](./README.zh-CN.md) · [Português (Brasil)](./README.pt-BR.md) · [Deutsch](./README.de.md)

![MotionKit — Video to MoCap](./motionkit-cover.jpg)

# MotionKit 0.1.0

Turn a short video of one person into 3D animation on your Windows PC. Choose a clip, select a contact preset, and export FBX and BVH files, joint coordinates, and a synchronized video for reviewing the motion.

**Windows x64 · NVIDIA GPU · RGB MoCap + GEM-X · 30 fps**

MotionKit runs the processing stages in order, applies your preset, starts the export, and checks the duration. It also renders two views of the skeleton alongside the footage. [RGB MoCap by toyxyz](https://github.com/toyxyz/toyxyz_RGBMocap) and GEM-X handle pose estimation, contact correction, and skeletal animation export.

Processing runs locally. You install RGB MoCap and the model files separately. The repository contains no footage, model weights, or finished animations.

<a name="english-quick-start"></a>

## Quick start

If you already have RGB MoCap and GEM-X set up, skip to step 3. The desktop interface is in Russian. The instructions below pair each button with its English meaning. You can also [use PowerShell](#run-from-powershell).

1. Install the Windows build of RGB MoCap in a writable folder with a short path. Run `install.cmd`. Close RGB MoCap before running `Setup_GEMX.cmd`. Review the terms for each third-party component.
2. Launch `RGBMoCap.cmd` and select **GEM-X → Model Manager → Download All**. Wait for the downloads to finish, then run **Help → Check System**. Installation and model downloads require internet access. See the [GEM-X setup guide](https://github.com/toyxyz/toyxyz_RGBMocap/blob/main/docs/models/GEMX.md) for details.
3. Place the `MotionKit` folder next to `RGBMoCap` or `toyxyz_RGBMocap`. Run `Start.cmd`. If prompted, select the installed `RGBMoCap.cmd` file. You can also set `RGBMOCAP_HOME` to the folder containing that file. MotionKit uses the Python runtime bundled with RGB MoCap.
4. Click **Проверить установку** (Check installation). Select **Видео** (Video) and **Куда сохранить** (Output folder). Set **Начало, с** (Start) and **Конец, с** (End) in seconds. Leave the end field blank to process through the end of the recording. For a first test, use a continuous 2–5 second shot from a stationary camera with both hands and feet visible.
5. Choose a preset under **Движение** (Motion) and a skeleton under **Экспорт** (Export). Select **Добавить меш манекена в FBX** to include the mannequin mesh. Click **Обработать видео** (Process video), then **Открыть результат** (Open results). Watch `export/review.mp4` before importing the FBX into your animation editor.

## Contact presets

| Preset | Desktop label | CLI value | Smoothing | Contact model |
| --- | --- | --- | --- | --- |
| Walking | Ходьба | `ground` | Standard | Both feet on a single ground plane |
| Parkour | Паркур | `parkour` | Light | Feet and palms at different heights |
| Rolls | Перекаты | `floorwork` | Light | Feet, palms, and body on one plane |
| Raw capture | Без коррекции | `raw` | Off | Original GEM-X motion |

Process one continuous shot at a time, from 4 to 1,800 frames (up to 60 seconds). For longer recordings, set a time range. Split clips at camera cuts.

If you see sliding, fast spins, or limbs disappearing behind objects, compare the corrected take with the raw capture. Contact positions are estimates. An animator still needs to match the motion to the exact obstacle geometry, reconstruct hidden poses, and refine complex stunts.

## Output files

Each run creates a separate `take_…` folder and keeps previous takes intact.

| File | Contents |
| --- | --- |
| `export/soma.fbx`, `export/soma.bvh` | SOMA skeleton animation. The BVH works with the Generic / Blender profile. The FBX may include helper bones. |
| `export/manny.fbx` or `export/quinn.fbx` | Animation on the selected UE5 mannequin, optionally with its mesh. UEFN requires a separate retargeting step. |
| `export/review.mp4` | Silent footage with XY and ZY views of the SOMA pose before mannequin retargeting. Both views track the pelvis horizontally. Teal marks the performer's left side and orange marks the right. |
| `export/joints.csv` | Zero-based frame index, time in seconds, and world coordinates for 77 SOMA joints in centimeters, with Y up. Positions are recorded before export shifts the origin. |
| `export/solver.json` | Contact solver report when correction is enabled. |
| `report.json` | Run settings, frame count, file sizes, and SHA-256 checksums. |
| `capture/`, `process.log` | Local RGB MoCap project and diagnostic log. Keep these for later edits. |

**Keep take folders out of version control.** They contain source frames and local file paths.

To refine contacts, open `capture/project.json` in RGB MoCap. Check the contact intervals for the hands and feet, apply corrections, and export again from RGB MoCap. For manual editing in Cascadeur, export the mannequin with its mesh and set up the control rig separately.

## Run from PowerShell

Run these commands from the MotionKit folder with RGB MoCap installed in the adjacent `RGBMoCap` folder. The example checks the installation and processes seconds 1–4 of `clip.mp4` using the parkour preset and the Manny skeleton.

```powershell
$env:RGBMOCAP_HOME = (Resolve-Path '..\RGBMoCap').Path
$python = Join-Path $env:RGBMOCAP_HOME 'runtime\python.exe'
& $python -I -B -X utf8 .\motionkit.py --check
& $python -I -B -X utf8 .\motionkit.py .\clip.mp4 --start 1 --end 4 --preset parkour --target manny --out .\output
```

| Option | Values or behavior |
| --- | --- |
| `--preset` | `ground`, `parkour`, `floorwork`, or `raw` |
| `--target` | `soma`, `manny`, or `quinn` |
| `--mesh` | Include the mannequin mesh |
| `--rgb` | Specify the RGB MoCap installation path |

Exit code 0 indicates success. If processing fails, check `process.log` in the take folder. If the launcher does not open, verify that the Windows installation contains `runtime/python.exe` and `cli_boot.py`.

## Storage and compatibility

On a Windows test system with an RTX 3080, RGB MoCap and the GEM-X model occupied about 23.6 GB, counting hard-linked files once and excluding download caches and footage. Allow 45–50 GB of free space for a fresh installation. Actual usage depends on the software versions and file system.

A three-second test clip with contact correction generated about 45 MB of working files, including exports. Reserve additional space for longer recordings.

Testing covered two local runs of 90 and 30 frames and FBX reimport in Blender 4.5. The Windows build of RGB MoCap used for testing had a manifest dated 2026-11-25. Future changes to the CLI or SOMA cache format may require updates to MotionKit.

MotionKit runs without Unreal Editor, Houdini, Kimodo, MotionBricks, or Cascadeur.
