# -*- coding: utf-8 -*-
import shutil
import os

src_base = r'C:\Users\Jazan\.gemini\antigravity\brain\0504ac5b-9f7e-4a63-9482-9491d50bca38\.user_uploaded'
dst_base = r'frontend\assets\scenery'

img_clean = os.path.join(src_base, 'media_1793832142374_667832c2.jpg')
img_telemetry = os.path.join(src_base, 'media_1793832142333_13a8f64e.jpg')
img_radar = os.path.join(src_base, 'media_1793832142360_de3cc701.jpg')

# Copy to dedicated new filenames
shutil.copyfile(img_clean, os.path.join(dst_base, 'farm_hero_iot.jpg'))
shutil.copyfile(img_telemetry, os.path.join(dst_base, 'farm_ai_telemetry.jpg'))
shutil.copyfile(img_radar, os.path.join(dst_base, 'farm_radar_mesh.jpg'))

# Also overwrite existing slides to ensure seamless fallback
shutil.copyfile(img_clean, os.path.join(dst_base, 'slide_drone.jpg'))
shutil.copyfile(img_clean, os.path.join(dst_base, 'farm_login.jpg'))
shutil.copyfile(img_telemetry, os.path.join(dst_base, 'slide_greenhouse.jpg'))
shutil.copyfile(img_telemetry, os.path.join(dst_base, 'farm_register.jpg'))
shutil.copyfile(img_radar, os.path.join(dst_base, 'slide_soil.jpg'))

print("All scenery images successfully replaced with the new PlantIQ IoT Station visuals!")
for f in os.listdir(dst_base):
    print(f" - {f} ({os.path.getsize(os.path.join(dst_base, f))} bytes)")

