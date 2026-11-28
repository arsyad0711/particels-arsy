# Dokumentasi Lengkap `GestureDetector`

Dokumen ini menjelaskan kode `GestureDetector` baris demi baris. Tujuan class ini adalah membaca gambar dari webcam, mendeteksi satu tangan menggunakan MediaPipe, mengenali pola empat jari, mengambil perkiraan posisi tangan, lalu menyediakan hasil terbaru kepada program animasi tanpa membuat loop animasi harus menunggu proses deteksi.

> **Gambaran singkat:** OpenCV mengambil frame webcam → frame diubah ke format yang dibutuhkan MediaPipe → MediaPipe menghasilkan landmark tangan → program mengklasifikasikan gesture dan mengambil posisi → hasil disimpan dengan pengunci (`Lock`) → bagian program lain membaca hasil melalui `update()` dan `get_frame()`.
---

# 2. Import library

Bagian import digunakan untuk memasukkan library dan komponen yang diperlukan program.

### Baris 1

```python
import cv2
```

- `import` adalah keyword Python untuk menggunakan modul atau library.
- `cv2` adalah modul Python dari OpenCV.
- OpenCV digunakan di sini untuk membuka webcam, membaca frame, membalik gambar, dan mengubah format warna.

Contoh penggunaan dalam kode ini:

```python
self.camera = cv2.VideoCapture(CAMERA_INDEX)
```

Artinya program menggunakan OpenCV untuk mengakses perangkat kamera.

### Baris 2

```python
import mediapipe as mp
```

- `mediapipe` adalah library dari Google untuk pemrosesan media, termasuk deteksi tangan.
- `as mp` memberikan nama alias `mp`.
- Alias membuat penulisan kode lebih singkat.

Tanpa alias, pemanggilan class bisa menjadi:

```python
mediapipe.tasks.vision.HandLandmarkerOptions
```

Dengan alias:

```python
mp.tasks.vision.HandLandmarkerOptions
```

Dalam proyek ini, MediaPipe bertugas mendeteksi titik-titik penting pada tangan.

### Baris 3

```python
from pathlib import Path
```

- `pathlib` adalah library bawaan Python untuk menangani lokasi dan nama file.
- `Path` adalah class yang memudahkan pembuatan dan pemeriksaan path.
- Kode ini menggunakannya untuk menemukan file model `hand_landmarker.task`.

Contoh:

```python
model_path = Path(__file__).with_name("hand_landmarker.task")
```

### Baris 4

```python
import threading
```

`threading` adalah library bawaan Python untuk menjalankan pekerjaan menggunakan thread.

Dalam program ini, thread digunakan agar proses membaca webcam dan mendeteksi gesture berjalan terpisah dari loop utama animasi.

Bayangkan ada dua pekerjaan:

1. Thread utama menggambar dan memperbarui animasi partikel.
2. Thread pekerja membaca webcam dan mendeteksi gesture.

Dengan pemisahan ini, loop animasi tidak harus menjalankan seluruh proses deteksi kamera secara langsung setiap kali menggambar frame.

**Catatan:** thread tidak otomatis membuat semua perhitungan Python berjalan paralel pada banyak inti CPU. Python umumnya memiliki Global Interpreter Lock (GIL), tetapi operasi I/O dan sebagian operasi native OpenCV/MediaPipe dapat berjalan dengan perilaku yang berbeda. Manfaat utama desain ini adalah memisahkan alur kerja kamera dari loop animasi.

### Baris 5

```python
import time
```

`time` adalah library bawaan Python untuk fungsi terkait waktu.

Di sini dipakai untuk:

- Memberi jeda singkat ketika webcam gagal memberikan frame.
- Membuat timestamp yang meningkat untuk pemrosesan video MediaPipe.

Contoh yang dipakai:

```python
time.sleep(0.01)
time.monotonic_ns()
```

### Baris 6–8

```python
from config import CAMERA_INDEX
from config import CAMERA_WIDTH
from config import CAMERA_HEIGHT
```

Ketiga baris ini mengambil variabel konfigurasi dari file `config.py`.

Misalnya isi `config.py`:

```python
CAMERA_INDEX = 0
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
```

Arti masing-masing:

| Variabel | Arti |
|---|---|
| `CAMERA_INDEX` | Nomor perangkat kamera yang ingin dibuka |
| `CAMERA_WIDTH` | Lebar gambar kamera yang diminta |
| `CAMERA_HEIGHT` | Tinggi gambar kamera yang diminta |

`CAMERA_INDEX = 0` biasanya berarti kamera pertama yang dikenali sistem. Jika ada beberapa kamera, indeksnya bisa berbeda.

`CAMERA_WIDTH` dan `CAMERA_HEIGHT` merupakan resolusi yang diminta kepada driver kamera. Perangkat atau backend kamera belum tentu menerima nilai tersebut persis seperti yang diminta.

---

# 3. Membuat class GestureDetector

### Baris

```python
class GestureDetector:
```

- `class` adalah keyword untuk mendefinisikan class.
- `GestureDetector` adalah nama class.
- Class merupakan cetak biru untuk membuat objek.

Class ini menggabungkan data dan fungsi yang berkaitan dengan deteksi gesture, misalnya:

- Objek model MediaPipe.
- Objek webcam.
- Status thread.
- Hasil deteksi terbaru.
- Fungsi pemeriksaan jari.
- Fungsi klasifikasi gesture.
- Fungsi mengambil posisi tangan.
- Fungsi menutup sumber daya.

Contoh membuat objeknya nanti:

```python
detector = GestureDetector()
```

Ketika baris tersebut dijalankan, Python membuat objek dan menjalankan method `__init__()` secara otomatis.

---

# 4. Constructor `__init__()`

### Baris

```python
def __init__(self):
```

`__init__()` adalah method khusus yang dipanggil ketika objek baru dibuat.

Contoh:

```python
detector = GestureDetector()
```

Saat Python menjalankan kode itu, isi `__init__()` dijalankan untuk menyiapkan model, webcam, variabel, dan thread.

Parameter:

- `self`: referensi ke objek yang sedang dibuat.
- Tidak ada parameter konfigurasi lain yang diminta secara langsung oleh constructor ini.

Mengapa banyak variabel ditulis dengan awalan `self.`?

Karena variabel tersebut disimpan sebagai atribut objek sehingga dapat diakses oleh method lain.

Contoh:

```python
self.camera
self.hands
self._result
```

Method `close()` nantinya dapat menggunakan `self.camera` karena kamera disimpan sebagai atribut objek.

---

# 5. Menentukan lokasi file model

### Baris

```python
model_path = Path(__file__).with_name("hand_landmarker.task")
```

Baris ini menentukan lokasi file model MediaPipe.

Kita pecah menjadi beberapa bagian.

**`__file__`**

Variabel khusus Python yang berisi lokasi file Python yang sedang dijalankan.

Misalnya file program berada di:

```text
/home/user/project/gesture.py
```

Maka `__file__` merujuk pada file `gesture.py` tersebut.

**`Path(__file__)`**

Mengubah lokasi file tersebut menjadi objek `Path`, sehingga bisa menggunakan operasi path dari `pathlib`.

**`.with_name("hand_landmarker.task")`**

Membuat path baru dengan nama file yang berbeda, tetapi tetap berada di direktori yang sama.

Misalnya:

```text
/home/user/project/gesture.py
```

menjadi:

```text
/home/user/project/hand_landmarker.task
```

**`model_path`**

Variabel untuk menyimpan lokasi file model.

Mengapa tidak cukup menulis:

```python
model_path = "hand_landmarker.task"
```

Karena path relatif seperti itu biasanya ditafsirkan berdasarkan current working directory saat program dijalankan. Menggunakan `__file__` membuat pencarian model didasarkan pada lokasi file Python ini.

---

# 6. Memeriksa apakah file model tersedia

### Baris

