#!/usr/bin/env python3
"""Prepare exact media for a 16:9 edit.
  segment  <url_or_file> <start> <seconds> <out.mp4>          fetch one part of a long film
  frames   <file> <start> <seconds> <out.jpg> [fps] [gamma]   frame sheet, each frame labelled with its second
  tv       <file> <start> <seconds> <out.mp4> [gamma]         small/4:3 tape -> framed TV picture on a blurred background
  clip     <file> <start> <seconds> <out.mp4>                 plain 1920x1080 cut
  wide     <image> <out.jpg>                                  extend sides to 16:9 so a product is not cropped
  crop     <image> <x0> <y0> <x1> <y1> <out.jpg>              fractions 0-1; detail close-ups
  blurfill <image> <out.jpg>                                  small photo on its own blurred copy
  redact   <image> <x0> <y0> <x1> <y1>                        blur phone numbers, plates, private details (pixels)"""
import os, subprocess, sys
os.environ["PATH"] = os.path.expanduser("~/.local/bin:") + os.environ.get("PATH", "")
os.environ.setdefault("SSL_CERT_FILE", "/etc/ssl/cert.pem")     # static ffmpeg has no CA list; keep verification on


def ff(*a): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *map(str, a)], check=True)


def wide(im):
    import cv2, numpy as np
    h, w = im.shape[:2]; W = int(h * 16 / 9)
    if W <= w: return im
    p = (W - w) // 2; big = cv2.copyMakeBorder(im, 0, 0, p, W - w - p, cv2.BORDER_REPLICATE); bl = cv2.GaussianBlur(big, (0, 0), h / 25)
    k = np.zeros((h, W), np.float32); k[:, p + 20:p + w - 20] = 1; k = cv2.GaussianBlur(k, (0, 0), 16)[..., None]
    return (big * k + bl * (1 - k)).astype(np.uint8)


def main(a):
    c = a[0]
    if c == "segment": ff("-ss", a[2], "-i", a[1], "-t", a[3], "-an", "-c:v", "libx264", "-crf", 14, "-preset", "fast", a[4])
    elif c == "clip":
        ff("-ss", a[2], "-i", a[1], "-t", a[3], "-an", "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,setsar=1", "-c:v", "libx264", "-crf", 17, "-pix_fmt", "yuv420p", a[4])
    elif c == "frames":
        import tempfile; from pathlib import Path; from PIL import Image, ImageDraw
        fps = float(a[5]) if len(a) > 5 else 2.0; g = a[6] if len(a) > 6 else "1.0"
        with tempfile.TemporaryDirectory() as t:
            n = max(1, int(float(a[3]) * fps)); L = []
            for k in range(min(n, 120)):
                s = float(a[2]) + k / fps; o = f"{t}/{k:03d}.jpg"
                ff("-ss", f"{s:.3f}", "-i", a[1], "-frames:v", 1, "-vf", f"eq=gamma={g},scale=240:-2", o)
                if Path(o).exists(): L.append((s, Image.open(o).convert("RGB")))
            h = L[0][1].height; sh = Image.new("RGB", (8 * 240, ((len(L) + 7) // 8) * h)); d = ImageDraw.Draw(sh)
            for k, (s, im) in enumerate(L): sh.paste(im, ((k % 8) * 240, (k // 8) * h)); d.text(((k % 8) * 240 + 4, (k // 8) * h + 3), f"{s:.2f}s", fill="yellow")
            sh.save(a[4], quality=88)
    elif c == "tv":
        g = a[5] if len(a) > 5 else "1.0"
        ff("-ss", a[2], "-t", a[3], "-i", a[1], "-filter_complex", "[0:v]crop=iw*0.95:ih*0.965,hqdn3d=3:2:5:4,eq=gamma=" + g + ":saturation=1.1,fps=30,split[a][b];"
           "[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,gblur=sigma=40,eq=brightness=-0.12[bg];[b]scale=-2:1010:flags=lanczos,unsharp=5:5:0.5[fg];"
           "[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1", "-an", "-c:v", "libx264", "-crf", 16, "-pix_fmt", "yuv420p", a[4])
    else:
        import cv2, numpy as np
        im = cv2.imread(a[1])
        if im is None: sys.exit("Can't read " + a[1])
        h, w = im.shape[:2]; q = [cv2.IMWRITE_JPEG_QUALITY, 95]
        if c == "wide": cv2.imwrite(a[2], wide(im), q)
        elif c == "crop":
            x0, y0, x1, y1 = map(float, a[2:6]); cv2.imwrite(a[6], im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)], q)
        elif c == "redact":
            x0, y0, x1, y1 = map(int, a[2:6]); im[y0:y1, x0:x1] = cv2.GaussianBlur(im[y0:y1, x0:x1], (0, 0), 18); cv2.imwrite(a[1], im, q)
        elif c == "blurfill":
            s = max(1920 / w, 1080 / h); b = cv2.resize(im, (int(w * s) + 1, int(h * s) + 1)); y = (b.shape[0] - 1080) // 2; x = (b.shape[1] - 1920) // 2
            o = (cv2.GaussianBlur(b[y:y + 1080, x:x + 1920], (0, 0), 40) * 0.6).astype(np.uint8)
            f = min(1600 / w, 984 / h); fg = cv2.resize(im, (int(w * f), int(h * f)), interpolation=cv2.INTER_LANCZOS4)
            y = (1080 - fg.shape[0]) // 2; x = (1920 - fg.shape[1]) // 2; o[y:y + fg.shape[0], x:x + fg.shape[1]] = fg; cv2.imwrite(a[2], o, q)
        else: print(__doc__); return
    print("done")


if __name__ == "__main__":
    main(sys.argv[1:]) if len(sys.argv) > 2 else print(__doc__)
