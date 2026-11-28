# NEXORA Gesture Particle Engine

Interactive 3D particle system controlled by hand gestures.

## Peta Kode

- `main.py`: mengatur jendela Pygame, membaca gesture, memilih formasi, dan
  menjalankan loop animasi. Penjelasan rinci: [`main.md`](main.md).
- `gestur.py`: membaca webcam pada thread terpisah, mengenali pose tangan, dan
  menyediakan posisi telapak serta frame kamera. Penjelasan rinci:
  [`gestur.md`](gestur.md).
- `particels.py`: membuat target bentuk partikel, mensimulasikan gerak pegas,
  memproyeksikan koordinat 3D, dan menggambar partikel. Penjelasan rinci:
  [`particle.md`](particle.md).
- `config.py`: menyimpan ukuran layar, jumlah partikel, parameter fisika,
  warna, dan pengaturan kamera.
- `req.txt`: daftar pustaka Python yang perlu dipasang untuk menjalankan proyek.
- `hand_landmarker.task`: file model MediaPipe yang dipakai `gestur.py`; ini data
  model, bukan berkas kode yang dapat diberi komentar baris demi baris.

## Technologies

- Python
- OpenCV
- MediaPipe
- Pygame
- NumPy

## Features

- Real-time hand tracking
- Open Palm Explosion
- Fist Saturn Formation
- 3D particle projection
- Smooth particle physics
- Fullscreen futuristic interface

## Controls

- Open Palm: Particle Explosion
- Fist: Saturn Formation
- Other gestures: Ambient Mode
- ESC: Exit application

## Installation

Use Python 3.13. In this directory, create and activate a virtual environment,
then install the project dependencies:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r req.txt
```

Run the application from this directory:

```bash
python main.py
```

The hand-landmarker model is included as `hand_landmarker.task`. Connect a
webcam and allow camera access before starting the application. Press ESC to
exit.