```python
if not model_path.is_file():
```

Bagian ini memeriksa apakah file model benar-benar ada.

Pecahannya:

- `model_path.is_file()` mengembalikan `True` jika path tersebut menunjuk ke sebuah file.
- `not` membalik nilai boolean.
- `if` menjalankan blok kode jika kondisi bernilai `True`.

Jadi:

```python
if not model_path.is_file():
```

berarti:

"Jika file model tidak ditemukan, jalankan kode di dalam blok ini."

Contoh logika:

| `model_path.is_file()` | Setelah `not` | Tindakan |
|---|---|---|
| `True` | `False` | Lewati blok `if` |
| `False` | `True` | Jalankan blok `if` |

### Baris

```python
raise FileNotFoundError(
    f"Model deteksi tangan tidak ditemukan: {model_path}"
)
```

`raise` digunakan untuk memunculkan exception secara sengaja.

`FileNotFoundError` adalah jenis exception yang menandakan file tidak ditemukan.

Huruf `f` di depan string menunjukkan **f-string**, yaitu string yang dapat menyisipkan nilai variabel menggunakan `{}`.

Contoh:

```python
nama_file = "hand_landmarker.task"
print(f"File yang dicari: {nama_file}")
```

Output:

```text
File yang dicari: hand_landmarker.task
```

Pada kode utama, `{model_path}` akan diganti dengan path lengkap model.

Mengapa memakai exception?

Agar program berhenti pada tahap persiapan dengan pesan yang jelas, daripada melanjutkan dan gagal kemudian ketika model hendak digunakan.

---

# 7. Membuat konfigurasi MediaPipe

### Baris

```python
options = mp.tasks.vision.HandLandmarkerOptions(
```

Baris ini membuat objek konfigurasi untuk Hand Landmarker.

- `mp.tasks.vision` mengakses komponen vision dari MediaPipe Tasks.
- `HandLandmarkerOptions` adalah class konfigurasi untuk pendeteksi landmark tangan.
- `options` adalah variabel yang menyimpan pengaturan tersebut.

Konfigurasi ini belum menjalankan deteksi. Ia menyiapkan pilihan yang akan digunakan saat objek Hand Landmarker dibuat.

### Baris

```python
base_options=mp.tasks.BaseOptions(
```

`base_options` berisi pengaturan dasar untuk model MediaPipe.

Di dalamnya kita menentukan file model yang akan digunakan.

### Baris

```python
model_asset_path=str(model_path)
```

Baris ini memberikan lokasi file model kepada MediaPipe.

- `model_asset_path` adalah parameter lokasi file model.
- `str(model_path)` mengubah objek `Path` menjadi string.

Contoh:

```python
model_path = Path("/home/user/project/hand_landmarker.task")

print(str(model_path))
```

Hasilnya berupa teks path:

```text
/home/user/project/hand_landmarker.task
```

MediaPipe kemudian menggunakan file tersebut untuk menjalankan model deteksi tangan.

### Baris

```python
running_mode=mp.tasks.vision.RunningMode.VIDEO,
```

Baris ini menentukan mode pemrosesan.

MediaPipe memiliki beberapa mode penggunaan, antara lain:

| Mode | Penggunaan |
|---|---|
| `IMAGE` | Memproses gambar satu per satu |
| `VIDEO` | Memproses rangkaian frame video dengan timestamp |
| `LIVE_STREAM` | Memproses aliran gambar secara asynchronous menggunakan callback |

Program ini memilih `VIDEO` karena sumber input-nya adalah webcam yang menghasilkan rangkaian frame.

Dalam mode `VIDEO`, pemanggilan deteksi dilakukan dengan method:

```python
self.hands.detect_for_video(image, timestamp_ms)
```

Setiap frame perlu diberi timestamp dalam milidetik yang meningkat secara monoton.

### Baris

```python
num_hands=1,
```

Menentukan jumlah maksimum tangan yang ingin dideteksi.

Nilai `1` berarti model diminta mendeteksi maksimal satu tangan.

Jika ingin mendeteksi dua tangan, jumlahnya dapat diubah menjadi `2`, dengan penyesuaian logika program untuk memproses lebih dari satu hasil tangan.

### Baris

```python
min_hand_detection_confidence=0.65,
```

Menentukan ambang kepercayaan minimum untuk deteksi awal tangan.

Nilai `0.65` setara dengan 65% pada skala confidence 0 sampai 1.

Secara umum, semakin tinggi ambangnya, semakin ketat syarat penerimaan deteksi. Namun, menaikkan nilai tidak selalu berarti hasil keseluruhan lebih baik; tangan yang terlihat kurang jelas bisa lebih sering tidak terdeteksi.

### Baris

```python
min_hand_presence_confidence=0.65,
```

Menentukan ambang minimum confidence untuk keberadaan tangan pada proses deteksi/landmark.

Parameter ini membantu menentukan apakah hasil keberadaan tangan cukup meyakinkan untuk diterima.

### Baris

```python
min_tracking_confidence=0.65,
```

Menentukan ambang confidence minimum untuk pelacakan tangan antar-frame.

Karena input berasal dari video, MediaPipe berusaha mempertahankan identitas dan pelacakan tangan dari frame sebelumnya ke frame berikutnya.

### Baris

```python
)
```

Menutup pemanggilan `HandLandmarkerOptions`.

Setelah baris ini, variabel `options` sudah berisi seluruh konfigurasi yang ditentukan.

---

# 8. Membuat objek Hand Landmarker

### Baris

```python
self.hands = mp.tasks.vision.HandLandmarker.create_from_options(options)
```

Baris ini membuat objek Hand Landmarker berdasarkan konfigurasi `options`.

Pecahannya:

- `self.hands`: atribut objek yang akan menyimpan pendeteksi tangan.
- `mp.tasks.vision.HandLandmarker`: komponen pendeteksi tangan MediaPipe.
- `.create_from_options(options)`: membuat objek pendeteksi berdasarkan konfigurasi yang telah disiapkan.

Perbedaan penting:

```python
options = ...
```

hanya membuat konfigurasi.

Sedangkan:

```python
self.hands = ...create_from_options(options)
```

membuat objek pendeteksi yang nantinya benar-benar digunakan untuk memproses gambar.

Objek ini juga perlu ditutup ketika program selesai menggunakan:

```python
self.hands.close()
```

---

# 9. Membuka webcam menggunakan OpenCV

Komentar:

```python
# Membuka webcam
```

Tanda `#` digunakan untuk menulis komentar. Python tidak menjalankan isi komentar sebagai instruksi program.

### Baris

```python
self.camera = cv2.VideoCapture(CAMERA_INDEX)
```

Baris ini mencoba membuka perangkat kamera.

- `cv2.VideoCapture()` adalah class OpenCV untuk mengambil gambar dari kamera atau sumber video.
- `CAMERA_INDEX` menentukan perangkat yang ingin dibuka.
- `self.camera` menyimpan objek kamera agar dapat digunakan oleh method lain.

Contoh:

```python
CAMERA_INDEX = 0
```

Biasanya membuka kamera pertama yang tersedia.

Setelah berhasil dibuka, frame dapat diambil menggunakan:

```python
success, frame = self.camera.read()
```

### Baris

```python
self.camera.set(
    cv2.CAP_PROP_FRAME_WIDTH,
    CAMERA_WIDTH
)
```

Pemanggilan `.set()` digunakan untuk meminta perubahan properti kamera.

`cv2.CAP_PROP_FRAME_WIDTH` adalah properti lebar frame.

`CAMERA_WIDTH` adalah nilai lebar yang diminta.

Jika:

```python
CAMERA_WIDTH = 640
```

program meminta lebar gambar sebesar 640 piksel.

Mengapa ditulis dalam beberapa baris?

Agar parameter lebih mudah dibaca. Bentuk satu barisnya juga bisa ditulis:

```python
self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
```

