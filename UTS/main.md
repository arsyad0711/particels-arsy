# Dokumentasi Lengkap `main.py`

## NEXORA Gesture Particle Engine

Dokumen ini menjelaskan kode `main.py` dari baris pertama sampai
terakhir. Fokusnya adalah **apa yang dilakukan setiap baris, arti setiap
sintaks, fungsi setiap variabel, hubungan antar-modul, alur eksekusi,
dan alasan teknis di balik susunan kode**.

> Catatan: dokumentasi ini membahas kode yang diberikan. Implementasi
> internal `GestureDetector`, `ParticleSystem`, dan nilai konstanta di
> `config.py` berada di file lain, sehingga penjelasan tentang ketiganya
> dibatasi pada cara `main.py` menggunakannya.

------------------------------------------------------------------------

# 1. Gambaran umum program

`main.py` merupakan titik masuk aplikasi (*main application*). Tugas
utamanya adalah mengoordinasikan beberapa bagian:

1.  Menginisialisasi Pygame.
2.  Membuat jendela atau layar fullscreen.
3.  Menyiapkan ukuran layar, font, teks informasi, dan pengatur FPS.
4.  Membuat objek sistem partikel.
5.  Mengaktifkan pendeteksi gesture dari webcam.
6.  Membaca event seperti tombol ESC dan penutupan jendela.
7.  Mengambil hasil deteksi tangan.
8.  Mengubah gesture menjadi mode/formasi partikel.
9.  Mengubah posisi tangan menjadi posisi pusat atau *anchor* partikel.
10. Memperbarui dan menggambar partikel.
11. Menampilkan informasi aplikasi serta pratinjau webcam.
12. Membersihkan sumber daya ketika aplikasi berhenti.

Secara sederhana, hubungan modulnya seperti ini:

``` text
                    main.py
                       |
          +------------+------------+
          |            |            |
       config.py    gestur.py    particels.py
          |            |            |
   Konfigurasi     GestureDetector  ParticleSystem
   layar, FPS,     membaca webcam   mengatur dan
   warna, jumlah   dan mengenali    menggambar
   partikel        gesture          partikel
          |            |            |
          +------------+------------+
                       |
                 Tampilan Pygame
```

`main.py` bertindak sebagai pengendali utama. Ia tidak perlu mengetahui
seluruh detail cara MediaPipe mendeteksi jari atau bagaimana setiap
partikel dihitung. Ia cukup menggunakan antarmuka yang disediakan oleh
`GestureDetector` dan `ParticleSystem`.

------------------------------------------------------------------------

# 2. Import modul dan dependensi

## Baris 1

``` python
import pygame
```

-   `import` adalah kata kunci Python untuk memuat modul.
-   `pygame` adalah pustaka Python yang digunakan untuk membuat aplikasi
    multimedia, termasuk jendela, grafis 2D, input keyboard, font,
    waktu, dan event.
-   Setelah diimpor, fitur Pygame dapat dipanggil menggunakan awalan
    `pygame.`.

Contoh yang digunakan dalam file ini:

-   `pygame.init()` untuk menginisialisasi modul Pygame.
-   `pygame.display.set_mode()` untuk membuat layar.
-   `pygame.time.Clock()` untuk mengatur dan menghitung FPS.
-   `pygame.event.get()` untuk membaca event.
-   `pygame.draw.rect()` untuk menggambar bingkai kamera.
-   `pygame.display.flip()` untuk menampilkan hasil gambar ke layar.

Tanpa import ini, nama `pygame` tidak dikenal oleh Python dan
pemanggilannya akan menghasilkan `NameError`.

## Baris 2

``` python
from config import (
```

-   `from` menentukan modul asal.
-   `config` adalah modul lokal proyek, biasanya file `config.py`.
-   `import` menyatakan bahwa beberapa nama tertentu akan diambil dari
    modul tersebut.
-   Tanda `(` membuka daftar nama yang diimpor. Penulisan multi-baris
    membuat daftar lebih mudah dibaca.

Keuntungan mengimpor nama secara langsung adalah kode dapat menulis
`FPS`, bukan `config.FPS`.

## Baris 3

``` python
    SCREEN_WIDTH,
```

Mengimpor konstanta `SCREEN_WIDTH`, yaitu lebar layar yang digunakan
ketika aplikasi berjalan dalam mode jendela.

Nilai sebenarnya ditentukan di `config.py`. Karena itu, angka pastinya
tidak dapat diketahui hanya dari `main.py`.

## Baris 4

``` python
    SCREEN_HEIGHT,
```

Mengimpor konstanta `SCREEN_HEIGHT`, yaitu tinggi layar untuk mode
jendela.

Nilai ini dipakai bersama `SCREEN_WIDTH` ketika memanggil
`pygame.display.set_mode()` pada cabang non-fullscreen.

## Baris 5

``` python
    FPS,
```

Mengimpor target *frames per second* atau jumlah frame per detik.

Nilai ini digunakan oleh `clock.tick(FPS)` untuk membatasi laju loop
utama. Misalnya, jika `FPS` diatur ke 60, program berusaha menjalankan
loop maksimal sekitar 60 kali per detik. Angka aktual dapat lebih rendah
jika pemrosesan terlalu berat.

## Baris 6

``` python
    FULLSCREEN,
```

Mengimpor nilai boolean untuk menentukan mode tampilan.

-   `True`: aplikasi meminta layar fullscreen.
-   `False`: aplikasi membuat jendela dengan ukuran `SCREEN_WIDTH` ×
    `SCREEN_HEIGHT`.

## Baris 7

``` python
    PARTICLE_COUNT,
```

Mengimpor jumlah partikel yang dikonfigurasi di `config.py`.

Di `main.py`, nilai ini digunakan untuk membuat teks informasi jumlah
partikel. Penggunaan sebenarnya untuk menentukan jumlah objek partikel
kemungkinan dilakukan di dalam `ParticleSystem`.

## Baris 8

``` python
    BACKGROUND,
```

Mengimpor warna latar belakang layar. Nilai warna Pygame umumnya berupa
tuple RGB, misalnya `(0, 0, 0)` untuk hitam. Nilai pastinya mengikuti
`config.py`.

## Baris 9

``` python
    WHITE,
```

Mengimpor konstanta warna putih. Di file ini warna tersebut digunakan
untuk teks informasi.

## Baris 10

``` python
    CYAN
```

Mengimpor konstanta warna cyan. Di file ini warna tersebut digunakan
untuk judul, petunjuk ESC, dan garis bingkai pratinjau kamera.

## Baris 11

``` python
)
```

Menutup tanda kurung daftar impor dari `config`.

Setelah baris ini, seluruh nama yang disebutkan di dalam tanda kurung
dapat digunakan di `main.py`.

## Baris 13

``` python
from gestur import GestureDetector
```

Mengimpor kelas `GestureDetector` dari modul lokal `gestur.py`.

-   `gestur` adalah nama modul/file.
-   `GestureDetector` adalah nama kelas.
-   Kelas ini digunakan sebagai antarmuka untuk mengakses pendeteksian
    gesture.

Dari pemakaiannya di bawah, kelas tersebut menyediakan setidaknya tiga
metode:

-   `GestureDetector()` untuk membuat objek pendeteksi.
-   `update()` untuk memperbarui hasil pembacaan gesture.
-   `get_frame()` untuk memperoleh frame kamera.
-   `close()` untuk melepaskan sumber daya pendeteksi/kamera.

Implementasi detailnya tidak berada di file ini.

## Baris 14

``` python
from particels import ParticleSystem
```

Mengimpor kelas `ParticleSystem` dari modul lokal `particels.py`.

Kelas ini bertanggung jawab atas sistem partikel. Berdasarkan pemakaian
di `main.py`, objeknya menyediakan:

-   Konstruktor `ParticleSystem(width, height)`.
-   `set_mode(mode)` untuk memilih mode atau formasi partikel.
-   `update((anchor_x, anchor_y))` untuk memperbarui simulasi partikel.
-   `draw(screen)` untuk menggambar partikel ke layar Pygame.

Perhatikan bahwa nama modul yang dipakai adalah `particels`, bukan
`particles`. Nama import harus sama dengan nama file/modul yang benar di
proyek.

------------------------------------------------------------------------

# 3. Komentar judul program

## Baris 17--19

``` python
# ==========================================
# NEXORA GESTURE PARTICLE ENGINE
# MAIN APPLICATION
# ==========================================
```

Semua baris yang diawali `#` merupakan komentar.

-   Python tidak menjalankan komentar sebagai instruksi.
-   Garis `====` berfungsi sebagai pemisah visual.
-   `NEXORA GESTURE PARTICLE ENGINE` adalah nama proyek.
-   `MAIN APPLICATION` menjelaskan bahwa file ini merupakan aplikasi
    utama.

Komentar membantu manusia memahami struktur file, tetapi tidak
memengaruhi hasil program.

------------------------------------------------------------------------

