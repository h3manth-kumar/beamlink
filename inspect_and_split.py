import sys
import json
import time
import subprocess
from pathlib import Path

input_path = Path(sys.argv[1])
output_dir = Path("output")

output_dir.mkdir(parents = True, exist_ok = True)
probe_cmd = [
    "ffprobe", "-v", "error", "-print_format", "json",
    "-show_format", "-show_streams", str(input_path) 
]
probe_res = subprocess.run(probe_cmd, capture_output = True, text = True, check = True)
probe_data = json.loads(probe_res.stdout)

video_out = output_dir/"video_only.mp4"

video_cmd = [
    "ffmpeg", "-y", "-i", str(input_path),
    "-c:v", "copy", "-an", "-movflags", "+faststart", str(video_out)
]

t0 = time.perf_counter()
subprocess.run(video_cmd, capture_output = True, text = True, check = True)
video_elapsed = time.perf_counter() - t0

audio_out = output_dir/"audio_only.m4a"

audio_cmd = [
    "ffmpeg", "-y", "-i", str(input_path),
    "-vn", "-c:a", "aac", "-b:a", "192k",str(audio_out) 
]
t1 = time.perf_counter()
subprocess.run(audio_cmd, capture_output = True, text = True, check = True)
audio_elapsed = time.perf_counter() - t1

video_size = video_out.stat().st_size
audio_size = audio_out.stat().st_size

print(f"video_only,mp4 : {video_elapsed:.2f}s, {video_size} bytes")
print(f"audio_only.mp4a : {audio_elapsed:.2f}s, {audio_size} bytes")


for path in (video_out, audio_out):
  probe_res = subprocess.run(
      ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", str(path), ], 
      capture_output=True, text=True, check=True,
  )
  out_probe = json.loads(probe_res.stdout)
  duration_s = float(out_probe["format"]["duration"])
  print(f"{path.name} duration (s) : {duration_s:.2f}")
    