Kedua bentuk tersebut memiliki tujuan yang sama.

### Baris

```python
self.camera.set(
    cv2.CAP_PROP_FRAME_HEIGHT,
    CAMERA_HEIGHT
)
```

Sama seperti pengaturan lebar, tetapi properti yang diubah adalah tinggi frame.

Jika:

```python
CAMERA_HEIGHT = 480
```

program meminta tinggi gambar sebesar 480 piksel.

Lebar 640 dan tinggi 480 menghasilkan resolusi yang diminta sebesar 640 × 480.

**Penting:** `.set()` merupakan permintaan kepada backend kamera. Tidak semua webcam atau driver menerima resolusi yang diminta. Untuk memeriksa hasil aktual, gunakan `.get()`:

```python
actual_width = self.camera.get(cv2.CAP_PROP_FRAME_WIDTH)
actual_height = self.camera.get(cv2.CAP_PROP_FRAME_HEIGHT)

print(actual_width, actual_height)
```

### Baris

```python
self.camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)
```

Baris ini meminta ukuran buffer kamera menjadi satu frame.

Apa itu buffer?

Buffer adalah tempat penyimpanan sementara data frame sebelum dibaca oleh program.

Dalam pemrosesan webcam real-time, buffer yang terlalu besar bisa membuat program memproses frame lama sehingga tampilan terasa tertinggal.

Meminta buffer berukuran satu dapat membantu mengurangi keterlambatan pada backend yang mendukung properti ini.

Namun, dukungan `CAP_PROP_BUFFERSIZE` bergantung pada backend dan driver. Jadi, nilai `1` tidak menjamin semua kamera benar-benar menggunakan buffer satu frame.

---

# 10. Memeriksa apakah webcam berhasil dibuka

### Baris

```python
if not self.camera.isOpened():
```

`isOpened()` memeriksa apakah objek kamera berhasil membuka sumber video.

Nilai yang dikembalikan berupa boolean:

- `True`: kamera berhasil dibuka.
- `False`: kamera gagal dibuka.

Dengan `not`, kondisi ini berarti:

"Jika kamera tidak berhasil dibuka, jalankan blok berikut."

### Baris

```python
self.hands.close()
```

Jika webcam gagal dibuka, objek MediaPipe yang sebelumnya sudah dibuat ditutup.

Ini merupakan bentuk pembersihan sumber daya.

Mengapa perlu?

Karena program sudah membuat objek model, tetapi tidak bisa melanjutkan proses deteksi tanpa webcam. Menutup objek yang sudah dibuat membantu menghindari sumber daya yang tertinggal.

### Baris

```python
raise RuntimeError("Webcam tidak dapat dibuka!")
```

Memunculkan exception `RuntimeError` dengan pesan bahwa webcam tidak dapat dibuka.

Kemungkinan penyebabnya antara lain:

- Kamera sedang digunakan aplikasi lain.
- Indeks kamera salah.
- Izin akses kamera tidak tersedia.
- Perangkat kamera tidak terhubung.
- Driver atau backend kamera mengalami masalah.

Karena menggunakan `raise`, program tidak meneruskan inisialisasi thread ketika kamera gagal dibuka.

---

# 11. Membuat sinyal untuk menghentikan thread

### Baris

```python
self._stop_event = threading.Event()
```

Baris ini membuat objek `Event` dari library `threading`.

`Event` adalah mekanisme komunikasi sederhana antar-thread menggunakan status yang dapat diatur.

Pada awalnya, event berada dalam kondisi belum disetel (`False`).

Dua method penting:

```python
self._stop_event.set()
```

Mengubah status menjadi aktif (`True`).

```python
self._stop_event.is_set()
```

Memeriksa apakah event sudah diaktifkan.

Nanti, loop deteksi akan terus berjalan selama sinyal berhenti belum diberikan.

Awalan `_` pada `_stop_event` adalah konvensi Python untuk menandakan atribut internal yang tidak dimaksudkan sebagai antarmuka publik utama.

---

# 12. Membuat Lock untuk melindungi data bersama

### Baris

```python
self._result_lock = threading.Lock()
```

Baris ini membuat sebuah mutex lock.

Mengapa diperlukan?

Karena ada dua thread yang bisa mengakses data yang sama:

1. Thread deteksi menulis hasil baru ke `self._result` dan `self._frame`.
2. Thread utama membaca data tersebut melalui `update()` dan `get_frame()`.

Jika akses dilakukan tanpa sinkronisasi, pembacaan dan penulisan dapat saling bertabrakan. Ini disebut **race condition**.

Lock membantu memastikan bagian kode yang menggunakan data bersama dilakukan secara bergantian.

Contoh:

```python
with self._result_lock:
    self._result = result
```

Ketika memasuki blok `with`, lock diambil. Setelah blok selesai, lock dilepaskan secara otomatis, termasuk ketika terjadi exception di dalam blok.

---

# 13. Menyiapkan nilai awal hasil deteksi

### Baris

```python
self._result = ("NO_HAND", (0.5, 0.5))
```

Baris ini menyimpan hasil awal sebelum tangan berhasil terdeteksi.

Strukturnya adalah tuple yang memiliki dua elemen:

```python
(
    "NO_HAND",
    (0.5, 0.5)
)
```

Elemen pertama:

```python
"NO_HAND"
```

Menunjukkan belum ada tangan yang terdeteksi.

Elemen kedua:

```python
(0.5, 0.5)
```

Merupakan posisi awal dengan koordinat ternormalisasi di tengah gambar.

Koordinat ternormalisasi biasanya berada pada rentang 0 sampai 1:

- `x = 0.0`: sisi kiri gambar.
- `x = 0.5`: bagian tengah horizontal.
- `x = 1.0`: sisi kanan gambar.
- `y = 0.0`: bagian atas gambar.
- `y = 0.5`: bagian tengah vertikal.
- `y = 1.0`: bagian bawah gambar.

Nilai ini bukan koordinat piksel.

Jika ukuran gambar 640 × 480, posisi `(0.5, 0.5)` kira-kira setara dengan:

```python
pixel_x = 0.5 * 640  # 320
pixel_y = 0.5 * 480  # 240
```

---

# 14. Menyiapkan tempat penyimpanan frame

### Baris

```python
self._frame = None
```

Membuat atribut `_frame` dengan nilai awal `None`.

`None` adalah nilai khusus Python yang berarti belum ada objek atau nilai yang tersedia.

Atribut ini nantinya menyimpan frame gambar webcam terbaru.

Mengapa belum langsung berisi gambar?

Karena gambar baru tersedia setelah thread pekerja membaca frame pertama dari webcam.

---

# 15. Menyiapkan tempat penyimpanan error

### Baris

```python
self._error = None
```

Atribut ini digunakan untuk menyimpan exception jika terjadi kegagalan dalam thread deteksi.

Pada awal program belum ada error, sehingga nilainya `None`.

Jika terjadi error, bagian `except` nantinya menyimpan objek exception ke dalam atribut ini.

Method `update()` dan `get_frame()` akan memeriksa atribut tersebut. Jika ada error, keduanya memunculkan `RuntimeError` dengan error asli sebagai penyebabnya.

---

# 16. Membuat thread pekerja

### Baris

```python
self._worker = threading.Thread(
```

Membuat objek thread baru dan menyimpannya ke atribut `_worker`.

Thread ini akan menjalankan pekerjaan deteksi webcam secara terpisah dari thread utama.

### Baris

```python
target=self._detect_loop,
```

`target` menentukan fungsi yang akan dijalankan oleh thread.

Di sini fungsi yang dipilih adalah:

```python
self._detect_loop
```

Perhatikan bahwa tidak ada tanda kurung `()`.

Mengapa?

- `self._detect_loop` berarti memberikan referensi fungsi.
- `self._detect_loop()` berarti langsung memanggil fungsi tersebut saat baris dieksekusi.