# 4. Fungsi utama `main()`

## Baris 22

``` python
def main():
```

-   `def` adalah kata kunci untuk mendefinisikan fungsi.
-   `main` adalah nama fungsi.
-   `()` menunjukkan fungsi ini tidak menerima parameter dari pemanggil.
-   `:` menandai awal blok fungsi.
-   Semua kode yang menjorok ke dalam setelah baris ini merupakan isi
    fungsi `main`.

Mengemas program ke dalam fungsi membuat struktur lebih rapi dan
memungkinkan fungsi dipanggil secara eksplisit dari bagian entry point.

Ketika Python baru membaca definisi ini, isi fungsi belum langsung
dijalankan. Isi fungsi dijalankan ketika `main()` dipanggil.

------------------------------------------------------------------------

# 5. Inisialisasi Pygame

## Baris 24

``` python
# Mengaktifkan Pygame
```

Komentar yang menjelaskan bahwa baris berikutnya akan menginisialisasi
Pygame.

## Baris 25

``` python
pygame.init()
```

Meminta Pygame menginisialisasi modul-modul yang diperlukan.

Pygame memiliki beberapa subsistem, seperti display, font, audio, dan
input. `pygame.init()` merupakan cara umum untuk menginisialisasi
modul-modul Pygame yang tersedia.

Hal penting:

-   Baris ini bukan membuat jendela.
-   Jendela dibuat kemudian melalui `pygame.display.set_mode()`.
-   `pygame.quit()` di bagian akhir digunakan untuk menutup subsistem
    Pygame.

------------------------------------------------------------------------

# 6. Membuat layar fullscreen atau windowed

## Baris 27

``` python
# Membuat layar fullscreen
```

Komentar yang menjelaskan tujuan blok berikutnya.

## Baris 28

``` python
if FULLSCREEN:
```

-   `if` adalah percabangan.
-   Python memeriksa nilai `FULLSCREEN`.
-   Jika nilainya bernilai benar (*truthy*), blok di bawah `if`
    dijalankan.
-   Jika `FULLSCREEN` bernilai `False`, Python melompat ke bagian
    `else`.

Karena `FULLSCREEN` merupakan konfigurasi, mode tampilan dapat diubah
dari `config.py` tanpa mengubah logika utama.

## Baris 30--33

``` python
screen = pygame.display.set_mode(
    (0, 0),
    pygame.FULLSCREEN
)
```

Pemanggilan `pygame.display.set_mode()` membuat display surface, yaitu
area gambar utama aplikasi.

Penjelasan setiap bagian:

-   `screen`: variabel yang menyimpan surface layar.
-   `=`: operator penugasan; hasil di sebelah kanan disimpan ke variabel
    di sebelah kiri.
-   `pygame.display`: modul display milik Pygame.
-   `set_mode(...)`: fungsi untuk membuat atau mengatur mode display.
-   `(0, 0)`: ukuran khusus yang meminta ukuran layar fullscreen yang
    tersedia pada sistem.
-   `pygame.FULLSCREEN`: flag yang meminta Pygame menggunakan mode
    fullscreen.
-   Koma setelah `(0, 0)` memisahkan argumen pertama dan kedua.

Hasil `set_mode()` disimpan ke `screen`. Objek `screen` nantinya menjadi
tujuan menggambar latar belakang, partikel, teks, dan preview kamera.

## Baris 35

``` python
else:
```

`else` menyediakan jalur alternatif ketika kondisi `if FULLSCREEN` tidak
terpenuhi.

Pada kode ini, jalur alternatif berarti aplikasi berjalan sebagai
jendela biasa.

## Baris 37--39

``` python
screen = pygame.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT)
)
```

Membuat display surface dengan ukuran yang ditentukan konfigurasi.

-   `SCREEN_WIDTH` menjadi lebar layar.
-   `SCREEN_HEIGHT` menjadi tinggi layar.
-   Kedua nilai dibungkus tuple `( ..., ... )` karena ukuran layar
    diberikan sebagai pasangan lebar dan tinggi.
-   Hasilnya disimpan ke `screen`.

Dengan demikian, kedua jalur (`if` dan `else`) sama-sama menghasilkan
variabel `screen`. Kode setelah percabangan dapat menggunakan `screen`
tanpa perlu memeriksa mode layar lagi.

------------------------------------------------------------------------

# 7. Mengambil ukuran layar dan menghitung area preview kamera

## Baris 41

``` python
# Mengambil ukuran layar sebenarnya
```

Komentar untuk blok pengukuran layar.

## Baris 42

``` python
width, height = screen.get_size()
```

Meminta ukuran aktual surface `screen`.

-   `screen.get_size()` mengembalikan pasangan `(lebar, tinggi)`.
-   `width, height = ...` adalah *multiple assignment* atau *unpacking*.
-   Nilai pertama disimpan ke `width`.
-   Nilai kedua disimpan ke `height`.

Mengambil ukuran aktual penting karena pada mode fullscreen ukuran layar
dapat berbeda dari konfigurasi windowed.

Contoh konseptual: jika ukuran layar aktual adalah `(1920, 1080)`, maka
`width` berisi `1920` dan `height` berisi `1080`.

## Baris 43

``` python
camera_preview_width = min(280, width // 3)
```

Menghitung lebar preview kamera.

-   `min(a, b)` mengembalikan nilai terkecil dari dua nilai.
-   `280` adalah batas maksimum lebar preview.
-   `width // 3` membagi lebar layar dengan 3 menggunakan pembagian
    bulat (*floor division*).
-   `//` menghasilkan bilangan bulat dengan membuang bagian desimal.

Tujuannya agar preview kamera tidak lebih lebar dari 280 piksel dan juga
tidak mengambil lebih dari sekitar sepertiga lebar layar.

Contoh: jika `width = 1920`, maka `width // 3 = 640`, sehingga
`min(280, 640)` menghasilkan `280`.

Jika layar sangat sempit, hasilnya dapat lebih kecil dari 280.

## Baris 44

``` python
camera_preview_height = camera_preview_width * 3 // 4
```

Menghitung tinggi preview berdasarkan lebar.

Urutan operasi:

1.  `camera_preview_width * 3` mengalikan lebar dengan 3.
2.  `// 4` membagi hasilnya dengan 4 menggunakan pembagian bulat.

Rasio tinggi terhadap lebar menjadi sekitar `3:4`, atau rasio
lebar:tinggi `4:3`.

Ini cocok untuk tampilan kamera dengan rasio 4:3.

## Baris 45

``` python
camera_preview_rect = pygame.Rect(
```

Membuat objek persegi panjang Pygame dan menyimpannya ke
`camera_preview_rect`.

`pygame.Rect` menyimpan posisi dan ukuran suatu persegi panjang dalam
koordinat layar. Objek ini digunakan untuk menentukan lokasi bingkai
preview kamera.

## Baris 46

``` python
width - camera_preview_width - 24,
```

Argumen pertama `pygame.Rect`, yaitu koordinat horizontal `x` dari sudut
kiri atas.

Rumusnya:

`lebar layar - lebar preview - margin kanan`

Angka `24` merupakan jarak dari sisi kanan layar.

Dengan rumus ini, preview ditempatkan dekat sudut kanan bawah.

## Baris 47

``` python
height - camera_preview_height - 24,
```

Argumen kedua adalah koordinat vertikal `y`.

Rumusnya:

`tinggi layar - tinggi preview - margin bawah`

Angka `24` menjadi jarak dari sisi bawah layar.

## Baris 48

``` python
camera_preview_width,
```

Argumen ketiga adalah lebar persegi panjang preview.

## Baris 49

``` python
camera_preview_height,
```

Argumen keempat adalah tinggi persegi panjang preview.

## Baris 50

``` python
)
```

Menutup pemanggilan `pygame.Rect()`.

Secara keseluruhan, `camera_preview_rect` berisi posisi dan ukuran kotak
preview kamera di kanan bawah layar.

Urutan argumen `pygame.Rect(x, y, width, height)` penting: dua nilai
pertama adalah posisi, dua nilai berikutnya adalah ukuran.

------------------------------------------------------------------------

# 8. Mengatur judul jendela

## Baris 52

``` python
# Mengatur judul aplikasi
```

Komentar untuk pengaturan judul.

## Baris 53--55

``` python
pygame.display.set_caption(
    "NEXORA - Gesture Particle Engine"
)
```

Mengatur teks judul jendela aplikasi.

-   `pygame.display.set_caption()` merupakan fungsi Pygame untuk
    mengubah caption/judul display.
-   String di dalam tanda kutip adalah teks yang ditampilkan pada title
    bar ketika aplikasi berjalan dalam mode jendela.
-   Pada beberapa sistem atau mode fullscreen, title bar mungkin tidak
    terlihat.

------------------------------------------------------------------------

# 9. Membuat pengatur waktu/FPS

## Baris 57

``` python
# Mengatur FPS
```

