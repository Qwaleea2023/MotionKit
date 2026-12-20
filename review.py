"""Render only the selected native take. Runs inside RGB MoCap's Python."""
import csv
import json
from pathlib import Path
import subprocess
import sys

import cv2 as cv
import numpy as np


def review(take, out, encoder, selection):
    with np.load(take / "soma-rig.npz", allow_pickle=False) as rig:
        names = rig["names"].tolist()
        parents = rig["parents"].tolist()
    world = take / "soma-world.npy"
    if selection == "corrected_initial":
        data = json.loads((take / "soma-correction.json").read_text(encoding="utf-8"))
        world = take / "soma-corrections" / data["generation"] / "soma-world.npy"
        if not world.resolve().is_relative_to(take.resolve()):
            raise ValueError("Invalid take")
        (out / "solver.json").write_text(json.dumps(data["report"], indent=2), encoding="utf-8")
    matrices = np.load(world, allow_pickle=False)
    frames = json.loads((take / "soma-result.json").read_text(encoding="utf-8"))["frames"]
    if matrices.shape != (frames, 77, 4, 4) or not np.isfinite(matrices).all():
        raise ValueError("Invalid transforms")
    points = matrices[:, :, :3, 3].astype(float) * 100
    with (out / "joints.csv").open("x", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["frame", "seconds"] + [f"{name}_{axis}_cm" for name in names for axis in "xyz"])
        for i, row in enumerate(points):
            w.writerow([i, round(i/30, 6), *row.flatten().round(4).tolist()])

    cap = cv.VideoCapture(str(take / "input.mp4"))
    if not cap.isOpened() or abs(cap.get(cv.CAP_PROP_FPS)-30) > .01:
        raise ValueError("Expected a synchronized 30 fps reference.")
    target = out / "review.mp4"
    ff = [encoder, "-nostdin", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "bgr24",
          "-s", "1280x720", "-r", "30", "-i", "-", "-an", "-vcodec", "libx264", "-crf", "17",
          "-preset", "fast", "-threads", "4", "-pix_fmt", "yuv420p", "-movflags", "+faststart", target]
    aa = cv.LINE_AA
    paper, light, dim = (29, 24, 20), (247, 242, 231), (170, 159, 147)
    left, right = (196, 221, 80), (93, 149, 255)
    y0, y1 = min(0., points[:,:,1].min()), points[:,:,1].max()
    rel = points - points[:, :1]
    scale = min(465/max(y1-y0, 1), 171/max(abs(rel[:,:,[0,2]]).max(), 1), 3.1)
    frame = np.empty((720,1280,3), np.uint8)
    def label(s,x,y,k=.52,c=light,w=1):
        cv.putText(frame, s, (x,y), cv.FONT_HERSHEY_SIMPLEX, k, c, w, aa)
    def point(p):
        return tuple(np.rint(p).astype(int))
    def line(a,b,c,w=1):
        cv.line(frame,point(a),point(b),c,w,aa)
    def dot(p,r,c):
        cv.circle(frame,point(p),r,c,-1,aa)
    proc = subprocess.Popen(ff, stdin=subprocess.PIPE)
    try:
        for i, row in enumerate(points):
            ok, img = cap.read()
            if not ok:
                raise RuntimeError(f"Reference frame {i} missing")
            frame[:] = paper
            label("MOTIONKIT",25,44,.76,left,2)
            label("SOMA   /   77 JOINTS",215,43,.47,dim)
            label("CORRECTED" if selection.startswith("corrected") else "RAW",486,43,.47,light)
            for x,c,s in [(984,left,"LEFT"),(1082,right,"RIGHT")]:
                dot((x,38),5,c)
                label(s,x+13,44,.46)
            line((24,71),(1256,71),(55,49,43))
            label("01   SOURCE",25,103,.46,dim)
            frame[123:622,24:490] = (18,15,13)
            h,w = img.shape[:2]
            m = min(464/w,498/h)
            nw,nh = max(1,round(w*m)),max(1,round(h*m))
            x,y = 257-nw//2,372-nh//2
            frame[y:y+nh,x:x+nw] = cv.resize(img,(nw,nh), interpolation=cv.INTER_AREA)
            for cx, axis, title in [(688,0,"02   FRONT  /  XY"),(1070,2,"03   SIDE  /  ZY")]:
                label(title,cx-172,103,.46,dim)
                ground = 610+y0*scale
                for off in range(-150,151,50):
                    line((cx+off,126),(cx+off,620),(39,33,29))
                line((cx-173,ground),(cx+173,ground),(80,73,68))
                pos = np.stack([cx+rel[i,:,axis]*scale,ground-row[:,1]*scale],axis=1)
                for bone in np.argsort(row[:,2 if axis==0 else 0]):
                    parent = parents[bone]
                    if parent < 0: continue
                    name = names[bone]
                    color = left if name.startswith("Left") else right if name.startswith("Right") else light
                    fine = any(s in name for s in ("Thumb","Pinky","Middle","Index","Ring","Eye","Jaw"))
                    line(pos[bone],pos[parent],color,1 if fine else 5)
                    if not fine:
                        dot(pos[bone],5,color)
                        dot(pos[bone],2,paper)
                dot(pos[0],7,light)
                dot((pos[6]+pos[7])/2,max(5,round(scale*8)),light)
            label("FRAME  %04d / %04d" % (i+1,frames),25,673,.55)
            label("%06.3f s" % (i/30),298,673,.55,dim)
            label("30 FPS",1178,673,.46,dim)
            line((25,697),(1255,697),(60,53,46),3)
            line((25,697),(25+1230*(i+1)/frames,697),left,3)
            proc.stdin.write(frame.tobytes())
    finally:
        cap.release()
        proc.stdin.close()
        rc = proc.wait()
    if rc:
        raise RuntimeError("FFmpeg encoding failed")
    check = cv.VideoCapture(str(target))
    try:
        count = 0
        while check.grab():
            count += 1
        if count != frames:
            raise RuntimeError(f"Rendered {count} of {frames} frames")
    finally:
        check.release()


if __name__ == "__main__":
    review(*map(Path, sys.argv[1:4]), sys.argv[4])