Kita ingin thread yang memanggil fungsi tersebut ketika thread dimulai, bukan menjalankan fungsi di thread utama saat objek thread dibuat.

### Baris

```python
name="gesture-detector",
```

Memberikan nama kepada thread.

Nama ini berguna untuk debugging dan identifikasi thread ketika memeriksa proses program.

Nama thread tidak mengubah cara kerja deteksinya.

### Baris

```python
daemon=True,
```

Menandai thread sebagai daemon thread.

Secara umum, daemon thread tidak membuat proses Python tetap hidup ketika seluruh thread non-daemon sudah selesai.

Namun, daemon bukan pengganti proses shutdown yang benar.

Program tetap sebaiknya menghentikan thread, melepaskan webcam, dan menutup MediaPipe secara teratur.

### Baris

```python
)
```

Menutup pemanggilan `threading.Thread()`.

Pada titik ini objek thread sudah dibuat, tetapi pekerjaannya belum dimulai.

### Baris

```python
self._worker.start()
```

Memulai thread.

Setelah `.start()` dipanggil, Python menjadwalkan thread untuk menjalankan target `_detect_loop()`.

Penting membedakan:

```python
self._worker.start()
```

dengan:

```python
self._worker.run()
```

`start()` memulai thread baru.

`run()` jika dipanggil langsung hanya menjalankan target sebagai pemanggilan biasa pada thread yang sedang berjalan.

---

# 17. Method `detect_fingers()`: membaca status jari

Komentar:

```python
# Membaca status jari
```

Menjelaskan tujuan method berikutnya.

### Baris

```python
def detect_fingers(self, landmarks):
```

Mendefinisikan method untuk menentukan apakah empat jari terangkat atau terlipat.

Parameter:

- `self`: objek `GestureDetector`.
- `landmarks`: daftar landmark untuk satu tangan.

MediaPipe Hand Landmarker umumnya menghasilkan 21 landmark untuk setiap tangan yang terdeteksi.

Setiap landmark memiliki koordinat seperti `x`, `y`, dan `z`.

### Baris

```python
fingers = []
```

Membuat list kosong untuk menyimpan hasil pemeriksaan jari.

Nantinya, setiap jari akan diwakili oleh:

- `1`: dianggap terangkat.
- `0`: dianggap terlipat.

### Baris

```python
finger_tips = [8, 12, 16, 20]
```

Menyimpan indeks landmark ujung empat jari.

| Indeks | Landmark |
|---:|---|
| 8 | Ujung telunjuk |
| 12 | Ujung jari tengah |
| 16 | Ujung jari manis |
| 20 | Ujung kelingking |

Ibu jari belum dimasukkan dalam daftar ini.

### Baris

```python
finger_pips = [6, 10, 14, 18]
```

Menyimpan indeks landmark sendi PIP dari empat jari yang sama.

PIP adalah singkatan dari *Proximal Interphalangeal Joint*, yaitu sendi tengah pada jari.

| Indeks | Landmark |
|---:|---|
| 6 | PIP telunjuk |
| 10 | PIP jari tengah |
| 14 | PIP jari manis |
| 18 | PIP kelingking |

Daftar ini dipasangkan dengan `finger_tips` berdasarkan urutan.

### Baris

```python
for tip, pip in zip(finger_tips, finger_pips):
```

Ini adalah perulangan `for`.

`zip()` memasangkan elemen dari dua list berdasarkan posisi.

Pasangannya menjadi:

```text
(8, 6)
(12, 10)
(16, 14)
(20, 18)
```

Pada setiap putaran:

- `tip` berisi indeks ujung jari.
- `pip` berisi indeks sendi PIP jari tersebut.

Dengan begitu, satu blok pemeriksaan dapat digunakan untuk empat jari tanpa menulis empat blok kode yang hampir sama.

### Baris

```python
if landmarks[tip].y < landmarks[pip].y:
```

Baris ini membandingkan posisi vertikal ujung jari dengan sendi PIP.

Penting memahami koordinat gambar:

- Nilai `y` yang lebih kecil berarti posisi lebih dekat ke bagian atas gambar.
- Nilai `y` yang lebih besar berarti posisi lebih dekat ke bagian bawah gambar.

Maka:

```python
landmarks[tip].y < landmarks[pip].y
```

berarti ujung jari berada lebih tinggi pada gambar daripada sendi PIP.

Dalam asumsi tangan mengarah ke atas, kondisi ini dipakai sebagai tanda jari terangkat.

**Batasan:** cara ini sederhana dan bergantung pada orientasi tangan. Jika tangan miring, menghadap samping, atau kamera melihat sudut berbeda, klasifikasi bisa keliru. Metode berbasis sudut sendi dan orientasi tangan lebih kuat untuk penggunaan yang lebih umum.

### Baris

```python
fingers.append(1)
```

Jika kondisi sebelumnya benar, angka `1` ditambahkan ke akhir list `fingers`.

`append()` adalah method list untuk menambahkan satu elemen.

### Baris

```python
else:
```

Jika ujung jari tidak berada lebih tinggi daripada PIP, jalankan blok `else`.

### Baris

```python
fingers.append(0)
```

Menambahkan angka `0` yang berarti jari dianggap tidak terangkat.

### Baris

```python
return fingers
```

Mengembalikan list hasil pemeriksaan.

Contoh:

```python
[1, 1, 0, 0]
```

Artinya:

- Telunjuk terangkat.
- Jari tengah terangkat.
- Jari manis dianggap terlipat.
- Kelingking dianggap terlipat.

Urutan nilainya selalu mengikuti daftar `finger_tips`: telunjuk, tengah, manis, kelingking.

---

# 18. Method `classify_gesture()`: mengklasifikasikan gesture

Komentar:

```python
# Membaca gesture tangan
```

Menjelaskan bahwa method ini mengubah pola jari menjadi nama gesture.

### Baris

```python
def classify_gesture(self, landmarks):
```

Mendefinisikan method dengan parameter landmark tangan.

### Baris

```python
fingers = self.detect_fingers(landmarks)
```

Memanggil method `detect_fingers()` yang baru saja dibahas.

Hasil pemeriksaan disimpan ke variabel `fingers`.

Contoh:

```python
fingers = [1, 0, 0, 0]
```

### Baris

```python
extended_fingers = sum(fingers)
```

`sum()` adalah fungsi bawaan Python untuk menjumlahkan seluruh elemen angka dalam iterable.

Karena nilai list hanya 0 dan 1, hasil penjumlahan menunjukkan jumlah jari yang dianggap terangkat.

Contoh:

```python
sum([1, 1, 0, 0])  # 2
sum([1, 1, 1, 1])  # 4
sum([0, 0, 0, 0])  # 0
```

### Baris

```python
if fingers == [1, 0, 0, 0]:
```

Memeriksa apakah pola list sama persis dengan `[1, 0, 0, 0]`.

Artinya hanya telunjuk yang dianggap terangkat.

Operator `==` membandingkan kesamaan nilai. Operator ini berbeda dari `=`, yang digunakan untuk memberikan nilai ke variabel.

### Baris

```python
gesture = "ONE"
```

Jika kondisi terpenuhi, variabel `gesture` diisi string `"ONE"`.

String adalah tipe data teks dalam Python.

### Baris

```python
elif extended_fingers >= 4:
```

`elif` berarti *else if*: periksa kondisi alternatif jika kondisi sebelumnya tidak terpenuhi.

Operator `>=` berarti lebih besar dari atau sama dengan.

Karena hanya empat jari yang dihitung, nilai maksimum `extended_fingers` pada implementasi ini adalah 4.

Jika jumlahnya minimal empat, gesture diberi label `OPEN_PALM`.

### Baris

```python
gesture = "OPEN_PALM"
```

Menyimpan label gesture telapak terbuka berdasarkan aturan sederhana program.