Komentar untuk bagian pengaturan FPS.

## Baris 58

``` python
clock = pygame.time.Clock()
```

Membuat objek clock Pygame.

Objek ini digunakan untuk:

-   Membatasi kecepatan loop melalui `clock.tick(FPS)`.
-   Mengukur perkiraan FPS aktual melalui `clock.get_fps()`.

Nama variabel `clock` hanya nama yang dipilih programmer. Nama tersebut
dapat berbeda, tetapi objeknya tetap harus digunakan secara konsisten.

------------------------------------------------------------------------

# 10. Membuat font dan teks antarmuka

## Baris 60

``` python
# Membuat font
```

Komentar bahwa bagian berikut menyiapkan font.

## Baris 61

``` python
font = pygame.font.SysFont("Arial", 22)
```

Membuat objek font sistem.

-   `pygame.font.SysFont()` mencari dan membuat font berdasarkan nama
    font sistem.
-   `"Arial"` adalah nama keluarga font yang diminta.
-   `22` adalah ukuran font.
-   Hasilnya disimpan di variabel `font`.

Font ini digunakan untuk teks judul utama.

Jika font Arial tidak tersedia, perilaku fallback bergantung pada sistem
dan Pygame.

## Baris 62

``` python
small_font = pygame.font.SysFont("Arial", 16)
```

Membuat font kedua dengan ukuran 16.

Font ini lebih kecil daripada font judul dan digunakan untuk status
gesture, jumlah partikel, FPS, serta petunjuk kontrol.

## Baris 63

``` python
title = font.render(
```

Memulai proses pembuatan surface teks untuk judul.

`font.render()` mengubah string menjadi surface grafis yang dapat
digambar ke layar.

Hasilnya disimpan di variabel `title`.

## Baris 64

``` python
"Muhammad Arsyad Ridho | 3275170711 | Gesture Particle Engine",
```

String yang akan ditampilkan sebagai judul informasi.

Karakter `|` di sini hanyalah karakter pemisah visual dalam teks, bukan
operator Python, karena berada di dalam string.

## Baris 65

``` python
True,
```

Argumen kedua untuk `font.render()`, yaitu pengaturan antialiasing.

`True` meminta teks dirender dengan tepi yang lebih halus. Ini dapat
membuat teks terlihat lebih baik, walaupun proses rendering dapat
sedikit lebih berat dibandingkan tanpa antialiasing.

## Baris 66

``` python
CYAN
```

Argumen warna teks. Nilainya berasal dari konstanta `CYAN` di
`config.py`.

## Baris 67

``` python
)
```

Menutup pemanggilan `font.render()`.

Kini `title` menyimpan surface teks yang siap ditampilkan menggunakan
`screen.blit()`.

## Baris 68

``` python
particle_info = small_font.render(
```

Membuat surface teks untuk informasi jumlah partikel menggunakan font
kecil.

## Baris 69

``` python
f"PARTICLES: {PARTICLE_COUNT}",
```

Membuat *formatted string literal* atau *f-string*.

-   Huruf `f` sebelum tanda kutip mengaktifkan interpolasi ekspresi.
-   `{PARTICLE_COUNT}` diganti dengan nilai variabel `PARTICLE_COUNT`.
-   Teks akhirnya berbentuk seperti `PARTICLES: 500`, bergantung
    konfigurasi.

F-string memudahkan penggabungan teks dan nilai variabel tanpa harus
menggunakan penggabungan string manual.

## Baris 70

``` python
True,
```

Mengaktifkan antialiasing untuk teks jumlah partikel.

## Baris 71

``` python
WHITE
```

Menentukan warna teks jumlah partikel menjadi putih.

## Baris 72

``` python
)
```

Menutup pemanggilan `small_font.render()`.

## Baris 73

``` python
controls = small_font.render(
```

Membuat surface teks untuk petunjuk kontrol.

## Baris 74

``` python
"ESC: EXIT",
```

Teks yang memberi tahu pengguna bahwa tombol ESC digunakan untuk keluar.

## Baris 75

``` python
True,
```

Mengaktifkan antialiasing teks.

## Baris 76

``` python
CYAN
```

Mengatur warna teks petunjuk menjadi cyan.

## Baris 77

``` python
)
```

Menutup pembuatan surface petunjuk kontrol.

## Baris 78

``` python
status_text = "GESTURE: NO_HAND"
```

Menyimpan teks status awal ke variabel `status_text`.

`NO_HAND` berarti belum ada tangan yang terdeteksi, atau itulah status
awal yang dipakai aplikasi sebelum pembacaan gesture pertama diperbarui.

Variabel ini menyimpan string biasa, bukan surface teks.

## Baris 79

``` python
status = small_font.render(status_text, True, WHITE)
```

Mengubah `status_text` menjadi surface teks.

Argumen:

1.  `status_text`: string yang akan dirender.
2.  `True`: antialiasing aktif.
3.  `WHITE`: warna teks putih.

Mengapa ada `status_text` dan `status`?

-   `status_text` menyimpan isi teks.
-   `status` menyimpan hasil render berupa surface Pygame.

Pemisahan ini memungkinkan program membandingkan teks baru dengan teks
lama dan hanya merender ulang ketika isinya berubah.

## Baris 80

``` python
fps_info = small_font.render("FPS: 0", True, WHITE)
```

Membuat teks FPS awal.

Sebelum pengukuran FPS diperbarui, layar menampilkan `FPS: 0`.

Hasil `render()` disimpan di `fps_info`, yang nantinya digambar ke
layar.

## Baris 81

``` python
last_fps_update = 0
```

Menyimpan waktu terakhir teks FPS diperbarui.

Nilai awal `0` digunakan agar pembaruan pertama dapat dilakukan setelah
kondisi waktu terpenuhi.

Variabel ini akan dibandingkan dengan waktu berjalan yang didapat dari
`pygame.time.get_ticks()`.

------------------------------------------------------------------------

# 11. Membuat objek sistem partikel dan pendeteksi gesture

## Baris 83

``` python
# Membuat sistem partikel
```

Komentar yang menjelaskan pembuatan sistem partikel.

## Baris 84

``` python
particles = ParticleSystem(width, height)
```

Membuat objek dari kelas `ParticleSystem`.

-   `ParticleSystem` adalah kelas yang diimpor dari `particels.py`.
-   `width` dan `height` dikirim sebagai argumen konstruktor.
-   Objek yang dihasilkan disimpan ke variabel `particles`.

Mengapa ukuran layar dikirim?

Sistem partikel perlu mengetahui batas atau dimensi area tempat partikel
bergerak dan digambar. Detail penggunaannya bergantung pada implementasi
`ParticleSystem`.

## Baris 85

``` python
detector = None
```

Membuat variabel `detector` dengan nilai awal `None`.

`None` adalah nilai khusus Python yang menyatakan belum ada objek atau
belum ada nilai.

Variabel ini nantinya akan diisi objek `GestureDetector`.

Mengapa tidak langsung membuat objek di sini? Karena pembuatan detector
dilakukan di dalam blok `try`. Dengan nilai awal `None`, bagian
pembersihan di `finally` dapat memeriksa apakah objek berhasil dibuat
sebelum memanggil `close()`.

## Baris 87

``` python
# Status aplikasi
```

Komentar untuk variabel status aplikasi.

## Baris 88

``` python
running = True
```

Membuat variabel kontrol loop utama.

-   `True` berarti aplikasi berjalan.
-   Ketika pengguna menutup jendela atau menekan ESC, variabel ini
    diubah menjadi `False`.
-   Kondisi ini dipakai oleh `while running`.

## Baris 90

``` python
# Posisi pusat partikel
```

Komentar yang menjelaskan variabel posisi pusat atau anchor partikel.

## Baris 91

``` python
anchor_x = 0
```

Menetapkan posisi anchor horizontal awal ke nol.

Nilai ini nantinya bergerak secara bertahap mengikuti posisi tangan yang
terdeteksi.

## Baris 92

``` python
anchor_y = 0
```

Menetapkan posisi anchor vertikal awal ke nol.

Kedua variabel anchor ini merupakan koordinat relatif yang dikirim ke
sistem partikel, bukan koordinat piksel layar secara langsung. Cara
pemetaan ke posisi visual ditentukan oleh `ParticleSystem`.

## Baris 94

``` python
# Gesture awal
```

Komentar untuk status gesture awal.

## Baris 95

``` python
current_gesture = "NO_HAND"
```

Menyimpan gesture awal dalam bentuk string.

Nilai awal `"NO_HAND"` menunjukkan belum ada tangan yang terdeteksi.
Nilai ini kemudian diperbarui dari hasil `detector.update()`.

------------------------------------------------------------------------

# 12. Blok `try`: mengaktifkan kamera dan menjalankan aplikasi

## Baris 97

``` python
try:
```

Memulai blok penanganan alur yang membutuhkan pembersihan sumber daya.

