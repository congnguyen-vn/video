"""Extract a cover frame from a Phim Hay MP4 and stamp the Du Lịch Phú Dũng brand badge."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.brand_cover import apply_brand_cover


def make_phim_hay_cover(mp4_path, out_path, at_seconds=2.0, orientation="vertical"):
    mp4_path = Path(mp4_path)
    out_path = Path(out_path)
    if not mp4_path.is_file():
        raise FileNotFoundError(f"Missing video: {mp4_path}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ff = os.environ.get("FFMPEG", "ffmpeg")
    cmd = [
        ff, "-v", "error", "-y",
        "-ss", str(at_seconds),
        "-i", str(mp4_path),
        "-frames:v", "1",
        "-q:v", "2",
        str(out_path),
    ]
    res = subprocess.run(cmd)
    if res.returncode != 0 or not out_path.is_file():
        cmd[4] = "0.0"
        subprocess.run(cmd, check=True)
    return apply_brand_cover(out_path, position="top_left", orientation=orientation)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("Usage: python engine/phim_hay_cover.py <video.mp4> <out_cover.jpg> [vertical|horizontal]")
    orient = sys.argv[3] if len(sys.argv) > 3 else "vertical"
    print(make_phim_hay_cover(sys.argv[1], sys.argv[2], orientation=orient))