Catatan: program hanya memeriksa empat jari. Ibu jari tidak diperiksa, sehingga label ini belum membuktikan bahwa seluruh lima jari benar-benar terbuka.

### Baris

```python
elif extended_fingers == 0:
```

Memeriksa apakah tidak ada satu pun dari empat jari yang dianggap terangkat.

### Baris

```python
gesture = "FIST"
```

Memberikan label `"FIST"` jika jumlah jari terangkat adalah nol.

Karena ibu jari tidak diperiksa, ini lebih tepat dipahami sebagai "keempat jari yang diuji tidak terangkat", bukan verifikasi kepalan tangan secara lengkap.

### Baris

```python
else:
```

Dijalankan jika semua kondisi sebelumnya tidak terpenuhi.

### Baris

```python
gesture = "NEUTRAL"
```

Memberikan label `"NEUTRAL"` untuk pola jari lain yang tidak masuk kategori `ONE`, `OPEN_PALM`, atau `FIST`.

### Baris

```python
return gesture
```

Mengembalikan nama gesture kepada bagian program yang memanggil method ini.

Contoh hasil:

| `fingers` | Jumlah | Hasil |
|---|---:|---|
| `[1, 0, 0, 0]` | 1 | `ONE` |
| `[1, 1, 1, 1]` | 4 | `OPEN_PALM` |
| `[0, 0, 0, 0]` | 0 | `FIST` |
| `[1, 1, 0, 0]` | 2 | `NEUTRAL` |
| `[1, 1, 1, 0]` | 3 | `NEUTRAL` |

Urutan `if` dan `elif` penting. Python berhenti memeriksa rangkaian kondisi setelah menemukan kondisi pertama yang bernilai benar.

---

# 19. Method `get_hand_position()`: mengambil posisi tangan

Komentar:

```python
# Mengambil posisi tangan
```

Menjelaskan fungsi method berikutnya.

### Baris

```python
def get_hand_position(self, landmarks):
```

Mendefinisikan method yang menerima daftar landmark satu tangan.

Tujuannya mengambil satu titik sebagai representasi posisi tangan.

### Baris

```python
palm = landmarks[9]
```

Mengambil landmark dengan indeks 9.

**Koreksi istilah yang penting:** landmark 9 pada model Hand Landmarker standar adalah **MCP jari tengah** (*Middle Finger Metacarpophalangeal joint*), yaitu pangkal jari tengah, bukan titik pusat telapak tangan yang dihitung secara geometris.

Titik ini dapat dipakai sebagai pendekatan posisi tangan karena lokasinya relatif dekat dengan area tengah telapak, tetapi nama variabel `palm` di sini adalah nama pilihan programmer, bukan berarti landmark 9 secara resmi merupakan pusat telapak.

Jika ingin posisi pusat telapak yang lebih representatif, posisi beberapa landmark telapak dapat dirata-ratakan.

### Baris

```python
x = palm.x
```

Mengambil koordinat horizontal dari landmark tersebut.

Nilai `x` MediaPipe biasanya ternormalisasi terhadap lebar gambar:

- mendekati `0.0`: kiri gambar.
- mendekati `0.5`: tengah gambar.
- mendekati `1.0`: kanan gambar.

### Baris

```python
y = palm.y
```

Mengambil koordinat vertikal.

- mendekati `0.0`: atas gambar.
- mendekati `0.5`: tengah gambar.
- mendekati `1.0`: bawah gambar.

### Baris

```python
return x, y
```

Mengembalikan dua nilai sebagai tuple.

Contoh:

```python
(0.42, 0.63)
```

Artinya titik yang digunakan sebagai representasi posisi tangan berada sekitar 42% dari sisi kiri dan 63% dari sisi atas frame.

Karena gambar sebelumnya dibalik secara horizontal, koordinat ini mengikuti frame yang sudah dibalik.

---

# 20. Method `_detect_loop()`: pusat proses deteksi webcam

Method ini adalah bagian utama yang berjalan di thread pekerja.

### Baris

```python
def _detect_loop(self):
```

Mendefinisikan method internal untuk menjalankan loop pembacaan webcam dan deteksi gesture.

Awalan `_` menandakan bahwa method ini dimaksudkan sebagai bagian internal class.

Method ini dipanggil oleh thread yang dibuat pada constructor.

### Baris

```python
timestamp_ms = 0
```

Membuat variabel timestamp awal dengan nilai nol.

MediaPipe dalam mode `VIDEO` memerlukan timestamp milidetik untuk setiap frame yang diproses.

Variabel ini akan diperbarui pada setiap iterasi.

### Baris

```python
try:
```

Memulai blok penanganan exception.

Jika terjadi exception di dalam blok `try`, Python akan mencari blok `except` yang sesuai.

Ini penting karena `_detect_loop()` berjalan di thread terpisah. Error pada thread tersebut perlu disimpan agar thread utama dapat mengetahuinya.

### Baris

```python
while not self._stop_event.is_set():
```

Membuat loop yang terus berjalan selama event berhenti belum diaktifkan.

Pecahannya:

- `while`: mengulang selama kondisi benar.
- `self._stop_event.is_set()`: memeriksa apakah sinyal berhenti sudah diberikan.
- `not`: membalik nilai boolean.

Jadi loop akan berlanjut ketika `_stop_event` masih `False`.

Ketika method `close()` memanggil:

```python
self._stop_event.set()
```

kondisi loop berikutnya menjadi salah dan loop dapat berhenti.

### Baris

```python
success, frame = self.camera.read()
```

Membaca satu frame dari webcam.

Method `.read()` mengembalikan dua nilai:

1. `success`: boolean yang menunjukkan apakah frame berhasil dibaca.
2. `frame`: data gambar yang berhasil dibaca, jika tersedia.

Contoh:

```python
success = True
frame = ...
```

`frame` umumnya berupa array NumPy berisi nilai piksel gambar dalam format warna BGR.

### Baris

```python
if not success:
```

Memeriksa apakah pembacaan frame gagal.

Jika `success` bernilai `False`, program tidak boleh langsung memproses `frame` seolah-olah gambar valid.

### Baris

```python
time.sleep(0.01)
```

Memberikan jeda selama 0,01 detik atau sekitar 10 milidetik.

Tujuannya menghindari loop yang terus berputar sangat cepat ketika kamera gagal memberikan frame.

Tanpa jeda, loop dapat menggunakan CPU secara berlebihan saat terus-menerus menerima kegagalan pembacaan.

### Baris

```python
continue
```

Menghentikan sisa proses pada iterasi saat ini dan kembali ke awal loop `while`.

Jadi jika frame gagal dibaca:

1. Program menunggu sebentar.
2. `continue` dijalankan.
3. Program mencoba membaca frame lagi.

### Baris

```python
frame = cv2.flip(frame, 1)
```

Membalik gambar secara horizontal.

Parameter kedua:

- `1`: flip horizontal.
- `0`: flip vertikal.
- Nilai negatif: flip horizontal dan vertikal.

Flip horizontal sering dipakai pada aplikasi webcam agar gerakan terasa seperti bercermin.

Contohnya, ketika tangan bergerak ke kanan dari sudut pandang pengguna, tampilan preview dapat dibuat bergerak seperti cermin.

Penting: gambar yang dibalik ini juga menjadi gambar yang dikirim ke MediaPipe. Karena itu koordinat hasil deteksi mengikuti gambar yang sudah dibalik.

### Baris

```python
rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
```

Mengubah format urutan kanal warna dari BGR menjadi RGB.

Mengapa perlu?

OpenCV umumnya membaca gambar warna dengan urutan kanal:

```text
Blue, Green, Red
```

Sedangkan gambar yang diberikan ke MediaPipe dengan `ImageFormat.SRGB` harus memiliki urutan:

```text
Red, Green, Blue
```

`cv2.cvtColor()` digunakan untuk mengubah ruang atau urutan warna.