Kode yang berada di dalam `try` akan dijalankan. Jika terjadi error,
Python akan tetap menjalankan blok `finally` yang terkait sebelum keluar
atau meneruskan error.

Dalam program ini, `try/finally` penting karena aplikasi menggunakan
kamera dan Pygame. Sumber daya tersebut sebaiknya dilepaskan meskipun
aplikasi berhenti karena error.

## Baris 98

``` python
detector = GestureDetector()
```

Membuat objek pendeteksi gesture.

-   `GestureDetector` adalah kelas.
-   `()` menjalankan konstruktor kelas.
-   Objek hasilnya disimpan ke `detector`.

Pada tahap inilah implementasi `gestur.py` kemungkinan menyiapkan
kamera, model MediaPipe, dan variabel internal lainnya. Detail tepatnya
harus dilihat di file `gestur.py`.

Jika konstruktor gagal, misalnya kamera tidak tersedia atau model tidak
ditemukan, eksekusi akan menuju blok `finally`.

## Baris 100

``` python
print("================================")
```

Menampilkan garis pemisah ke terminal.

`print()` digunakan untuk mengeluarkan teks ke terminal, bukan ke
jendela Pygame.

## Baris 101

``` python
print("Webcam berhasil diaktifkan.")
```

Menampilkan pesan bahwa proses pembuatan detector telah berhasil
melewati baris sebelumnya.

Catatan: pesan ini mengasumsikan konstruktor `GestureDetector()`
berhasil. Apakah kamera benar-benar menghasilkan frame valid tetap
bergantung pada implementasi detector.

## Baris 102

``` python
print("Tampilkan tangan di depan kamera.")
```

Memberi instruksi kepada pengguna melalui terminal agar menampilkan
tangan ke webcam.

## Baris 103

``` python
print("Tekan ESC untuk keluar.")
```

Memberi tahu pengguna cara menghentikan aplikasi.

------------------------------------------------------------------------

# 13. Loop utama aplikasi

## Baris 105

``` python
while running:
```

Memulai loop utama.

-   `while` menjalankan blok kode selama kondisi bernilai `True`.
-   `running` adalah variabel boolean yang dibuat sebelumnya.
-   Ketika `running` berubah menjadi `False`, loop berhenti.

Loop ini merupakan pusat aplikasi real-time. Selama loop berjalan,
program membaca input, memperbarui gesture, menghitung animasi,
menggambar layar, lalu menampilkan frame baru.

Urutan pekerjaan dalam satu iterasi loop sangat penting karena
menentukan bagaimana input diterapkan pada gambar yang ditampilkan.

## Baris 107

``` python
# Mengatur kecepatan animasi
```

Komentar untuk pengaturan laju loop.

## Baris 108

``` python
clock.tick(FPS)
```

Mengatur batas kecepatan loop dan membantu Pygame mengukur FPS.

-   `clock` adalah objek `pygame.time.Clock`.
-   `tick(FPS)` menunggu seperlunya agar loop tidak melampaui target
    FPS.
-   Nilai `FPS` berasal dari konfigurasi.
-   Fungsi ini mengembalikan waktu yang berlalu sejak pemanggilan
    sebelumnya dalam milidetik, tetapi pada kode ini nilai kembaliannya
    tidak disimpan.

Perlu dibedakan:

-   Target FPS adalah batas/target yang diminta.
-   FPS aktual adalah kecepatan yang benar-benar tercapai.
-   Jika proses deteksi gesture atau gambar partikel berat, FPS aktual
    dapat lebih rendah.

------------------------------------------------------------------------

# 14. Membaca event keyboard dan jendela

## Baris 110

``` python
# Membaca event keyboard
```

Komentar untuk pembacaan event.

## Baris 111

``` python
for event in pygame.event.get():
```

Mengambil semua event yang sedang menunggu dari antrean event Pygame.

-   `pygame.event.get()` mengembalikan kumpulan event.
-   `for` melakukan iterasi satu per satu.
-   `event` adalah variabel sementara yang mewakili event saat ini.

Event dapat berupa penutupan jendela, penekanan tombol, pelepasan
tombol, dan berbagai input lain.

Membaca antrean event setiap frame penting agar jendela tetap responsif.

## Baris 113

``` python
if event.type == pygame.QUIT:
```

Memeriksa apakah event saat ini merupakan event penutupan jendela.

-   `event.type` menyatakan jenis event.
-   `pygame.QUIT` adalah konstanta event untuk permintaan keluar/menutup
    jendela.
-   `==` adalah operator perbandingan kesamaan.
-   Jika sama, blok di bawahnya dijalankan.

## Baris 115

``` python
running = False
```

Mengubah status loop menjadi `False`.

Loop `while running` akan berhenti ketika kondisi diperiksa kembali.
Baris ini tidak langsung mematikan Python pada saat itu juga; ia memberi
sinyal agar loop utama dihentikan.

## Baris 117

``` python
elif event.type == pygame.KEYDOWN:
```

`elif` berarti *else if*, yaitu memeriksa kondisi alternatif jika
kondisi `if` sebelumnya tidak terpenuhi.

`pygame.KEYDOWN` merupakan jenis event ketika sebuah tombol keyboard
ditekan.

## Baris 119

``` python
if event.key == pygame.K_ESCAPE:
```

Memeriksa tombol yang ditekan.

-   `event.key` berisi kode tombol.
-   `pygame.K_ESCAPE` adalah konstanta untuk tombol ESC.
-   Jika tombol yang ditekan adalah ESC, blok berikutnya dijalankan.

## Baris 121

``` python
running = False
```

Menghentikan loop utama pada iterasi berikutnya dengan mengubah variabel
kontrol menjadi `False`.

Dengan demikian, aplikasi dapat ditutup melalui tombol close jendela
maupun tombol ESC.

------------------------------------------------------------------------

# 15. Memperbarui deteksi gesture dan mengambil frame kamera

## Baris 123

``` python
# Membaca gesture dari webcam
```

Komentar untuk pembacaan hasil deteksi tangan.

## Baris 124

``` python
gesture, hand_position = detector.update()
```

Memanggil metode `update()` milik objek `detector`.

Berdasarkan cara hasilnya digunakan, metode ini mengembalikan dua nilai:

1.  `gesture`: label gesture dalam bentuk string, misalnya `"FIST"`,
    `"ONE"`, `"OPEN_PALM"`, atau `"NO_HAND"`.
2.  `hand_position`: posisi tangan yang dapat diakses melalui indeks
    `[0]` dan `[1]`, jika tangan terdeteksi.

Python melakukan *unpacking* terhadap dua nilai yang dikembalikan fungsi
dan menyimpannya ke dua variabel.

Contoh konseptual:

``` python
return "OPEN_PALM", (0.6, 0.4)
```

Maka:

-   `gesture` berisi `"OPEN_PALM"`.
-   `hand_position` berisi `(0.6, 0.4)`.

Format dan rentang koordinat sebenarnya harus dikonfirmasi di
`gestur.py`.

## Baris 125

``` python
camera_frame = detector.get_frame()
```

Meminta frame kamera terbaru dari detector dan menyimpannya ke
`camera_frame`.

Frame kemungkinan berupa array gambar, misalnya array NumPy dengan
susunan warna RGB. Hal itu terlihat dari penggunaan `.shape` dan
`.tobytes()` pada bagian preview.

Jika tidak ada frame yang tersedia, kode di bawah mengantisipasinya
dengan memeriksa apakah `camera_frame` bernilai `None`.

------------------------------------------------------------------------

# 16. Memperbarui teks status gesture

## Baris 127

``` python
current_gesture = gesture
```

Menyalin label gesture terbaru ke variabel `current_gesture`.

Variabel ini menjadi penyimpan status gesture terakhir yang diterima
dari detector.

## Baris 128

``` python
new_status_text = f"GESTURE: {current_gesture}"
```

Membuat teks status baru menggunakan f-string.

Jika `current_gesture` bernilai `"FIST"`, hasilnya menjadi:

``` text
GESTURE: FIST
```

## Baris 129

``` python
if new_status_text != status_text:
```

Memeriksa apakah teks baru berbeda dari teks yang saat ini disimpan.

-   `!=` berarti tidak sama dengan.
-   Jika teks berubah, surface teks perlu dibuat ulang.
-   Jika tidak berubah, rendering ulang tidak diperlukan.

Ini merupakan optimasi sederhana agar `font.render()` tidak dipanggil
tanpa kebutuhan pada setiap frame.

## Baris 130

``` python
status_text = new_status_text
```

Memperbarui nilai teks status yang disimpan.

## Baris 131

``` python
status = small_font.render(status_text, True, WHITE)
```

Merender ulang teks status menjadi surface Pygame.

Karena isi teks berubah, surface lama diganti dengan surface yang berisi
status terbaru.

------------------------------------------------------------------------

# 17. Memperbarui informasi FPS secara berkala

## Baris 133

``` python
now = pygame.time.get_ticks()
```

