# Orilla del Mar – คอนโดริมหาด 3D

โมเดล Blender ของคอนโด และสำเนาทดลองของเว็บที่ใช้ตึก คน รถ และตึกรอบข้างชุดใหม่

| ส่วน | ไฟล์ |
|---|---|
| โมเดลหลัก | `beachfront_condo.blend` (Blender 5.3) |
| โมเดลสำหรับโปรแกรมอื่น | `beachfront_condo.glb`, `beachfront_condo_web.glb` (เบา) |
| ภาพเรนเดอร์ | `renders/` |
| เว็บทดลอง | `orilla/` |
| สคริปต์สร้างโมเดล | `build.py`, `lib.py`, `lib2.py` |
| สคริปต์ส่งออก | `export_*.py` |
| เสียงและเพลง (สังเคราะห์เองทั้งหมด) | `orilla/sound.js`, `orilla/snd/`, `sound_synth.js`, `sound_make.py` |
| สคริปต์สร้างหน้าเว็บทดลอง | `make_trial.py` |

## เปิดเว็บทดลองบนเครื่อง

```
python -m http.server 8765 --bind 127.0.0.1 --directory orilla
```

แล้วเปิด http://localhost:8765

`orilla/hand/` (ไฟล์สำหรับ "ควบคุมด้วยมือ") ไม่ได้อยู่ในชุดนี้ ปุ่มนั้นจึงใช้ไม่ได้เมื่อเปิดบนเครื่อง

## แก้หน้าเว็บทดลอง

อย่าแก้ `orilla/index.html` ตรง ๆ ให้แก้ `make_trial.py` แล้วรัน ไฟล์นี้สร้างจาก `orilla/index_original.html`

```
blender --background --factory-startup --python export_kit.py    # people, cars, buildings
blender --background --factory-startup --python export_furn.py   # furniture
blender --background --factory-startup --python sound_make.py    # sounds: then open http://127.0.0.1:8766 in a browser
python make_trial.py          # orilla/index.html = trial copy
python make_trial.py --live   # orilla/index_live.html = real site (upload as index.html)
```
