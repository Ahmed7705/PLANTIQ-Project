# -*- coding: utf-8 -*-
import os
from PIL import Image

d = 'doc_screenshots'
files = sorted([f for f in os.listdir(d) if f.endswith('.png')])
print(f"Total screenshots: {len(files)}")
for f in files:
    path = os.path.join(d, f)
    sz = os.path.getsize(path)
    # Check if image is suspiciously small or identical
    print(f"{f}: {sz} bytes")