Mengambil jumlah milidetik sejak Pygame diinisialisasi.

Nilai disimpan ke `now`.

Nama `now` berarti waktu saat ini dalam konteks timer Pygame, bukan
tanggal atau jam sistem.

## Baris 134

``` python
if now - last_fps_update >= 250:
```

Memeriksa apakah sudah berlalu minimal 250 milidetik sejak pembaruan FPS
sebelumnya.

-   `now - last_fps_update` menghitung selisih waktu.
-   `>=` berarti lebih besar dari atau sama dengan.
-   `250` milidetik setara dengan seperempat detik.

Jadi teks FPS diperbarui kira-kira empat kali per detik, bukan pada
setiap frame.

## Baris 135

``` python
fps_info = small_font.render(
```

Memulai pembuatan ulang surface teks FPS.

## Baris 136

``` python
f"FPS: {int(clock.get_fps())}",
```

Membuat teks FPS berdasarkan pengukuran Pygame.

-   `clock.get_fps()` mengembalikan perkiraan FPS aktual dari clock.
-   `int(...)` mengubah hasilnya menjadi bilangan bulat.
-   `f"FPS: {...}"` memasukkan angka tersebut ke dalam teks.

Contoh hasil: `FPS: 59`.

## Baris 137

``` python
True,
```

Mengaktifkan antialiasing.

## Baris 138

``` python
WHITE
```

Mengatur warna teks FPS menjadi putih.

## Baris 139

``` python
)
```

Menutup pemanggilan `render()`.

## Baris 140

``` python
last_fps_update = now
```

Mencatat waktu pembaruan terakhir.

Pada pemeriksaan berikutnya, nilai ini menjadi acuan untuk menghitung
apakah 250 milidetik telah berlalu.

------------------------------------------------------------------------

# 18. Mengubah label gesture menjadi mode partikel

## Baris 142

``` python
# Menentukan mode partikel
```

Komentar untuk pemilihan mode partikel.

## Baris 143

``` python
if gesture == "FIST":
```

Memeriksa apakah gesture yang diterima adalah `"FIST"`.

`FIST` biasanya merupakan label untuk tangan mengepal, tetapi makna dan
cara pengenalannya ditentukan oleh model/implementasi `GestureDetector`.

## Baris 145

``` python
mode = "FIST"
```

Jika gesture adalah `FIST`, mode partikel diatur menjadi `"FIST"`.

## Baris 147

``` python
elif gesture == "ONE":
```

Jika bukan `FIST`, periksa apakah gesture bernilai `"ONE"`.

## Baris 149

``` python
mode = "HEART"
```

Jika gesture adalah `ONE`, sistem partikel diminta menggunakan mode
`"HEART"`.

Artinya, label input gesture `"ONE"` dipetakan ke nama mode visual
`"HEART"`. Nama label gesture dan nama mode partikel memang tidak harus
sama.

## Baris 151

``` python
elif gesture == "OPEN_PALM":
```

Jika dua kondisi sebelumnya tidak terpenuhi, periksa apakah gesture
adalah `"OPEN_PALM"`.

## Baris 153

``` python
mode = "OPEN_PALM"
```

Jika telapak tangan terbuka terdeteksi, mode partikel menjadi
`"OPEN_PALM"`.

## Baris 155

``` python
else:
```

Menangani semua gesture selain tiga kondisi sebelumnya, termasuk
kemungkinan `"NO_HAND"` atau label lain yang tidak dikenali oleh
percabangan ini.

## Baris 157

``` python
mode = "IDLE"
```

Menentukan mode default atau mode diam.

Dengan demikian, pemetaan yang dilakukan `main.py` adalah:

  Hasil detector     Mode partikel
  ------------------ ---------------
  `FIST`             `FIST`
  `ONE`              `HEART`
  `OPEN_PALM`        `OPEN_PALM`
  Selain ketiganya   `IDLE`

Penting: tabel ini menjelaskan pemetaan di `main.py`, bukan bentuk
visual masing-masing mode. Bentuk visualnya ditentukan di
`particels.py`.

## Baris 159

``` python
# Mengubah formasi partikel
```

Komentar bahwa mode yang sudah dipilih akan dikirim ke sistem partikel.

## Baris 160

``` python
particles.set_mode(mode)
```

Memanggil metode `set_mode()` milik objek `particles`.

-   `particles` adalah objek `ParticleSystem`.
-   `set_mode` adalah metode untuk mengganti mode/formasi.
-   `mode` adalah string yang dipilih pada percabangan sebelumnya.

Pemanggilan ini dilakukan pada setiap iterasi loop. Apakah `set_mode()`
hanya mengganti nilai mode atau juga membangun ulang formasi bergantung
pada implementasinya di `particels.py`.

------------------------------------------------------------------------

# 19. Mengubah koordinat tangan menjadi target anchor partikel

## Baris 162

``` python
# Mengubah posisi tangan menjadi koordinat 3D
```

Komentar asli kode menyebut koordinat 3D. Namun, operasi yang terlihat
di bawah hanya mengolah dua komponen, yaitu `x` dan `y`. Tidak ada
koordinat `z` yang dihitung di bagian ini.

Istilah yang lebih tepat untuk dua nilai tersebut adalah koordinat 2D
relatif/offset anchor partikel.

## Baris 163

``` python
if gesture != "NO_HAND":
```

Memeriksa apakah detector melaporkan bahwa tangan tersedia.

-   `!=` berarti tidak sama dengan.
-   Jika gesture bukan `"NO_HAND"`, program menganggap `hand_position`
    dapat digunakan.
-   Jika gesture `"NO_HAND"`, program menggunakan titik target default.

Keamanan asumsi ini bergantung pada kontrak `detector.update()`: ketika
gesture bukan `NO_HAND`, `hand_position` harus berisi koordinat yang
valid.

## Baris 165

``` python
target_x = (hand_position[0] - 0.5) * 360
```

Menghitung target posisi horizontal dari koordinat tangan.

Pecahannya:

-   `hand_position[0]`: mengambil elemen pertama dari posisi tangan,
    diasumsikan sebagai koordinat horizontal ternormalisasi.
-   `- 0.5`: menggeser titik tengah rentang 0 sampai 1 menjadi nol.
-   `* 360`: memperbesar rentang offset.

Jika koordinat horizontal berada di rentang 0 sampai 1:

    Posisi input           Perhitungan   Target
  -------------- --------------------- --------
             0.0   `(0.0 - 0.5) * 360`     -180
             0.5   `(0.5 - 0.5) * 360`        0
             1.0   `(1.0 - 0.5) * 360`      180

Jadi titik tengah kamera menghasilkan offset horizontal nol, sedangkan
sisi kiri dan kanan menghasilkan offset negatif dan positif.

Angka `360` merupakan faktor skala yang dipilih programmer. Nilai ini
bukan satuan fisik dan bukan bukti bahwa koordinat tersebut adalah
koordinat 3D.

## Baris 167

``` python
target_y = (0.5 - hand_position[1]) * 260
```

Menghitung target posisi vertikal.

Pecahannya:

-   `hand_position[1]`: mengambil komponen kedua, diasumsikan koordinat
    vertikal ternormalisasi.
-   `0.5 - ...`: membalik arah sumbu vertikal sekaligus menjadikan titik
    tengah bernilai nol.
-   `* 260`: mengatur skala offset vertikal.

Contoh:

    Posisi input vertikal           Perhitungan   Target
  ----------------------- --------------------- --------
                      0.0   `(0.5 - 0.0) * 260`      130
                      0.5   `(0.5 - 0.5) * 260`        0
                      1.0   `(0.5 - 1.0) * 260`     -130

Pengurangan dibalik karena pada banyak sistem koordinat gambar, nilai
`y` bertambah ke arah bawah. Rumus ini membuat arah gerak anchor
mengikuti orientasi yang diinginkan oleh pembuat program.

## Baris 169

``` python
else:
```

Jalur yang dijalankan ketika gesture adalah `"NO_HAND"`.

## Baris 171

``` python
target_x = 0
```

Mengatur target horizontal ke titik tengah/default.

## Baris 172

``` python
target_y = 0
```

Mengatur target vertikal ke titik tengah/default.

Ketika tangan tidak terdeteksi, target anchor diarahkan kembali ke
`(0, 0)`.

------------------------------------------------------------------------

# 20. Menghaluskan pergerakan anchor

## Baris 174

``` python
# Membuat gerakan lebih halus
```

Komentar untuk proses smoothing.

## Baris 175

``` python
anchor_x += (target_x - anchor_x) * 0.12
```

Memperbarui posisi horizontal anchor secara bertahap.

Ini merupakan bentuk *linear interpolation* sederhana atau *exponential
smoothing* diskret.

Pecahannya:

1.  `target_x - anchor_x` menghitung jarak antara posisi sekarang dan
    target.
2.  `* 0.12` mengambil 12% dari selisih tersebut.
3.  `anchor_x += ...` menambahkan perubahan itu ke posisi sekarang.