- `frame`: gambar sumber dalam BGR.
- `cv2.COLOR_BGR2RGB`: kode konversi BGR ke RGB.
- `rgb_frame`: hasil gambar dalam RGB.

### Baris

```python
image = mp.Image(
```

Membuat objek gambar MediaPipe dari array gambar yang telah disiapkan.

Objek ini akan diberikan ke model Hand Landmarker.

### Baris

```python
image_format=mp.ImageFormat.SRGB,
```

Memberitahu MediaPipe bahwa gambar menggunakan format SRGB/RGB.

Ini harus sesuai dengan format data yang diberikan.

### Baris

```python
data=rgb_frame,
```

Memberikan array gambar RGB sebagai data untuk objek MediaPipe.

### Baris

```python
)
```

Menutup pembuatan objek `mp.Image`.

Sekarang variabel `image` berisi gambar yang siap diproses oleh MediaPipe.

### Baris

```python
timestamp_ms = max(
```

Menghitung timestamp yang akan digunakan untuk frame saat ini.

`max()` mengembalikan nilai terbesar dari argumen yang diberikan.

### Baris

```python
timestamp_ms + 1,
```

Membuat kandidat timestamp yang setidaknya satu milidetik lebih besar dari timestamp sebelumnya.

Ini membantu memastikan timestamp meningkat.

### Baris

```python
time.monotonic_ns() // 1_000_000,
```

Mengambil waktu dari clock monotonik dalam nanodetik, lalu mengubahnya menjadi satuan milidetik.

Pecahannya:

- `time.monotonic_ns()` menghasilkan nilai waktu monotonik dalam nanodetik.
- `//` adalah operator pembagian bulat (*floor division*).
- `1_000_000` adalah satu juta. Underscore pada angka hanya pemisah agar mudah dibaca.

Karena:

```text
1 milidetik = 1.000.000 nanodetik
```

maka pembagian tersebut mengubah nanodetik menjadi milidetik.

Mengapa memakai `monotonic_ns()`?

Jam monotonik dirancang untuk mengukur waktu yang berlalu dan tidak mundur ketika jam sistem diubah. Itu cocok untuk timestamp urutan frame.

### Baris

```python
)
```

Menutup pemanggilan `max()`.

Dengan rumus ini, timestamp yang dipakai adalah nilai terbesar antara:

- timestamp sebelumnya ditambah satu.
- waktu monotonik saat ini dalam milidetik.

Tujuannya menjaga timestamp agar terus meningkat, sesuai kebutuhan mode `VIDEO`.

### Baris

```python
results = self.hands.detect_for_video(image, timestamp_ms)
```

Ini adalah pemanggilan yang benar-benar menjalankan deteksi pada frame saat ini.

- `self.hands`: objek Hand Landmarker yang dibuat sebelumnya.
- `.detect_for_video(...)`: method untuk memproses gambar dalam mode VIDEO.
- `image`: frame dalam format gambar MediaPipe.
- `timestamp_ms`: timestamp frame dalam milidetik.
- `results`: objek hasil deteksi.

Hasil dapat berisi landmark tangan yang terdeteksi serta informasi tambahan seperti handedness, bergantung pada API dan hasil model.

### Baris

```python
if results.hand_landmarks:
```

Memeriksa apakah hasil deteksi berisi landmark tangan.

`results.hand_landmarks` berupa kumpulan daftar landmark untuk tangan yang terdeteksi.

Dalam Python, list kosong dianggap `False`, sedangkan list yang berisi elemen dianggap `True`.

Karena konfigurasi `num_hands=1`, program meminta paling banyak satu tangan.

### Baris

```python
landmarks = results.hand_landmarks[0]
```

Mengambil daftar landmark tangan pertama.

Indeks list Python dimulai dari nol:

- `[0]`: elemen pertama.
- `[1]`: elemen kedua.

Setiap daftar landmark untuk satu tangan berisi 21 titik pada model Hand Landmarker standar.

### Baris

```python
result = (
```

Mulai membuat tuple hasil yang akan disimpan.

Tuple ini berisi dua informasi: label gesture dan posisi tangan.

### Baris

```python
self.classify_gesture(landmarks),
```

Memanggil method klasifikasi gesture menggunakan landmark tangan.

Hasilnya berupa salah satu string:

- `"ONE"`
- `"OPEN_PALM"`
- `"FIST"`
- `"NEUTRAL"`

### Baris

```python
self.get_hand_position(landmarks),
```

Memanggil method untuk mengambil koordinat posisi representatif tangan.

Hasilnya berupa tuple `(x, y)`.

### Baris

```python
)
```

Menutup tuple hasil.

Contoh struktur `result`:

```python
("OPEN_PALM", (0.42, 0.63))
```

### Baris

```python
else:
```

Dijalankan jika MediaPipe tidak memberikan landmark tangan.

### Baris

```python
result = ("NO_HAND", (0.5, 0.5))
```

Membuat hasil default ketika tidak ada tangan yang terdeteksi.

Strukturnya tetap sama dengan hasil ketika tangan ditemukan:

```python
(nama_gesture, (x, y))
```

Konsistensi struktur ini memudahkan method `update()` dan program animasi membaca hasil tanpa harus menghadapi format tuple yang berbeda.

### Baris

```python
with self._result_lock:
```

Mengambil lock sebelum mengakses data bersama.

Thread deteksi akan memperbarui `_result` dan `_frame`, sedangkan thread lain mungkin sedang membacanya.

Dengan lock, operasi pada bagian kritis ini disinkronkan.

### Baris

```python
self._result = result
```

Menyimpan hasil deteksi terbaru ke atribut `_result`.

Contoh:

```python
self._result = ("ONE", (0.35, 0.48))
```

Hasil ini nantinya dapat diambil oleh method `update()`.

### Baris

```python
self._frame = rgb_frame.copy()
```

Menyimpan salinan frame RGB terbaru ke atribut `_frame`.

Mengapa menggunakan `.copy()`?

Karena `.copy()` membuat salinan array baru, bukan hanya membuat referensi ke array yang sama.

Ini membantu memastikan data frame yang disimpan tidak bergantung pada kemungkinan perubahan terhadap array sumber.

`rgb_frame` disimpan dalam RGB, bukan BGR. Bagian program yang menampilkan frame perlu memperhatikan format ini. Jika menampilkannya menggunakan fungsi OpenCV yang mengharapkan BGR, konversi RGB ke BGR mungkin diperlukan.

### Baris

```python
except Exception as error:
```

Menangkap exception yang terjadi di dalam blok `try`.

- `Exception`: kelas dasar untuk sebagian besar exception yang biasa ditangani aplikasi.
- `as error`: menyimpan objek exception yang tertangkap ke variabel `error`.

Contoh error dapat berasal dari pembacaan kamera atau pemanggilan MediaPipe.

### Baris

```python
with self._result_lock:
```

Mengambil lock sebelum menulis status error agar akses terhadap atribut bersama tetap disinkronkan.

### Baris

```python
self._error = error
```

Menyimpan exception asli ke atribut `_error`.

Thread utama dapat memeriksa atribut ini melalui `update()` atau `get_frame()`.

**Catatan desain:** setelah exception tertangkap, fungsi ini keluar dari blok `try` dan thread pekerja selesai. Kode ini menyimpan error agar dapat dilaporkan ke thread utama, bukan mencoba memulai ulang kamera secara otomatis.

---

# 21. Method `update()`: mengambil hasil deteksi terbaru

Komentar:

```python
# Mengambil hasil deteksi terbaru tanpa menahan loop gambar
```

Maksudnya method ini menyediakan hasil terbaru kepada thread utama tanpa menjalankan proses deteksi webcam lagi.

### Baris

```python
def update(self):
```

Mendefinisikan method publik untuk mengambil hasil deteksi terbaru.

Method ini tidak membaca kamera. Pekerjaan kamera sudah dilakukan oleh `_detect_loop()`.

