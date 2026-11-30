# main.py — stdlib-only entrypoint for news-image-20261129 (b42).
# Copies the pre-rendered entry.png beside this file to the output dir.
# No network, no third-party imports: os and shutil only.
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
os.makedirs(OUT, exist_ok=True)
shutil.copyfile(os.path.join(HERE, "entry.png"), os.path.join(OUT, "entry.png"))
# The gate takes a whole PNG of at most 1 MiB and 1024x1024; entry.png is
# rendered at build time to meet those limits, so the copy is the whole entry.
print("wrote", os.path.join(OUT, "entry.png"))