Operator `+=` setara dengan:

``` python
anchor_x = anchor_x + (target_x - anchor_x) * 0.12
```

Contoh: jika `anchor_x = 0` dan `target_x = 100`, perubahan pertama
adalah `12`, sehingga anchor menjadi `12`, bukan langsung `100`.

Pada iterasi berikutnya, anchor bergerak lagi sebesar 12% dari sisa
selisihnya.

Efeknya:

-   Gerakan lebih halus.
-   Perubahan target tidak langsung menyebabkan perpindahan mendadak.
-   Nilai 0.12 mengatur seberapa cepat anchor mendekati target.
-   Nilai lebih besar membuat respons lebih cepat.
-   Nilai lebih kecil membuat gerakan lebih lambat/halus, tetapi dapat
    terasa tertinggal.

## Baris 177

``` python
anchor_y += (target_y - anchor_y) * 0.12
```

Melakukan smoothing yang sama untuk sumbu vertikal.

Rumus horizontal dan vertikal dibuat terpisah agar kedua komponen posisi
diperbarui secara independen.

------------------------------------------------------------------------

# 21. Membersihkan layar dan memperbarui partikel

## Baris 179

``` python
# Membersihkan layar
```

Komentar bahwa layar akan diisi ulang dengan warna latar belakang.

## Baris 180

``` python
screen.fill(BACKGROUND)
```

Mengisi seluruh surface layar dengan warna `BACKGROUND`.

Ini dilakukan sebelum menggambar frame baru agar gambar dari frame
sebelumnya tidak tertinggal.

Jika layar tidak dibersihkan, objek yang bergerak dapat meninggalkan
jejak visual, kecuali memang efek jejak tersebut sengaja dibuat.

## Baris 182

``` python
# Memperbarui fisika partikel
```

Komentar untuk pembaruan simulasi partikel.

## Baris 183

``` python
particles.update((anchor_x, anchor_y))
```

Memanggil metode `update()` pada sistem partikel.

Argumennya adalah tuple:

``` python
(anchor_x, anchor_y)
```

Tuple tersebut mengelompokkan dua nilai posisi menjadi satu objek yang
dikirim ke metode.

Metode `update()` kemungkinan memperbarui posisi, kecepatan, gaya, atau
perilaku partikel berdasarkan anchor dan mode aktif. Namun, detail
perhitungan fisikanya hanya dapat dijelaskan secara pasti dengan membaca
isi `particels.py`.

Urutan penting: partikel diperbarui sebelum digambar, sehingga gambar
frame ini menggunakan keadaan simulasi terbaru.

## Baris 185

``` python
# Menggambar partikel
```

Komentar untuk proses rendering partikel.

## Baris 186

``` python
particles.draw(screen)
```

Meminta sistem partikel menggambar dirinya ke surface `screen`.

-   `particles` adalah objek sistem partikel.
-   `draw()` adalah metode rendering.
-   `screen` adalah tujuan gambar.

Metode ini kemungkinan melakukan iterasi terhadap partikel dan
menggambar bentuknya menggunakan fungsi Pygame. Detail warna, ukuran,
transparansi, dan bentuk partikel ditentukan di `particels.py`.

------------------------------------------------------------------------

# 22. Menggambar teks informasi ke layar

## Baris 188

``` python
# Menampilkan informasi gesture
```

Komentar untuk bagian informasi antarmuka.

## Baris 189

``` python
screen.blit(title, (25, 25))
```

Menggambar surface `title` ke layar.

-   `blit()` menyalin satu surface ke surface tujuan.
-   `title` adalah surface teks yang dibuat sebelumnya.
-   `(25, 25)` adalah koordinat kiri atas tempat teks diletakkan.

Artinya judul dimulai 25 piksel dari kiri dan 25 piksel dari atas.

## Baris 191

``` python
# Status gesture
```

Komentar untuk tampilan status.

## Baris 192

``` python
screen.blit(status, (25, 65))
```

Menggambar teks status gesture di koordinat `(25, 65)`.

Karena `status` dirender ulang ketika gesture berubah, teks yang
ditampilkan mencerminkan status terbaru.

## Baris 194

``` python
# Jumlah partikel
```

Komentar untuk informasi jumlah partikel.

## Baris 195

``` python
screen.blit(particle_info, (25, 90))
```

Menggambar teks jumlah partikel di koordinat `(25, 90)`.

## Baris 197

``` python
# Informasi FPS
```

Komentar untuk tampilan FPS.

## Baris 198

``` python
screen.blit(fps_info, (25, 115))
```

Menggambar teks FPS di koordinat `(25, 115)`.

## Baris 200

``` python
# Petunjuk kontrol
```

Komentar untuk petunjuk keyboard.

## Baris 201--204

``` python
screen.blit(
    controls,
    (25, height - 40)
)
```

Menggambar petunjuk `ESC: EXIT` dekat bagian kiri bawah layar.

-   `controls`: surface teks petunjuk.
-   `25`: jarak dari sisi kiri.
-   `height - 40`: posisi vertikal, yaitu 40 piksel dari bawah layar
    berdasarkan titik awal teks.

Menggunakan `height` membuat posisi petunjuk menyesuaikan ukuran layar,
baik fullscreen maupun windowed.

------------------------------------------------------------------------

# 23. Menampilkan preview webcam

## Baris 206

``` python
if camera_frame is not None:
```

Memeriksa apakah frame kamera tersedia.

-   `is not` digunakan untuk membandingkan identitas terhadap nilai
    `None`.
-   Jika `camera_frame` bukan `None`, program menganggap ada frame yang
    bisa diproses.
-   Jika `None`, seluruh blok preview dilewati.

Pemeriksaan ini mencegah kode mengakses `.shape` atau `.tobytes()` pada
nilai kosong.

## Baris 207

``` python
frame_height, frame_width = camera_frame.shape[:2]
```

Mengambil tinggi dan lebar array frame.

-   `.shape` adalah atribut array yang biasanya berisi dimensi.
-   Untuk gambar RGB, bentuk umum array adalah
    `(tinggi, lebar, jumlah_channel)`.
-   `[:2]` adalah slicing yang mengambil dua elemen pertama.
-   Unpacking menyimpan elemen pertama ke `frame_height` dan elemen
    kedua ke `frame_width`.

Contoh bentuk array `(480, 640, 3)` menghasilkan:

-   `frame_height = 480`
-   `frame_width = 640`

Kode ini mengasumsikan `camera_frame` merupakan objek array yang
memiliki atribut `shape`.

## Baris 208

``` python
camera_image_rect = camera_preview_rect.inflate(-4, -4)
```

Membuat persegi panjang baru yang ukurannya lebih kecil daripada
`camera_preview_rect`.

-   `inflate()` menghasilkan Rect baru dengan ukuran yang diperbesar
    atau diperkecil.
-   Nilai negatif `-4, -4` mengurangi ukuran total sebesar 4 piksel pada
    masing-masing dimensi.
-   Tujuannya menyediakan ruang untuk garis bingkai cyan agar gambar
    kamera berada sedikit di dalam bingkai.

Objek `camera_preview_rect` asli tidak diubah oleh operasi ini; hasilnya
disimpan ke `camera_image_rect`.

## Baris 209--213

``` python
camera_surface = pygame.image.frombuffer(
    camera_frame.tobytes(),
    (frame_width, frame_height),
    "RGB",
)
```

Mengubah data mentah frame kamera menjadi surface Pygame.

### Baris 210

``` python
camera_frame.tobytes(),
```

Mengubah isi array frame menjadi urutan byte.

Pygame dapat menggunakan data byte mentah untuk membangun surface
gambar.

### Baris 211

``` python
(frame_width, frame_height),
```

Memberikan ukuran gambar dalam urutan lebar lalu tinggi.

Perhatikan perbedaan urutan:

-   `camera_frame.shape[:2]` memberikan `(height, width)`.
-   `pygame.image.frombuffer()` menerima ukuran `(width, height)`.

Karena itu, kode menyusun tuple dengan urutan
`(frame_width, frame_height)`.

### Baris 212

``` python
"RGB",
```

Menentukan format susunan warna data gambar.

`"RGB"` berarti setiap piksel diharapkan memiliki tiga komponen warna:
merah, hijau, dan biru.

Ini harus sesuai dengan format `camera_frame`. Jika frame sebenarnya
BGR, data perlu dikonversi terlebih dahulu agar warna tidak tertukar.
Kode ini mengasumsikan frame sudah RGB.

### Baris 213

``` python
)
```

Menutup pemanggilan `pygame.image.frombuffer()`.

Hasilnya berupa surface yang disimpan ke `camera_surface`.

## Baris 214--217

``` python
camera_surface = pygame.transform.smoothscale(
    camera_surface,
    camera_image_rect.size,
)
```

Mengubah ukuran surface kamera agar sesuai dengan area preview.

