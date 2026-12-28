"""Bundle the build environment's Expat library for Rasterio on Vercel."""
from pathlib import Path
from shutil import copyfile

target = Path(__file__).resolve().parents[1] / "backend" / "libexpat.so.1"
for directory in ("/usr/lib64", "/lib64", "/usr/lib/x86_64-linux-gnu", "/lib/x86_64-linux-gnu"):
    source = Path(directory) / target.name
    if source.is_file():
        copyfile(source, target)
        break
else:
    raise SystemExit("Missing libexpat.so.1 in build environment")