### Baris

```python
with self._result_lock:
```

Mengambil lock sebelum membaca atribut hasil dan error.

Hal ini menjaga konsistensi pembacaan dengan penulisan yang dilakukan thread pekerja.

### Baris

```python
if self._error is not None:
```

Memeriksa apakah thread pekerja pernah menyimpan exception.

`is not None` berarti nilai atribut bukan `None`.

Jika `_error` masih `None`, berarti belum ada exception yang dilaporkan melalui mekanisme ini.

### Baris

```python
raise RuntimeError("Deteksi gesture gagal.") from self._error
```

Memunculkan `RuntimeError` dengan pesan yang mudah dipahami.

Bagian:

```python
from self._error
```

menghubungkan exception baru dengan exception asli sebagai penyebabnya.

Teknik ini disebut exception chaining.

Dengan begitu, traceback dapat menunjukkan pesan umum sekaligus penyebab awal kegagalan.

### Baris

```python
return self._result
```

Mengembalikan tuple hasil deteksi terbaru.

Contoh:

```python
("OPEN_PALM", (0.42, 0.63))
```

Program utama dapat menggunakannya seperti ini:

```python
gesture, position = detector.update()

print(gesture)
print(position)
```

---

# 22. Method `get_frame()`: mengambil gambar webcam terbaru

### Baris

```python
def get_frame(self):
```

Mendefinisikan method untuk mengambil frame gambar terbaru yang disimpan oleh thread deteksi.

### Baris

```python
with self._result_lock:
```

Mengambil lock agar pembacaan `_frame` dan `_error` tidak bertabrakan dengan penulisan dari thread pekerja.

### Baris

```python
if self._error is not None:
```

Memeriksa apakah terjadi error pada proses deteksi.

### Baris

```python
raise RuntimeError("Deteksi gesture gagal.") from self._error
```

Jika ada error, method tidak mengembalikan frame seolah-olah semuanya berjalan normal.

Sebaliknya, method memunculkan `RuntimeError` dengan exception asli sebagai penyebab.

### Baris

```python
return self._frame.copy() if self._frame is not None else None
```

Ini menggunakan **conditional expression**, yang juga sering disebut operator ternary di Python.

Bentuk umumnya:

```python
nilai_jika_benar if kondisi else nilai_jika_salah
```

Pada kode ini:

- Jika `_frame` bukan `None`, kembalikan salinan frame menggunakan `.copy()`.
- Jika `_frame` masih `None`, kembalikan `None`.

Mengapa perlu memeriksa `None`?

Karena thread pekerja mungkin belum sempat membaca frame pertama ketika `get_frame()` dipanggil.

Mengapa `.copy()`?

Agar pemanggil mendapatkan salinan array dan tidak secara langsung mengubah array internal yang disimpan class.

---

# 23. Method `close()`: menghentikan dan membersihkan sumber daya

Komentar:

```python
# Menutup webcam
```

Method ini bertugas melakukan shutdown pada thread, kamera, dan objek MediaPipe.

### Baris

```python
def close(self):
```

Mendefinisikan method untuk menutup sumber daya yang digunakan `GestureDetector`.

Method ini sebaiknya dipanggil ketika aplikasi selesai atau ketika objek detector tidak lagi diperlukan.

### Baris

```python
self._stop_event.set()
```

Mengaktifkan sinyal berhenti.

Setelah event aktif, kondisi loop berikutnya:

```python
while not self._stop_event.is_set():
```

akan menjadi `False`.

Thread pekerja kemudian dapat keluar dari loop.

### Baris

```python
self._worker.join(timeout=3)
```

Menunggu thread pekerja selesai, dengan batas waktu tiga detik.

`join()` membuat thread pemanggil menunggu thread yang dituju.

Parameter `timeout=3` berarti penantian dibatasi hingga sekitar tiga detik.

Jika thread selesai sebelum batas waktu, `join()` kembali lebih cepat.

Jika belum selesai, program melanjutkan ke baris berikutnya setelah timeout.

### Baris

```python
if self._worker.is_alive():
```

Memeriksa apakah thread pekerja masih berjalan.

- `True`: thread masih aktif.
- `False`: thread sudah selesai.

### Baris

```python
self.camera.release()
```

Jika thread masih aktif setelah penantian pertama, program melepaskan perangkat kamera.

`release()` digunakan untuk menutup sumber video dan melepaskan perangkat yang digunakan OpenCV.

Dalam desain ini, pelepasan kamera pada tahap tersebut dimaksudkan sebagai upaya agar pembacaan kamera yang mungkin sedang tertahan dapat berhenti.

Perilaku tepatnya bergantung pada backend kamera dan sistem operasi.

### Baris

```python
self._worker.join(timeout=2)
```

Menunggu lagi hingga dua detik setelah kamera dilepaskan.

Ini memberi kesempatan kepada thread untuk keluar.

### Baris

```python
if self._worker.is_alive():
```

Memeriksa kembali apakah thread masih hidup setelah upaya penghentian kedua.

### Baris

```python
raise RuntimeError("Thread deteksi gesture tidak berhenti.")
```

Jika thread tetap aktif, program memunculkan error.

Ini lebih baik daripada berpura-pura shutdown berhasil padahal thread masih berjalan.

### Baris

```python
self.camera.release()
```

Melepaskan kamera lagi setelah dipastikan thread pekerja sudah berhenti.

Pemanggilan `release()` kedua biasanya tidak diperlukan jika kamera sudah dilepaskan pada blok sebelumnya, tetapi pelepasan sumber daya yang sudah dilepaskan umumnya aman pada penggunaan OpenCV biasa.

### Baris

```python
self.hands.close()
```

Menutup objek Hand Landmarker MediaPipe.

Ini penting agar sumber daya yang digunakan model dilepaskan ketika detector tidak lagi diperlukan.

---

# 24. Alur kerja keseluruhan dari awal sampai akhir

Berikut urutan proses yang terjadi ketika program menggunakan class ini.

1. Program membuat objek `GestureDetector()`.
2. `__init__()` mencari file model `hand_landmarker.task`.
3. Program membuat konfigurasi Hand Landmarker.
4. Program membuat objek MediaPipe.
5. OpenCV mencoba membuka webcam.
6. Program menyiapkan event, lock, nilai awal, dan thread pekerja.
7. Thread pekerja menjalankan `_detect_loop()`.
8. `_detect_loop()` membaca frame dari webcam.
9. Frame dibalik secara horizontal.
10. Frame dikonversi dari BGR ke RGB.
11. Frame dibungkus menjadi `mp.Image`.
12. Timestamp dibuat dan diberikan kepada MediaPipe.
13. MediaPipe mendeteksi landmark tangan.
14. Jika tangan ditemukan, program mengklasifikasikan gesture dan mengambil posisi.
15. Jika tidak ditemukan, program membuat hasil `NO_HAND`.
16. Hasil dan frame terbaru disimpan dengan bantuan lock.
17. Thread utama membaca hasil melalui `update()` dan gambar melalui `get_frame()`.
18. Ketika aplikasi selesai, `close()` memberi sinyal berhenti, menunggu thread, melepaskan kamera, dan menutup MediaPipe.

## Diagram alur

```mermaid
flowchart TD
    A["Buat GestureDetector"] --> B["Cari file hand_landmarker.task"]
    B --> C["Buat konfigurasi MediaPipe"]
    C --> D["Buat HandLandmarker"]
    D --> E["Buka webcam"]
    E --> F["Siapkan Event, Lock, dan variabel"]
    F --> G["Mulai thread _detect_loop"]
    G --> H["Baca frame webcam"]
    H --> I{"Frame berhasil?"}
    I -- "Tidak" --> J["Jeda 0.01 detik"]
    J --> H
    I -- "Ya" --> K["Flip horizontal"]
    K --> L["Konversi BGR ke RGB"]
    L --> M["Buat mp.Image dan timestamp"]
    M --> N["MediaPipe detect_for_video"]
    N --> O{"Ada landmark tangan?"}
    O -- "Ya" --> P["Klasifikasi gesture dan posisi"]
    O -- "Tidak" --> Q["Buat hasil NO_HAND"]
    P --> R["Simpan hasil dan frame dengan Lock"]
    Q --> R
    R --> S{"Stop event aktif?"}
    S -- "Tidak" --> H
    S -- "Ya" --> T["Thread berhenti"]
    T --> U["Release kamera dan close MediaPipe"]
```