-   `pygame.transform.smoothscale()` melakukan penskalaan dengan
    interpolasi yang lebih halus.
-   Argumen pertama adalah surface asal.
-   `camera_image_rect.size` adalah tuple `(lebar, tinggi)` tujuan.
-   Hasil penskalaan dikembalikan dan disimpan lagi ke `camera_surface`.

Karena hasilnya disimpan ke variabel yang sama, referensi surface
sebelumnya digantikan oleh surface hasil skala.

## Baris 218

``` python
pygame.draw.rect(screen, CYAN, camera_preview_rect, 2)
```

Menggambar persegi panjang sebagai bingkai kamera.

Argumen:

1.  `screen`: surface tujuan.
2.  `CYAN`: warna bingkai.
3.  `camera_preview_rect`: posisi dan ukuran persegi panjang.
4.  `2`: ketebalan garis dalam piksel.

Karena ketebalan bernilai `2`, yang digambar adalah garis tepi, bukan
persegi panjang cyan yang terisi penuh.

## Baris 219

``` python
screen.blit(camera_surface, camera_image_rect.topleft)
```

Menggambar surface kamera yang sudah diubah ukurannya ke layar.

-   `camera_surface`: gambar kamera.
-   `camera_image_rect.topleft`: koordinat sudut kiri atas area gambar.
-   `blit()` menempatkan gambar tersebut di dalam bingkai preview.

Urutannya membuat bingkai digambar lebih dulu, lalu gambar kamera
diletakkan di area dalam bingkai.

------------------------------------------------------------------------

# 24. Memperbarui tampilan layar

## Baris 221

``` python
# Memperbarui layar
```

Komentar untuk proses menampilkan frame yang telah digambar.

## Baris 222

``` python
pygame.display.flip()
```

Meminta Pygame memperbarui tampilan display dengan hasil gambar yang
sudah dibuat pada frame ini.

Dalam pola rendering umum Pygame:

1.  Bersihkan layar.
2.  Perbarui objek.
3.  Gambar objek.
4.  Gambar teks dan elemen UI.
5.  Panggil `pygame.display.flip()` untuk menampilkan hasil frame.

`flip()` memperbarui seluruh display. Ini berbeda dari
`pygame.display.update()` yang dapat digunakan untuk memperbarui area
tertentu.

Setelah itu, loop kembali ke `while running` selama aplikasi belum
dihentikan.

------------------------------------------------------------------------

# 25. Blok `finally`: membersihkan sumber daya

## Baris 224

``` python
finally:
```

Memulai blok `finally` yang terkait dengan `try`.

Blok `finally` dijalankan ketika alur meninggalkan blok `try`, baik
karena:

-   Loop selesai secara normal.
-   Pengguna menekan ESC.
-   Jendela ditutup.
-   Terjadi exception saat proses berjalan.

Inilah bagian penting untuk memastikan proses pembersihan tetap
dilakukan.

## Baris 225

``` python
try:
```

Membuka blok `try` kedua khusus untuk proses penutupan detector.

Tujuannya adalah mengatur urutan pembersihan secara aman.

## Baris 226

``` python
if detector is not None:
```

Memeriksa apakah objek detector berhasil dibuat.

-   Jika objek sudah ada, nilainya bukan `None`.
-   Jika proses `GestureDetector()` gagal sebelum objek terbentuk,
    variabel tetap `None`.
-   Pemeriksaan ini mencegah pemanggilan metode pada objek yang tidak
    tersedia.

## Baris 227

``` python
detector.close()
```

Memanggil metode `close()` pada detector.

Metode ini diharapkan melepaskan sumber daya yang digunakan oleh
pendeteksi, seperti kamera dan resource model/MediaPipe yang dikelola
oleh kelas tersebut.

Detail proses penutupan harus diperiksa di `gestur.py`.

## Baris 228

``` python
finally:
```

Membuka `finally` bagian dalam.

Artinya, kode pembersihan Pygame di bawahnya tetap dijalankan meskipun
pemeriksaan atau pemanggilan `detector.close()` menimbulkan exception.

## Baris 229

``` python
pygame.quit()
```

Mematikan subsistem Pygame yang telah diinisialisasi.

Ini merupakan pasangan pembersihan untuk `pygame.init()`.

Pemanggilan ini penting agar resource Pygame dilepaskan ketika aplikasi
selesai.

## Baris 230

``` python
print("NEXORA Particle Engine berhasil ditutup.")
```

Menampilkan pesan penutupan di terminal.

Pesan ini dicetak setelah `pygame.quit()` dijalankan.

Catatan teknis: jika `detector.close()` melempar exception,
`pygame.quit()` tetap dijalankan karena berada di `finally` bagian
dalam. Namun exception tersebut masih dapat diteruskan setelah blok
`finally` selesai.

------------------------------------------------------------------------

# 26. Program entry point

## Baris 233--235

``` python
# ==========================================
# PROGRAM ENTRY POINT
# ==========================================
```

Komentar pemisah untuk bagian entry point.

*Entry point* adalah bagian yang menentukan kapan fungsi utama mulai
dijalankan ketika file dieksekusi sebagai program.

## Baris 237

``` python
if __name__ == "__main__":
```

Memeriksa variabel khusus Python `__name__`.

Python memberikan nilai `__name__` secara otomatis:

-   Jika file dijalankan langsung, misalnya `python main.py`, nilai
    `__name__` pada file tersebut adalah `"__main__"`.
-   Jika file diimpor sebagai modul oleh file Python lain, nilai
    `__name__` biasanya menjadi nama modulnya, bukan `"__main__"`.

Karena itu, kondisi ini memastikan `main()` hanya otomatis dijalankan
ketika file dijalankan langsung.

Pola ini juga memungkinkan fungsi atau bagian lain dari `main.py`
diimpor dari file lain tanpa otomatis memulai aplikasi.

## Baris 239--241

``` python
main()
```

Memanggil fungsi `main()`.

Pada saat inilah rangkaian aplikasi benar-benar dimulai:

1.  Pygame diinisialisasi.
2.  Layar dibuat.
3.  Font dan teks disiapkan.
4.  Sistem partikel dibuat.
5.  Detector gesture diaktifkan.
6.  Loop utama berjalan.
7.  Event, gesture, partikel, dan tampilan diperbarui terus-menerus.
8.  Ketika loop berhenti, sumber daya dibersihkan.

------------------------------------------------------------------------

# 27. Ringkasan seluruh variabel penting

  Variabel                  Peran
  ------------------------- ---------------------------------------------------
  `screen`                  Surface utama tempat seluruh elemen digambar
  `width`                   Lebar layar aktual
  `height`                  Tinggi layar aktual
  `camera_preview_width`    Lebar area preview kamera
  `camera_preview_height`   Tinggi area preview kamera
  `camera_preview_rect`     Posisi dan ukuran bingkai preview
  `clock`                   Pengatur batas loop dan pengukur FPS
  `font`                    Font untuk judul
  `small_font`              Font untuk informasi kecil
  `title`                   Surface teks judul
  `particle_info`           Surface teks jumlah partikel
  `controls`                Surface teks petunjuk ESC
  `status_text`             String status gesture terakhir
  `status`                  Surface teks status gesture
  `fps_info`                Surface teks FPS
  `last_fps_update`         Waktu pembaruan FPS sebelumnya
  `particles`               Objek sistem partikel
  `detector`                Objek pendeteksi gesture
  `running`                 Pengendali hidup/matinya loop
  `anchor_x`                Posisi anchor partikel pada sumbu horizontal
  `anchor_y`                Posisi anchor partikel pada sumbu vertikal
  `current_gesture`         Label gesture terakhir
  `gesture`                 Hasil gesture dari detector pada iterasi saat ini
  `hand_position`           Posisi tangan yang dikembalikan detector
  `camera_frame`            Frame kamera yang diterima dari detector
  `new_status_text`         Teks status yang akan dibandingkan
  `now`                     Waktu berjalan Pygame dalam milidetik
  `mode`                    Mode partikel yang dipilih berdasarkan gesture
  `target_x`                Target posisi horizontal anchor
  `target_y`                Target posisi vertikal anchor
  `frame_height`            Tinggi frame kamera
  `frame_width`             Lebar frame kamera
  `camera_image_rect`       Area gambar kamera di dalam bingkai
  `camera_surface`          Surface Pygame hasil konversi frame kamera

------------------------------------------------------------------------

