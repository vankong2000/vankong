"""Verify the IF OXYGEN Python runtime and optional media tools."""
import importlib
import shutil
import sys

modules = ("numpy", "cv2", "yaml", "if_oxygen")
failed = False
for name in modules:
    try:
        mod = importlib.import_module(name)
        print(f"[OK] Python module: {name} ({getattr(mod, '__version__', 'installed')})")
    except Exception as exc:
        failed = True
        print(f"[MISSING] Python module: {name}: {exc}")
for name in ("ffmpeg", "ffprobe", "blender"):
    path = shutil.which(name)
    print(f"[{'OK' if path else 'OPTIONAL/MISSING'}] Executable: {name}" + (f" -> {path}" if path else ""))
if failed:
    sys.exit(1)
print("Core Python runtime verified. Blender/FFmpeg are required for media rendering.")