---

# 25. Struktur data yang keluar dari class

Bagian lain dari aplikasi perlu memahami bentuk data yang dikembalikan.

## Hasil `update()`

Contoh:

```python
gesture, position = detector.update()
```

Jika tangan terbuka:

```python
gesture = "OPEN_PALM"
position = (0.42, 0.63)
```

Jika tangan tidak terdeteksi:

```python
gesture = "NO_HAND"
position = (0.5, 0.5)
```

Struktur umumnya:

```python
(
    "NAMA_GESTURE",
    (x, y)
)
```

## Hasil `get_frame()`

Mengembalikan:

- Array gambar RGB jika frame sudah tersedia.
- `None` jika frame pertama belum tersedia.

Frame yang dikembalikan adalah salinan, sehingga pemanggil dapat mengolahnya tanpa langsung mengubah frame internal milik detector.

---

# 26. Contoh penggunaan class

Berikut contoh sederhana bagaimana class ini dapat digunakan dari file program lain.

```python
from gesture import GestureDetector
import time

detector = GestureDetector()

try:
    while True:
        gesture, position = detector.update()
        frame = detector.get_frame()

        print("Gesture:", gesture)
        print("Posisi:", position)

        time.sleep(0.03)

except KeyboardInterrupt:
    print("Program dihentikan.")

finally:
    detector.close()
```

Penjelasan alurnya:

- `GestureDetector()` membuat objek dan memulai thread deteksi.
- `detector.update()` mengambil gesture dan posisi terbaru.
- `detector.get_frame()` mengambil gambar terbaru.
- `KeyboardInterrupt` menangani penghentian melalui keyboard, misalnya `Ctrl+C`.
- `finally` memastikan proses `close()` dipanggil ketika keluar dari blok `try`, termasuk ketika terjadi exception.

Contoh ini hanya memperlihatkan cara memakai detector. Pada aplikasi animasi sebenarnya, loop utama biasanya juga memperbarui dan menggambar partikel, bukan hanya mencetak hasil.

---

# 27. Catatan teknis dan hal yang perlu diperhatikan

Beberapa hal penting dari implementasi ini:

| Bagian | Kondisi saat ini | Catatan |
|---|---|---|
| Jumlah tangan | Maksimal 1 | Sudah sesuai untuk kontrol satu tangan |
| Jumlah jari | 4 jari | Ibu jari belum dihitung |
| Deteksi jari | Membandingkan koordinat `y` | Bergantung pada orientasi tangan |
| Posisi tangan | Landmark 9 | Itu MCP jari tengah, bukan pusat telapak geometris |
| Format frame | RGB setelah konversi | Perhatikan jika ditampilkan melalui OpenCV |
| Thread | Satu worker | Memisahkan proses webcam dari loop utama |
| Sinkronisasi | `threading.Lock()` | Melindungi akses hasil dan frame |
| Error | Disimpan di `_error` | Dilaporkan ketika `update()` atau `get_frame()` dipanggil |
| Shutdown | Event + join + release | Tetap perlu dipanggil melalui `close()` |

### Catatan tambahan tentang ketahanan program

1. **Kegagalan kamera saat runtime:** kode menangani kegagalan pembacaan frame dengan mencoba lagi setelah jeda 10 ms. Jika kamera terus gagal, loop akan terus mencoba sampai stop event aktif.
2. **Error pada worker:** jika exception lain terjadi, worker menyimpan error dan berhenti. Program utama baru menerima laporan ketika memanggil `update()` atau `get_frame()`.
3. **Shutdown:** `close()` harus dipanggil. `daemon=True` bukan alasan untuk melewatkan pembersihan sumber daya.
4. **Pemanggilan `close()` berulang:** kode ini belum memiliki flag khusus untuk menandai bahwa objek sudah ditutup. Untuk aplikasi yang kompleks, membuat proses close yang idempotent dapat membuat lifecycle lebih aman.
5. **Inisialisasi parsial:** jika terjadi kegagalan setelah model dibuat tetapi sebelum semua komponen selesai disiapkan, penanganan cleanup yang lebih menyeluruh dapat dipertimbangkan.
6. **Posisi dan gesture:** koordinat landmark MediaPipe adalah koordinat ternormalisasi pada gambar. Sebelum digunakan untuk menggerakkan partikel di layar, koordinat tersebut biasanya perlu dipetakan ke sistem koordinat layar dan mungkin diberi smoothing.

---

# 28. Ringkasan istilah penting

| Istilah | Arti |
|---|---|
| `import` | Memasukkan modul/library |
| `class` | Membuat cetak biru objek |
| `self` | Referensi ke objek saat ini |
| `__init__()` | Constructor yang dijalankan saat objek dibuat |
| `Path` | Objek untuk mengelola path |
| `__file__` | Lokasi file Python saat ini |
| `is_file()` | Memeriksa apakah path merupakan file |
| `raise` | Memunculkan exception |
| `Event` | Sinyal komunikasi antar-thread |
| `Lock` | Mengatur akses bersama agar tersinkronisasi |
| `Thread` | Pekerja yang berjalan pada alur eksekusi terpisah |
| `target` | Fungsi yang dijalankan oleh thread |
| `daemon` | Menandai thread sebagai daemon |
| `start()` | Memulai thread |
| `join()` | Menunggu thread selesai |
| `is_alive()` | Memeriksa apakah thread masih aktif |
| `VideoCapture()` | Membuka sumber video/kamera |
| `read()` | Membaca frame |
| `flip()` | Membalik gambar |
| `cvtColor()` | Mengubah format/ruang warna |
| `sleep()` | Memberi jeda |
| `monotonic_ns()` | Mengambil waktu monotonik dalam nanodetik |
| `max()` | Mengambil nilai terbesar |
| `zip()` | Memasangkan elemen beberapa iterable |
| `append()` | Menambahkan elemen ke list |
| `sum()` | Menjumlahkan elemen |
| `return` | Mengembalikan hasil fungsi |
| `copy()` | Membuat salinan objek/array |
| `None` | Menandakan belum ada nilai/objek |
| `finally` | Blok yang dijalankan saat keluar dari `try`, baik normal maupun karena exception |
| `release()` | Melepaskan sumber kamera |
| `close()` | Menutup objek MediaPipe |

---

## Kesimpulan

Class `GestureDetector` bukan hanya berfungsi mendeteksi bentuk tangan. Class ini juga mengatur siklus hidup webcam dan model MediaPipe, menjalankan deteksi pada thread terpisah, menyimpan hasil terbaru dengan sinkronisasi, menyediakan hasil untuk program utama, serta membersihkan sumber daya ketika aplikasi selesai.

Empat bagian terpenting yang perlu kamu pahami adalah:

1. **Inisialisasi:** menyiapkan model, kamera, variabel, dan thread.
2. **Pemrosesan frame:** mengambil gambar, mengubah format, lalu mengirimkannya ke MediaPipe.
3. **Pemrosesan gesture:** mengubah landmark menjadi nama gesture dan koordinat.
4. **Pengelolaan thread:** menyimpan hasil, melaporkan error, dan menghentikan proses dengan aman.

Jika empat bagian ini sudah dipahami, kamu sudah memiliki dasar yang kuat untuk menghubungkan gerakan tangan dengan kontrol animasi partikel 3D.