# 28. Ringkasan fungsi dan metode yang digunakan

  ----------------------------------------------------------------------------------
  Fungsi/metode                      Asal                    Tujuan
  ---------------------------------- ----------------------- -----------------------
  `main()`                           Didefinisikan di file   Mengatur seluruh
                                     ini                     jalannya aplikasi

  `pygame.init()`                    Pygame                  Menginisialisasi
                                                             subsistem Pygame

  `pygame.display.set_mode()`        Pygame                  Membuat display surface

  `screen.get_size()`                Surface Pygame          Mengambil ukuran layar

  `pygame.Rect()`                    Pygame                  Membuat objek persegi
                                                             panjang

  `pygame.display.set_caption()`     Pygame                  Mengatur judul jendela

  `pygame.time.Clock()`              Pygame                  Membuat objek pengatur
                                                             waktu

  `pygame.font.SysFont()`            Pygame                  Membuat font sistem

  `font.render()`                    Objek Font Pygame       Mengubah teks menjadi
                                                             surface

  `ParticleSystem()`                 `particels.py`          Membuat sistem partikel

  `GestureDetector()`                `gestur.py`             Membuat pendeteksi
                                                             gesture

  `clock.tick()`                     Clock Pygame            Membatasi laju loop

  `pygame.event.get()`               Pygame                  Mengambil antrean event

  `detector.update()`                `gestur.py`             Memperbarui hasil
                                                             gesture

  `detector.get_frame()`             `gestur.py`             Mengambil frame kamera

  `pygame.time.get_ticks()`          Pygame                  Mengambil waktu
                                                             berjalan

  `clock.get_fps()`                  Clock Pygame            Mengambil perkiraan FPS

  `particles.set_mode()`             `particels.py`          Mengatur mode partikel

  `particles.update()`               `particels.py`          Memperbarui simulasi
                                                             partikel

  `particles.draw()`                 `particels.py`          Menggambar partikel

  `screen.fill()`                    Surface Pygame          Mengisi latar belakang

  `screen.blit()`                    Surface Pygame          Menggambar surface lain

  `camera_frame.tobytes()`           Array frame             Mengubah data gambar
                                                             menjadi bytes

  `pygame.image.frombuffer()`        Pygame                  Membuat surface dari
                                                             buffer gambar

  `pygame.transform.smoothscale()`   Pygame                  Mengubah ukuran gambar
                                                             dengan halus

  `pygame.draw.rect()`               Pygame                  Menggambar bingkai
                                                             persegi panjang

  `pygame.display.flip()`            Pygame                  Menampilkan frame ke
                                                             display

  `detector.close()`                 `gestur.py`             Menutup resource
                                                             detector

  `pygame.quit()`                    Pygame                  Mengakhiri subsistem
                                                             Pygame
  ----------------------------------------------------------------------------------

------------------------------------------------------------------------

# 29. Alur eksekusi program dari awal sampai akhir

Berikut urutan kerja program secara keseluruhan:

``` text
Program dijalankan
       |
       v
Cek __name__ == "__main__"
       |
       v
Panggil main()
       |
       v
pygame.init()
       |
       v
Buat layar fullscreen/windowed
       |
       v
Ambil ukuran layar aktual
       |
       v
Hitung posisi dan ukuran preview kamera
       |
       v
Siapkan judul, clock, font, dan teks UI
       |
       v
Buat ParticleSystem
       |
       v
Buat GestureDetector
       |
       v
       +------------------------------+
       |        LOOP UTAMA            |
       |                              |
       | Batasi FPS                   |
       | Baca event keyboard/jendela  |
       | Baca gesture dan frame kamera|
       | Perbarui teks status         |
       | Perbarui teks FPS            |
       | Pilih mode partikel          |
       | Hitung target anchor         |
       | Haluskan posisi anchor       |
       | Bersihkan layar              |
       | Update partikel              |
       | Gambar partikel              |
       | Gambar teks UI               |
       | Gambar preview kamera        |
       | Tampilkan frame              |
       +------------------------------+
                 |
                 v
          running == False?
             /       \
           Tidak      Ya
            |          |
            +--ulang   v
                    finally
                       |
                       v
               detector.close()
                       |
                       v
                  pygame.quit()
                       |
                       v
                 Program selesai
```

------------------------------------------------------------------------

# 30. Catatan teknis dan hal yang perlu diperhatikan

Bagian ini bukan berarti kode pasti salah. Ini adalah hal-hal yang perlu
diperiksa agar perilaku program sesuai dengan yang diharapkan.

## 30.1 Komentar "koordinat 3D" belum sesuai dengan implementasi

Komentar di dekat baris 162 menyebut koordinat 3D. Akan tetapi, kode
hanya menghitung `target_x` dan `target_y`. Tidak ada nilai `z`.

Jika memang hanya menggunakan dua sumbu, komentar yang lebih akurat
adalah:

``` python
# Mengubah posisi tangan menjadi offset koordinat 2D
```

## 30.2 Format warna frame harus benar-benar RGB

`pygame.image.frombuffer(..., "RGB")` mengasumsikan data frame memiliki
susunan channel RGB.

OpenCV secara default sering menggunakan BGR. Jika `gestur.py`
memberikan frame BGR tanpa konversi, warna preview dapat terlihat
tertukar. Pastikan konversi warna dilakukan sebelum frame diberikan ke
`main.py`, atau sesuaikan format buffer.

## 30.3 Koordinat tangan harus sesuai dengan asumsi normalisasi

Rumus `target_x` dan `target_y` mengasumsikan koordinat tangan berada
pada skala sekitar 0 sampai 1.

Pastikan `detector.update()` mengembalikan posisi dengan format
tersebut. Jika koordinatnya sudah berupa piksel, rumus skala di
`main.py` perlu disesuaikan.

## 30.4 `hand_position` harus valid ketika tangan terdeteksi

Kode mengakses `hand_position[0]` dan `hand_position[1]` ketika
`gesture != "NO_HAND"`.

Karena itu, kontrak `GestureDetector.update()` sebaiknya menjamin bahwa
posisi tersedia ketika gesture bukan `NO_HAND`. Jika tidak, perlu
validasi tambahan untuk menangani `None` atau data yang tidak lengkap.

## 30.5 `set_mode()` dipanggil pada setiap frame

`particles.set_mode(mode)` dipanggil terus-menerus selama loop.

Hal ini aman jika metode tersebut hanya menyimpan mode aktif atau
dirancang untuk dipanggil berulang kali. Namun, jika metode tersebut
membangun ulang seluruh formasi setiap pemanggilan, hal itu dapat
menambah beban pemrosesan atau membuat animasi tidak stabil.

Salah satu alternatif adalah memanggilnya hanya ketika mode berubah:

``` python
if mode != previous_mode:
    particles.set_mode(mode)
    previous_mode = mode
```

Implementasi alternatif ini membutuhkan variabel `previous_mode` yang
diinisialisasi sebelum loop.

## 30.6 FPS aktual tidak selalu sama dengan FPS target

`clock.tick(FPS)` membatasi laju loop, tetapi tidak menjamin FPS selalu
mencapai target. Deteksi kamera, pemrosesan gambar, dan penggambaran
partikel dapat memerlukan waktu lebih lama daripada anggaran waktu satu
frame.

## 30.7 Preview kamera menggunakan rasio 4:3

Lebar dan tinggi preview dihitung dengan rasio 4:3. Jika kamera
menghasilkan frame dengan rasio berbeda, `smoothscale()` akan
menyesuaikan gambar ke ukuran target dan dapat membuat gambar tampak
sedikit melebar atau memanjang.

Jika ingin mempertahankan rasio asli kamera, perlu perhitungan ukuran
*letterbox* atau *crop*.

## 30.8 Penanganan error dapat dibuat lebih informatif

`try/finally` sudah membantu pembersihan sumber daya, tetapi tidak
menampilkan pesan khusus untuk menjelaskan error kamera atau model. Jika
ingin pesan error yang lebih ramah, dapat ditambahkan `except` dengan
tetap mempertahankan `finally`.

Jangan menghapus `finally` hanya untuk menambahkan `except`, karena
keduanya memiliki fungsi berbeda.

------------------------------------------------------------------------

# 31. Kesimpulan

`main.py` adalah pengatur utama (*orchestrator*) dari NEXORA Gesture
Particle Engine.

Tanggung jawab utamanya bukan menjalankan seluruh algoritma deteksi
tangan atau seluruh perhitungan partikel secara langsung, melainkan
menghubungkan komponen-komponen tersebut:

-   `config.py` menyediakan konfigurasi.
-   `gestur.py` menyediakan hasil gesture dan frame webcam.
-   `particels.py` menyediakan sistem partikel.
-   `main.py` mengatur kapan setiap komponen dipanggil dan bagaimana
    hasilnya ditampilkan melalui Pygame.

Siklus utama aplikasi dapat diringkas menjadi:

**Input webcam → deteksi gesture → pemilihan mode → perhitungan anchor →
update partikel → render UI → tampilkan frame.**

Ketika aplikasi berhenti, `detector.close()` dan `pygame.quit()`
dipanggil untuk membersihkan sumber daya.

Dengan memahami file ini, pembaca dapat melihat struktur kendali
aplikasi secara menyeluruh. Untuk memahami algoritma deteksi gesture dan
rumus gerak partikel sampai tingkat internal, dokumentasi ini perlu
dilengkapi dengan pembahasan `gestur.py`, `particels.py`, dan
`config.py`.
