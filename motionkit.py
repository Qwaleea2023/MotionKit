"""Local video-to-motion runner. Requires a configured RGB MoCap installation."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from datetime import datetime

VERSION = "0.1.0"
HERE = Path(__file__).resolve().parent
PRESETS = {
    # Smoothing, correction mode, correction strength, palm contacts, body contacts.
    "ground": ("normal", "flat", "normal", False, False),
    "parkour": ("weak", "multi_level", "weak", True, False),
    "floorwork": ("weak", "flat", "normal", True, True),
    "raw": ("off", None, None, False, False),
}
TARGETS = ("manny", "quinn", "soma")
FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def locate(value=None):
    if value:
        return Path(value).expanduser().resolve()
    for p in (os.environ.get("RGBMOCAP_HOME"), HERE.parent / "RGBMoCap",
              HERE / "RGBMoCap", HERE.parent, HERE.parent / "toyxyz_RGBMocap"):
        if p and (Path(p) / "cli_boot.py").is_file():
            return Path(p).resolve()
    return None


def validate(start, end, preset, target, mesh):
    if preset not in PRESETS or target not in TARGETS:
        raise ValueError("Unknown preset or target.")
    if mesh and target == "soma":
        raise ValueError("Mesh export requires Manny or Quinn.")
    if not math.isfinite(start) or start < 0:
        raise ValueError("Start must be a non-negative time in seconds.")
    if end is not None and (not math.isfinite(end) or
                            not (4/30 - 1e-7 <= end-start <= 60 + 1e-7)):
        raise ValueError("Select 4 to 1800 frames (up to 60 seconds) per take.")


def invoke(home, args, log=None):
    if not home or not (home / "cli_boot.py").is_file() or not (home / "runtime/python.exe").is_file():
        raise ValueError("Select the installed RGB MoCap folder containing cli_boot.py and runtime.")
    cmd = [home / "runtime/python.exe", "-I", "-B", "-X", "utf8", "-u",
           home / "cli_boot.py", *args, "--json"]
    proc = subprocess.run(cmd, cwd=home, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", creationflags=FLAGS)
    if log:
        log.write("\n## " + str(args[0]) + "\n" + proc.stderr + "\n" + proc.stdout + "\n")
        log.flush()
    try:
        obj = json.loads(proc.stdout)
    except ValueError as err:
        raise RuntimeError((proc.stderr or proc.stdout or "No RGB MoCap response")[-800:]) from err
    if proc.returncode or not obj.get("ok"):
        raise RuntimeError(str(obj.get("error") or obj.get("message") or obj)[-1000:])
    return obj


def check(home):
    data = invoke(home, ["check", "--model", "gemx"])
    if data.get("missing_models") or data.get("runtime") != "verified":
        raise RuntimeError("Check Setup_GEMX.cmd and Model Manager: " + str(data))
    return data


def check_file(path, frames):
    if not path.is_file() or path.stat().st_size < 256:
        raise RuntimeError("Missing or empty export: " + path.name)
    if path.suffix == ".fbx":
        with path.open("rb") as f:
            if not f.read(24).startswith(b"Kaydara FBX Binary"):
                raise RuntimeError("Unexpected FBX header: " + path.name)
    elif path.suffix == ".bvh":
        with path.open(encoding="utf-8-sig") as f:
            for line in f:
                if line.strip() == "MOTION":
                    break
            if int(next(f).split(":")[1]) != frames or abs(float(next(f).split(":")[1])-1/30) > 1e-6:
                raise RuntimeError("BVH duration mismatch")
            if sum(bool(line.strip()) for line in f) != frames:
                raise RuntimeError("Incomplete BVH motion section")


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return {"bytes": path.stat().st_size, "sha256": h.hexdigest()}


def process(video, out, home, preset="ground", target="manny", start=0.0,
            end=None, mesh=False, progress=print):
    validate(start, end, preset, target, mesh)
    video = Path(video).expanduser().resolve(strict=True)
    if not video.is_file():
        raise ValueError("Select one video file.")
    progress("1/6   Checking GEM-X")
    check(home)
    smooth, mode, strength, palms, body = PRESETS[preset]
    out = Path(out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    job = Path(tempfile.mkdtemp(dir=out, prefix=f"take_{stamp}_"))
    workspace = job / "capture"
    exports = job / "export"
    exports.mkdir()
    settings = {"version": VERSION, "preset": preset, "target": target,
                "start": start, "end": end, "mesh": mesh, "smoothing": smooth,
                "correction": mode, "strength": strength, "hand_lock": palms, "body_contact": body}
    print("Working folder:", job, flush=True)
    try:
        with (job / "process.log").open("x", encoding="utf-8") as log:
            steps = ["reconstruct", video, "--model", "gemx", "--project", workspace,
                     "--gemx-smoothing", smooth, "--no-correction", "--start", str(start)]
            if end is not None:
                steps += ["--end", str(end)]
            plan = invoke(home, [*steps, "--dry-run"], log)
            a, b = plan["range_seconds"]
            if not 4/30 - 1e-7 <= b-a <= 60.0000001:
                raise ValueError("Set Start and End to a clip of at most 60 seconds.")
            progress("2/6   Detecting body and hands")
            result = invoke(home, steps, log)
            take = Path(result["project"]).resolve()
            if not take.is_relative_to(workspace.resolve()):
                raise RuntimeError("Unexpected output location.")
            meta = json.loads((take / "soma-result.json").read_text(encoding="utf-8"))
            n = int(meta["frames"])
            if meta["fps"] != 30 or meta["skeleton"] != "soma-native77" or not 4 <= n <= 1800:
                raise RuntimeError("Expected a SOMA Native77 take at 30 fps.")
            settings.update(frames=n, fps=30, actual_range=[a,b])
            progress("3/6   Solving contacts" if mode else "3/6   Preserving raw motion")
            if mode:
                result = invoke(home, ["correct", workspace, "--model", "gemx", "--mode", mode,
                    "--preset", strength, "--auto-floor", "--foot-lock",
                    "--hand-lock" if palms else "--no-hand-lock",
                    "--body-contact" if body else "--no-body-contact", "--no-stay-in-place"], log)
            selected = "corrected_initial" if mode else "initial"
            if result["result"] != selected or Path(result["project"]).resolve() != take:
                raise RuntimeError("The selected motion does not match this take.")
            progress("4/6   Exporting SOMA and animation tracks")
            jobs = [("soma.bvh", ["--format", "bvh", "--place-at-origin"]),
                    ("soma.fbx", ["--format", "fbx", "--fbx-compatibility", "--place-at-origin"])]
            if target != "soma":
                jobs.append((target + ".fbx", ["--format", "fbx", "--fbx-profile",
                             "ue5_mannequin", "--ue5-target", target] +
                             (["--include-mesh"] if mesh else [])))
            for name, flags in jobs:
                path = exports / name
                invoke(home, ["export", workspace, "--model", "gemx", "--result",
                              selected, *flags, "--output", path], log)
                check_file(path, n)
            progress("5/6   Rendering synchronized preview")
            command = [home / "runtime/python.exe", "-I", "-B", "-X", "utf8", HERE / "review.py",
                       take, exports, home / "tools/bin/ffmpeg.exe", selected]
            rv = subprocess.run(command, stdout=log, stderr=log, creationflags=FLAGS)
            if rv.returncode:
                raise RuntimeError("Preview failed. The completed FBX and BVH exports are preserved.")
            progress("6/6   Checking output files")
            settings["files"] = {path.name: digest(path) for path in sorted(exports.iterdir()) if path.is_file()}
            (job / "report.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")
    except Exception as exc:
        raise RuntimeError(f"{exc}\nLog: {job / 'process.log'}") from exc
    return exports


def main():
    parser = argparse.ArgumentParser(description="MotionKit | RGB MoCap to FBX, BVH and tracking review")
    parser.add_argument("video", type=Path, nargs="?")
    parser.add_argument("--rgb", type=Path)
    parser.add_argument("--out", type=Path, default=Path.home() / "Videos" / "MotionKit")
    parser.add_argument("--start", type=float, default=0.0)
    parser.add_argument("--end", type=float)
    parser.add_argument("--preset", choices=PRESETS, default="ground")
    parser.add_argument("--target", choices=TARGETS, default="manny")
    parser.add_argument("--mesh", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.video and not args.check:
        parser.error("provide a video or use --check")
    try:
        home = locate(args.rgb)
        if args.check:
            print(json.dumps(check(home)))
        else:
            print(process(args.video, args.out, home, args.preset, args.target, args.start,
                          args.end, args.mesh, progress=lambda s: print(s, flush=True)))
    except (OSError, RuntimeError, ValueError, KeyError, StopIteration) as exc:
        print("MotionKit:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
