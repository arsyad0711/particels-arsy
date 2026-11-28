# Dokumentasi Lengkap `ParticleSystem`

Dokumentasi ini menjelaskan kode Python yang membangun dan menggambar
sistem partikel 3D menggunakan **Pygame** dan **NumPy**. Penjelasan
mengikuti urutan kode, membahas setiap baris yang memiliki makna, kata
kunci, operator, parameter, rumus, serta hubungan antar-metode.

> **Catatan penting:** kode ini bukan simulasi fisika 3D penuh dan bukan
> mesin 3D dengan kamera sungguhan. Partikel disimpan dalam koordinat
> 3D, lalu diproyeksikan secara matematis ke koordinat 2D untuk digambar
> pada layar Pygame.

------------------------------------------------------------------------

## 1. Gambaran umum program

`ParticleSystem` adalah sebuah *class* yang mengelola sekumpulan
partikel. Setiap partikel mempunyai:

-   **Posisi (`positions`)**: koordinat saat ini dalam ruang 3D.
-   **Kecepatan (`velocities`)**: perubahan posisi per pembaruan.
-   **Target (`targets`)**: posisi tujuan yang ingin didekati partikel.
-   **Mode (`current_mode`)**: formasi yang sedang ditampilkan.
-   **Rotasi (`rotation`)**: sudut rotasi formasi selain mode hati.

Partikel bergerak menuju target menggunakan model *spring-like
attraction* (tarikan seperti pegas) sederhana, kemudian kecepatannya
dikurangi dengan faktor friksi. Setelah itu koordinat 3D diproyeksikan
ke layar 2D dan setiap partikel digambar sebagai lingkaran kecil.

### Mode yang tersedia

  -----------------------------------------------------------------------
  Mode                    Bentuk target           Warna
  ----------------------- ----------------------- -----------------------
  `IDLE`                  Bola kecil              Putih

  `FIST`                  Planet Saturnus dengan  Biru untuk badan, ungu
                          cincin                  untuk cincin

  `OPEN_PALM`             Sebaran ledakan radial  Cyan

  `HEART`                 Garis luar bentuk hati  Pink
  -----------------------------------------------------------------------

Mode `FIST`, `OPEN_PALM`, dan `HEART` tampaknya dimaksudkan untuk
dipilih berdasarkan pengenalan gestur tangan oleh bagian program lain.
Kode `ParticleSystem` sendiri tidak membaca kamera atau mengenali
gestur; ia hanya menerima nama mode melalui `set_mode()`.

------------------------------------------------------------------------

## 2. Library yang diimpor

``` python
import pygame
import numpy as np
import math
```

### `import pygame`

-   `import` adalah kata kunci Python untuk memuat modul.
-   `pygame` adalah library untuk membuat aplikasi multimedia dan game
    2D.
-   Dalam kode ini Pygame digunakan untuk menggambar lingkaran partikel
    ke permukaan layar melalui `pygame.draw.circle()`.

### `import numpy as np`

-   `numpy` adalah library komputasi numerik.
-   `as np` memberikan alias atau nama singkat `np`, sehingga fungsi
    NumPy dapat dipanggil dengan awalan `np.`.
-   NumPy dipakai untuk menyimpan dan mengolah banyak koordinat
    sekaligus dalam bentuk *array*.
-   Contoh: `np.zeros()`, `np.arange()`, `np.sin()`, `np.cos()`,
    `np.sqrt()`, `np.column_stack()`, dan `np.vstack()`.

Pemrosesan array membuat operasi untuk ribuan partikel jauh lebih
ringkas daripada menulis operasi koordinat satu per satu dengan *loop*
Python.

### `import math`

-   `math` adalah modul bawaan Python untuk operasi matematika.
-   Modul ini menyediakan konstanta dan fungsi seperti `math.pi`,
    `math.sqrt()`, `math.sin()`, `math.cos()`, dan `math.radians()`.
-   Dalam kode ini dipakai untuk sudut, rotasi, dan perhitungan bentuk.

------------------------------------------------------------------------

## 3. Mengimpor konfigurasi

``` python
from config import (
    PARTICLE_COUNT,
    SPRING_STRENGTH,
    FRICTION,
    CAMERA_DISTANCE,
    FIELD_OF_VIEW,
    CYAN,
    BLUE,
    WHITE,
    PURPLE,
    HEART_PINK,
)
```

### `from config import`

-   `from` menentukan modul sumber.
-   `config` adalah modul Python lain, biasanya file `config.py` dalam
    proyek yang sama.
-   `import` memilih nama-nama tertentu dari modul tersebut.
-   Tanda kurung `(...)` digunakan agar daftar impor dapat ditulis
    beberapa baris.

Nama yang diimpor:

  Nama                Kegunaan dalam file ini
  ------------------- -------------------------------------------
  `PARTICLE_COUNT`    Jumlah partikel yang dibuat dan diproses
  `SPRING_STRENGTH`   Kekuatan percepatan menuju target
  `FRICTION`          Faktor pengurang kecepatan
  `CAMERA_DISTANCE`   Jarak kamera virtual dari bidang proyeksi
  `FIELD_OF_VIEW`     Faktor skala perspektif
  `CYAN`              Warna partikel pada mode telapak terbuka
  `BLUE`              Warna badan Saturnus
  `WHITE`             Warna partikel mode diam
  `PURPLE`            Warna cincin Saturnus
  `HEART_PINK`        Warna partikel bentuk hati

Nilai sebenarnya tidak terlihat pada file ini karena didefinisikan di
`config.py`. Karena itu, efek numerik pastinya bergantung pada isi file
konfigurasi.

------------------------------------------------------------------------

## 4. Mendefinisikan class `ParticleSystem`

``` python
class ParticleSystem:
```

-   `class` adalah kata kunci untuk mendefinisikan tipe objek buatan
    sendiri.
-   `ParticleSystem` adalah nama class. Berdasarkan konvensi Python,
    nama class menggunakan `PascalCase`.
-   Tanda titik dua `:` menandai awal blok isi class.
-   Baris-baris yang menjorok ke dalam setelahnya menjadi bagian dari
    class.

Class ini menjadi cetak biru untuk objek sistem partikel. Contoh
pembuatan objek dari file lain:

``` python
particles = ParticleSystem(800, 600)
```

Angka `800` dan `600` di atas hanya contoh ukuran layar, bukan nilai
yang ditetapkan oleh file ini.

------------------------------------------------------------------------

## 5. Konstruktor `__init__`

``` python
def __init__(self, width, height):
```

-   `def` adalah kata kunci untuk mendefinisikan fungsi atau metode.
-   `__init__` adalah metode khusus yang otomatis dipanggil ketika objek
    dibuat.
-   `self` merujuk pada objek yang sedang dibuat atau digunakan.
-   `width` adalah lebar area gambar.
-   `height` adalah tinggi area gambar.
-   Tanda kurung berisi parameter.
-   Tanda titik dua membuka isi metode.

### Menyimpan ukuran layar

``` python
self.width = width
self.height = height
```

-   `self.width` adalah atribut milik objek.
-   `=` adalah operator penugasan: nilai di sisi kanan disimpan ke sisi
    kiri.
-   `width` berasal dari argumen konstruktor.
-   Hal yang sama berlaku untuk `height`.

Nilai ini nantinya dipakai untuk menentukan titik tengah layar dan
memeriksa apakah partikel berada di dalam batas layar.

### Membuat posisi awal acak

``` python
self.positions = np.random.uniform(
    -100,
    100,
    (PARTICLE_COUNT, 3)
)
```

`np.random.uniform(low, high, size)` menghasilkan angka acak dari
distribusi uniform.

-   `-100`: batas bawah rentang.
-   `100`: batas atas rentang.
-   `(PARTICLE_COUNT, 3)`: bentuk array yang diminta.
-   Dimensi pertama berisi satu baris untuk setiap partikel.
-   Dimensi kedua berisi tiga nilai koordinat: `x`, `y`, dan `z`.

Dengan demikian, bentuk array adalah `(jumlah_partikel, 3)`. Setiap
baris mewakili satu partikel dalam ruang 3D.

Contoh konseptual jika ada tiga partikel:

``` text
[
  [ 12.4, -30.1,  5.2],
  [-45.0,  10.7, 22.3],
  [  8.1,  60.2, -9.4]
]
```

Angka contoh tersebut hanya ilustrasi. Karena memakai bilangan acak,
posisi awal dapat berbeda setiap program dijalankan.

### Membuat kecepatan awal nol

``` python
self.velocities = np.zeros(
    (PARTICLE_COUNT, 3)
)
```

-   `np.zeros(shape)` membuat array yang semua elemennya bernilai nol.
-   Bentuk `(PARTICLE_COUNT, 3)` sama dengan array posisi.
-   Setiap partikel mempunyai tiga komponen kecepatan: `vx`, `vy`, dan
    `vz`.

Kecepatan awal nol berarti partikel belum bergerak ketika array ini
dibuat.

### Membuat target awal nol

``` python
self.targets = np.zeros(
    (PARTICLE_COUNT, 3)
)
```

Array target memiliki bentuk yang sama dengan posisi dan kecepatan.
Setiap baris menyimpan koordinat tujuan partikel.

Target kemudian diganti oleh metode pembentuk formasi seperti
`create_sphere()`, `create_saturn()`, atau `create_heart()`.

### Menetapkan mode awal

``` python
self.current_mode = "IDLE"
```

-   `current_mode` adalah atribut yang menyimpan nama mode aktif.
-   `"IDLE"` adalah *string literal*, yaitu teks tetap.
-   Mode awal ditetapkan sebagai `IDLE`.

### Menginisialisasi rotasi

``` python
self.rotation = 0
```

Menyimpan sudut rotasi awal dalam satuan radian. Nilai nol berarti belum
ada rotasi.

### Membuat formasi awal

``` python
self.set_mode("IDLE")
```

Memanggil metode `set_mode()` untuk menetapkan target formasi awal. Ada
detail penting: karena `current_mode` sebelumnya sudah diisi `"IDLE"`,
pemanggilan ini akan langsung terkena pemeriksaan
`if mode == self.current_mode` di `set_mode()` dan kembali tanpa membuat
target bola. Akibatnya, `targets` masih berupa array nol pada saat
konstruktor selesai.

Jika tujuan program adalah langsung memiliki target bola saat mulai,
salah satu perbaikannya adalah menginisialisasi `current_mode` dengan
nilai berbeda, misalnya `None`, sebelum memanggil `set_mode("IDLE")`,
atau mengisi target awal secara langsung dengan `self.create_idle()`.

Ini merupakan perilaku aktual kode, bukan sekadar kemungkinan.

------------------------------------------------------------------------

## 6. Metode `create_sphere()` --- membuat bola 3D

``` python
def create_sphere(self, count=PARTICLE_COUNT, sphere_radius=125):
```

Metode ini menghasilkan titik-titik yang tersebar merata pada permukaan
bola.

Parameter:

-   `self`: objek `ParticleSystem`.
-   `count=PARTICLE_COUNT`: jumlah titik. Jika pemanggil tidak
    memberikan `count`, nilai konfigurasi digunakan.
-   `sphere_radius=125`: radius bola, dengan nilai bawaan 125 satuan.

### Membuat indeks partikel

``` python
index = np.arange(count)
```

-   `np.arange(count)` menghasilkan urutan bilangan mulai dari `0`
    sampai `count - 1`.
-   Array ini menjadi indeks setiap titik.
-   Jika `count` adalah 5, hasilnya `[0, 1, 2, 3, 4]`.

### Menghitung sudut emas

``` python
golden_angle = math.pi * (3 - math.sqrt(5))
```

-   `math.pi` adalah konstanta π.
-   `math.sqrt(5)` menghitung akar kuadrat dari 5.
-   `*` adalah perkalian.
-   `-` adalah pengurangan.
-   Tanda kurung menentukan urutan operasi.

Rumus tersebut menghasilkan *golden angle* (sudut emas), sekitar 2,39996
radian atau 137,5 derajat. Sudut ini sering digunakan dalam pola
distribusi titik yang merata, misalnya pada metode *Fibonacci sphere*.

### Menentukan koordinat vertikal

``` python
y = 1 - (index / max(count - 1, 1)) * 2
```

Baris ini membuat nilai `y` tersebar dari sekitar `1` ke `-1`.

Rinciannya:

1.  `count - 1` menghitung indeks terakhir.
2.  `max(count - 1, 1)` mencegah pembagian dengan nol ketika jumlah
    titik sangat kecil.
3.  `index / ...` menghasilkan posisi relatif setiap indeks.
4.  `* 2` mengubah rentang relatif menjadi rentang sepanjang 2.
5.  `1 - ...` membalik dan menggeser hasil sehingga membentang dari
    kutub atas ke kutub bawah.

Jika `count` lebih besar dari 1, titik pertama memiliki `y = 1` dan
titik terakhir `y = -1`.

### Menghitung radius lingkaran pada ketinggian tersebut

``` python
circle_radius = np.sqrt(1 - y * y)
```

Bola satuan memenuhi persamaan:

\[ x\^2 + y\^2 + z\^2 = 1 \]

Untuk nilai `y` tertentu:

\[ x\^2 + z\^2 = 1-y\^2 \]

Maka radius penampang lingkarannya:

\[ r = `\sqrt{1-y^2}`{=tex} \]

`np.sqrt()` menghitung akar kuadrat untuk semua elemen array secara
sekaligus.

### Menghitung sudut setiap titik

``` python
theta = golden_angle * index
```

Setiap indeks dikalikan sudut emas. Hasilnya adalah sudut putaran titik
pada bidang XZ.

### Menghitung koordinat X dan Z

``` python
x = np.cos(theta) * circle_radius
z = np.sin(theta) * circle_radius
```

-   `np.cos(theta)` menghitung cosinus untuk setiap sudut.
-   `np.sin(theta)` menghitung sinus.
-   Hasilnya dikalikan radius penampang.

Persamaan lingkaran pada bidang XZ adalah:

\[ x=r`\cos`{=tex}(`\theta`{=tex}),
`\qquad `{=tex}z=r`\sin`{=tex}(`\theta`{=tex}) \]

Karena `y` sudah menentukan tinggi titik, `x` dan `z` menentukan
posisinya mengelilingi sumbu Y.

### Menggabungkan koordinat

``` python
points = np.column_stack((x, y, z))
```

-   `np.column_stack()` menggabungkan beberapa array 1D sebagai kolom.
-   Kolom pertama menjadi X, kedua Y, ketiga Z.
-   Hasilnya memiliki bentuk `(count, 3)`.

``` python
return points * sphere_radius
```

-   `return` mengembalikan hasil dari metode.
-   `points * sphere_radius` mengalikan semua koordinat dengan radius.
-   Ini mengubah bola satuan menjadi bola dengan radius yang diminta.

**Hasil:** array titik permukaan bola 3D, bukan gambar bola secara
langsung.

------------------------------------------------------------------------

## 7. Metode `create_saturn()` --- membuat planet Saturnus

``` python
def create_saturn(self):
```

Metode ini membuat satu formasi yang terdiri dari badan planet berbentuk
bola dan cincin berbentuk cakram melingkar.

### Membagi jumlah partikel

``` python
count = PARTICLE_COUNT
body_count = int(count * 0.65)
ring_count = count - body_count
self.saturn_body_count = body_count
```

-   `count` menyimpan jumlah keseluruhan partikel.
-   `count * 0.65` mengambil 65% dari jumlah partikel untuk badan
    planet.
-   `int(...)` mengubah hasil menjadi bilangan bulat dengan memotong
    bagian desimal.
-   `ring_count` adalah sisa partikel untuk cincin.
-   `self.saturn_body_count` menyimpan jumlah partikel badan planet agar
    metode `draw()` dapat membedakan badan dan cincin berdasarkan
    indeks.

Pembagian 65% dan 35% adalah keputusan desain visual, bukan hukum
astronomi.

### Membuat badan planet

``` python
body = self.create_sphere(body_count)
```

Memanggil metode bola dengan jumlah titik sebanyak `body_count`. Radius
memakai nilai bawaan `125`.

### Membuat indeks dan sudut cincin

``` python
ring_index = np.arange(ring_count)
angles = ring_index * (math.pi * (3 - math.sqrt(5)))
```

-   `ring_index` berisi indeks partikel cincin.
-   `angles` menentukan sudut masing-masing partikel.
-   Rumus sudut emas membantu menyebarkan titik di sekitar cincin agar
    tidak menumpuk pada beberapa sudut saja.

### Menyiapkan array radius cincin

``` python
ring_radius = np.empty(ring_count)
```

-   `np.empty(n)` membuat array dengan panjang `n` tanpa
    menginisialisasi nilainya ke nol.
-   Isinya harus diisi sebelum digunakan.
-   Di sini setiap elemen akan diisi pada loop `for` berikutnya.

### Membagi cincin menjadi dua pita

``` python
inner_ring_count = ring_count // 2
ring_bands = (
    (0, inner_ring_count, 150, 178),
    (inner_ring_count, ring_count, 195, 235),
)
```

-   `//` adalah pembagian bulat ke bawah (*floor division*).
-   `inner_ring_count` adalah jumlah indeks untuk pita pertama.
-   `ring_bands` adalah tuple berisi dua tuple.
-   Setiap tuple bagian memiliki format
    `(start, end, inner_radius, outer_radius)`.

Pita pertama memakai radius antara 150 dan 178. Pita kedua memakai
radius antara 195 dan 235. Rentang 178--195 sengaja tidak diisi,
sehingga terbentuk celah di antara dua kelompok cincin.

Angka tersebut merupakan satuan koordinat visual dalam model, bukan
ukuran kilometer atau skala fisik Saturnus.

### Mengisi radius secara acak dengan distribusi luas

``` python
for start, end, inner_radius, outer_radius in ring_bands:
```

-   `for` menjalankan blok berulang untuk setiap elemen iterable.
-   *Unpacking* membagi empat nilai tuple ke empat variabel.
-   `start` dan `end` adalah batas indeks.
-   `inner_radius` dan `outer_radius` adalah batas radius pita.

``` python
area_samples = np.random.uniform(0, 1, end - start)
```

Menghasilkan angka acak antara 0 dan 1 sebanyak jumlah indeks pada pita
tersebut.

``` python
ring_radius[start:end] = np.sqrt(
    inner_radius**2
    + area_samples * (outer_radius**2 - inner_radius**2)
)
```

Bagian `ring_radius[start:end]` memilih irisan array dari indeks `start`
sampai sebelum `end`.

-   `**` adalah operator pangkat.
-   `inner_radius**2` adalah kuadrat radius dalam.
-   `outer_radius**2` adalah kuadrat radius luar.
-   `area_samples` menginterpolasi nilai antara kuadrat radius dalam dan
    luar.
-   `np.sqrt()` mengembalikan radius dari hasil kuadrat tersebut.

Mengapa bukan langsung `uniform(inner_radius, outer_radius)`? Untuk
titik yang tersebar merata berdasarkan **luas cakram**, luas lingkaran
bertambah sebanding dengan kuadrat radius. Karena itu, radius
dibangkitkan dengan mengacak kuadrat radius, lalu mengambil akar
kuadratnya.

### Membuat ketebalan cincin

``` python
ring_y = np.random.uniform(-2.5, 2.5, ring_count)
```

Setiap partikel cincin diberi variasi koordinat Y kecil antara -2,5 dan
2,5. Ini memberikan ketebalan visual tipis, bukan cincin yang
benar-benar berupa bidang matematika tanpa ketebalan.

### Menghitung koordinat melingkar

``` python
ring_x = np.cos(angles) * ring_radius
ring_z = np.sin(angles) * ring_radius
```

Persamaan lingkaran digunakan untuk membuat posisi di bidang XZ:

\[ x=r`\cos`{=tex}(`\theta`{=tex}),
`\qquad `{=tex}z=r`\sin`{=tex}(`\theta`{=tex}) \]

Radius setiap titik dapat berbeda, sehingga titik tersebar pada pita
cincin, bukan hanya pada satu lingkaran.

### Mengatur kemiringan cincin

``` python
tilt = math.radians(24)
cosine = math.cos(tilt)
sine = math.sin(tilt)
```

-   `math.radians(24)` mengubah 24 derajat menjadi radian.
-   Fungsi sinus dan cosinus digunakan untuk rotasi.

Rotasi pada bidang YZ (rotasi terhadap sumbu X) menggunakan:

\[ y'=y`\cos`{=tex}(`\alpha`{=tex})-z`\sin`{=tex}(`\alpha`{=tex}) \] \[
z'=y`\sin`{=tex}(`\alpha`{=tex})+z`\cos`{=tex}(`\alpha`{=tex}) \]

### Menerapkan kemiringan

``` python
ring = np.column_stack((
    ring_x,
    ring_y * cosine - ring_z * sine,
    ring_y * sine + ring_z * cosine,
))
```

Kolom pertama adalah X yang tidak berubah. Kolom kedua adalah Y hasil
rotasi. Kolom ketiga adalah Z hasil rotasi.

Dengan begitu, bidang cincin dimiringkan sebesar 24 derajat terhadap
posisi awalnya.

### Menggabungkan badan dan cincin

``` python
return np.vstack((body, ring))
```

-   `np.vstack()` menumpuk array secara vertikal, yaitu menambahkan
    baris.
-   `body` diletakkan lebih dahulu, kemudian `ring`.
-   Hasilnya satu array dengan jumlah baris `body_count + ring_count`,
    sama dengan `PARTICLE_COUNT`.

Urutan ini penting karena `draw()` menganggap indeks sebelum
`saturn_body_count` sebagai badan planet dan indeks setelahnya sebagai
cincin.

------------------------------------------------------------------------

## 8. Metode `create_explosion()` --- formasi ledakan radial

``` python
def create_explosion(self):
```

Metode ini membuat target yang tersebar ke berbagai arah dari pusat.
Bentuknya menyerupai ledakan atau awan radial.

### Membuat vektor arah acak

``` python
directions = np.random.normal(
    0,
    1,
    (PARTICLE_COUNT, 3)
)
```

`np.random.normal(loc, scale, size)` menghasilkan angka acak dari
distribusi normal.

-   `0`: rata-rata distribusi.
-   `1`: standar deviasi.
-   `(PARTICLE_COUNT, 3)`: satu vektor 3D untuk setiap partikel.

Nilai-nilai ini belum merupakan vektor satuan. Panjang tiap vektor
berbeda.

### Menghitung panjang vektor

``` python
lengths = np.linalg.norm(
    directions,
    axis=1,
    keepdims=True
)
```

-   `np.linalg.norm()` menghitung norma atau panjang vektor.
-   `axis=1` berarti menghitung sepanjang kolom pada setiap baris,
    sehingga setiap partikel memperoleh satu panjang.
-   `keepdims=True` mempertahankan dimensi array agar bentuknya
    `(PARTICLE_COUNT, 1)` dan dapat dibroadcast dengan array tiga kolom.

Panjang vektor 3D:

\[ L=`\sqrt{x^2+y^2+z^2}`{=tex} \]

### Menormalkan arah

``` python
directions = directions / np.maximum(lengths, 0.0001)
```

-   Pembagian vektor dengan panjangnya mengubah vektor menjadi vektor
    satuan.
-   `np.maximum(lengths, 0.0001)` memastikan penyebut tidak lebih kecil
    dari `0.0001`.
-   Perlindungan ini mencegah pembagian dengan nol atau angka yang
    terlalu dekat dengan nol.

Vektor satuan memiliki panjang sekitar 1. Arah dipertahankan, sedangkan
panjang awalnya dihilangkan.

### Memilih jarak ledakan

``` python
distances = np.random.uniform(
    170,
    430,
    (PARTICLE_COUNT, 1)
)
```

Membuat jarak acak antara 170 dan 430 untuk setiap partikel. Bentuk satu
kolom memungkinkan nilainya dikalikan dengan tiga komponen arah melalui
*broadcasting* NumPy.

### Mengembalikan posisi target

``` python
return directions * distances
```

Vektor satuan dikalikan jarak masing-masing. Hasilnya adalah titik 3D
dengan arah acak dan jarak dari pusat antara 170 sampai 430 satuan.

**Catatan:** metode ini hanya membuat posisi target yang tersebar. Efek
ledakan atau gerak menyebar terjadi karena `update()` menggerakkan
partikel menuju target tersebut.

------------------------------------------------------------------------

## 9. Metode `create_heart()` --- membentuk garis luar hati

``` python
def create_heart(self):
```

Metode ini membuat titik-titik yang mengikuti garis luar kurva hati.
Titik tidak mengisi seluruh area di dalam hati; titik disebarkan
sepanjang perimeter kurva.

### Menentukan jumlah sampel kurva

``` python
curve_steps = max(PARTICLE_COUNT * 8, 4096)
```

-   `PARTICLE_COUNT * 8` menyediakan delapan sampel kurva untuk setiap
    partikel.
-   `max(a, b)` memilih nilai terbesar antara keduanya.
-   Minimal 4096 langkah dipakai agar kurva cukup halus saat panjang
    garis dihitung dan titik diinterpolasi.

### Membuat parameter kurva

``` python
curve_t = np.linspace(0, 2 * math.pi, curve_steps + 1)
```

-   `np.linspace(start, stop, num)` membuat `num` nilai yang
    terdistribusi merata dari `start` sampai `stop`.
-   Rentang `0` sampai `2π` mewakili satu putaran penuh.
-   `curve_steps + 1` menyertakan titik akhir agar kurva tertutup dapat
    dihitung segmen demi segmen.

### Persamaan koordinat hati

``` python
curve_x = 16 * np.sin(curve_t) ** 3
```

Menghitung koordinat horizontal kurva parametrik hati:

\[ x(t)=16`\sin`{=tex}\^3(t) \]

`** 3` berarti setiap nilai sinus dipangkatkan tiga.

``` python
curve_y = (
    13 * np.cos(curve_t)
    - 5 * np.cos(2 * curve_t)
    - 2 * np.cos(3 * curve_t)
    - np.cos(4 * curve_t)
)
```

Menghitung koordinat vertikal kurva:

\[
y(t)=13`\cos`{=tex}(t)-5`\cos`{=tex}(2t)-2`\cos`{=tex}(3t)-`\cos`{=tex}(4t)
\]

`2 * curve_t`, `3 * curve_t`, dan `4 * curve_t` membuat frekuensi sudut
berbeda. Kombinasi fungsi cosinus ini menghasilkan lekukan dan dua lobus
khas bentuk hati.

### Menghitung panjang setiap segmen

``` python
segment_lengths = np.hypot(
    np.diff(curve_x),
    np.diff(curve_y),
)
```

-   `np.diff(array)` menghitung selisih antara elemen berurutan.
-   `np.hypot(a, b)` menghitung (`\sqrt{a^2+b^2}`{=tex}) secara elemen
    demi elemen.
-   Karena yang dihitung adalah selisih X dan Y, hasilnya merupakan
    panjang setiap segmen garis pendek pada kurva.

Rumus jarak dua titik:

\[ d=`\sqrt{(x_2-x_1)^2+(y_2-y_1)^2}`{=tex} \]

### Menghitung jarak kumulatif sepanjang kurva

``` python
distances = np.concatenate(([0], np.cumsum(segment_lengths)))
```

-   `np.cumsum()` menghitung jumlah kumulatif.
-   `np.concatenate()` menggabungkan array.
-   `[0]` ditambahkan sebagai jarak awal sebelum segmen pertama.
-   Hasil `distances` menyimpan jarak sepanjang kurva dari titik awal
    sampai setiap sampel.

``` python
sample_distances = np.arange(PARTICLE_COUNT) * (
    distances[-1] / PARTICLE_COUNT
)
```

-   `np.arange(PARTICLE_COUNT)` membuat indeks partikel.
-   `distances[-1]` mengambil elemen terakhir, yaitu perkiraan panjang
    total kurva.
-   Pembagian dengan `PARTICLE_COUNT` menentukan interval jarak.
-   Perkalian dengan indeks menghasilkan jarak target untuk
    masing-masing partikel.

Pemilihan berdasarkan jarak kumulatif membuat titik lebih merata
sepanjang panjang kurva dibanding mengambil parameter `t` secara
langsung. Hal ini berguna karena kecepatan perubahan posisi kurva
terhadap `t` tidak selalu konstan.

### Mengambil koordinat berdasarkan jarak

``` python
heart_x = np.interp(sample_distances, distances, curve_x)
heart_y = np.interp(sample_distances, distances, curve_y)
```

`np.interp(x, xp, fp)` melakukan interpolasi linear.

-   `sample_distances`: jarak yang ingin dicari.
-   `distances`: posisi jarak yang diketahui.
-   `curve_x` atau `curve_y`: nilai koordinat pada posisi yang
    diketahui.

Hasilnya adalah koordinat X dan Y kurva pada jarak yang dipilih.

### Memusatkan bentuk hati

``` python
heart_x -= (heart_x.max() + heart_x.min()) / 2
heart_y -= (heart_y.max() + heart_y.min()) / 2
```

-   `.max()` mengambil nilai maksimum array.
-   `.min()` mengambil nilai minimum array.
-   Rata-rata nilai maksimum dan minimum menjadi titik tengah rentang.
-   `-=` adalah operator pengurangan sekaligus penugasan.

Operasi ini menggeser pusat rentang X dan Y ke sekitar nol. Tujuannya
agar bentuk hati berada di sekitar pusat sistem koordinat sebelum
ditempatkan pada layar.

### Menggabungkan dan mengatur skala

``` python
return np.column_stack((
    heart_x * 8,
    -heart_y * 7,
    np.random.uniform(-4, 4, PARTICLE_COUNT),
))
```

-   `heart_x * 8`: memperbesar lebar bentuk.
-   `-heart_y * 7`: membalik arah sumbu Y dan memperbesar tinggi.
-   `np.random.uniform(-4, 4, PARTICLE_COUNT)`: memberi variasi
    kedalaman Z kecil agar bentuk memiliki sedikit ketebalan visual.
-   `np.column_stack()` menggabungkan X, Y, dan Z menjadi array
    `(PARTICLE_COUNT, 3)`.

Tanda minus pada Y berkaitan dengan orientasi koordinat. Dalam koordinat
layar komputer, nilai Y yang lebih besar biasanya bergerak ke bawah,
sedangkan dalam koordinat matematis Y positif sering dianggap ke atas.

------------------------------------------------------------------------

## 10. Metode `create_idle()` --- formasi normal

``` python
def create_idle(self):
    return self.create_sphere() * 0.7
```

-   `create_sphere()` membuat bola dengan radius bawaan 125.
-   `* 0.7` mengecilkan seluruh koordinat menjadi 70% ukuran sebelumnya.
-   `return` mengembalikan array target.

Karena seluruh koordinat dikalikan 0,7, radius efektif bola menjadi
sekitar 87,5 satuan.

------------------------------------------------------------------------

## 11. Metode `set_mode()` --- mengganti formasi

``` python
def set_mode(self, mode):
```

Metode ini memilih bentuk target berdasarkan string `mode`.

### Mencegah pengaturan ulang mode yang sama

``` python
if mode == self.current_mode:
    return
```

-   `if` menjalankan blok jika kondisi bernilai benar.
-   `==` membandingkan kesamaan dua nilai; berbeda dari `=`, yang
    melakukan penugasan.
-   Jika mode baru sama dengan mode aktif, `return` menghentikan metode
    tanpa mengubah target.

Pemeriksaan ini menghindari pembuatan ulang formasi jika tidak ada
perubahan mode. Namun, seperti dijelaskan pada konstruktor, pemeriksaan
ini juga menyebabkan target awal tidak dibuat ketika `current_mode`
sudah lebih dulu diset ke `"IDLE"`.

### Mode kepalan tangan

``` python
if mode == "FIST":
    self.targets = self.create_saturn()
```

Jika mode bernilai `"FIST"`, target diganti dengan koordinat badan dan
cincin Saturnus.

### Mode telapak tangan terbuka

``` python
elif mode == "OPEN_PALM":
    self.targets = self.create_explosion()
```

-   `elif` berarti *else if*: kondisi alternatif yang diperiksa jika
    kondisi sebelumnya tidak terpenuhi.
-   Mode ini memilih target radial acak dari `create_explosion()`.

### Mode hati

``` python
elif mode == "HEART":
    self.targets = self.create_heart()
```

Memilih target yang membentuk garis luar hati.

### Mode lainnya

``` python
else:
    self.targets = self.create_idle()
```

Jika mode bukan salah satu dari tiga nama khusus tersebut, sistem
memilih formasi bola kecil. Dengan demikian, `"IDLE"` masuk ke cabang
ini ketika mode sebelumnya berbeda.

### Menyimpan mode baru

``` python
self.current_mode = mode
```

Setelah target dipilih, nama mode aktif diperbarui. Nilai ini dipakai
oleh `update()`, `project_3d()`, dan `draw()`.

**Hal yang perlu diperhatikan:** metode ini tidak memeriksa apakah
`mode` merupakan salah satu string yang valid. Nama lain akan dianggap
sebagai mode normal karena masuk ke `else`.

------------------------------------------------------------------------

## 12. Metode `update()` --- memperbarui gerakan partikel

``` python
def update(self, anchor):
```

Metode ini menjalankan satu langkah simulasi gerakan.

-   `anchor` adalah titik jangkar 2D yang diterima dari bagian program
    lain.
-   Nilainya diharapkan dapat dibongkar menjadi dua angka: koordinat X
    dan Y.
-   Metode ini tidak menggambar apa pun; ia hanya memperbarui data
    posisi dan kecepatan.

### Membongkar koordinat jangkar

``` python
anchor_x, anchor_y = anchor
```

Ini disebut *sequence unpacking*. Dua elemen dari `anchor` dimasukkan ke
dua variabel.

Contoh: jika `anchor = (30, -15)`, maka `anchor_x` menjadi 30 dan
`anchor_y` menjadi -15.

### Menghitung selisih menuju target

``` python
difference = self.targets - self.positions
```

Pengurangan array dilakukan elemen demi elemen.

Untuk satu partikel:

\[ `\Delta `{=tex}x=x\_{target}-x\_{current} \] \[
`\Delta `{=tex}y=y\_{target}-y\_{current} \] \[
`\Delta `{=tex}z=z\_{target}-z\_{current} \]

Hasilnya adalah vektor dari posisi partikel sekarang menuju target.

### Menggeser target dengan anchor

``` python
difference[:, 0] += anchor_x
difference[:, 1] += anchor_y
```

-   `:` berarti memilih semua baris.
-   `0` memilih kolom pertama (X).
-   `1` memilih kolom kedua (Y).
-   `+=` menambahkan nilai ke elemen yang dipilih dan menyimpan hasilnya
    kembali.

Dengan menambahkan anchor ke selisih, target efektif untuk X dan Y
bergeser sesuai posisi jangkar. Z tidak diubah.

Secara matematis, gaya arah X menjadi:

\[ `\Delta `{=tex}x=(x\_{target}-x\_{current})+anchor_x \]

dan Y:

\[ `\Delta `{=tex}y=(y\_{target}-y\_{current})+anchor_y \]

Jadi `anchor` berfungsi sebagai pergeseran formasi pada bidang layar,
bukan sebagai koordinat 3D lengkap.

### Menambahkan percepatan sederhana

``` python
self.velocities += difference * SPRING_STRENGTH
```

-   `difference * SPRING_STRENGTH` menghitung kontribusi tarikan menuju
    target.
-   `+=` menambahkannya ke kecepatan yang sudah ada.
-   `SPRING_STRENGTH` menentukan seberapa kuat partikel dipercepat
    menuju target.

Model sederhananya:

\[ v\_{baru}=v\_{lama}+k(target-posisi) \]

dengan `k` sebagai `SPRING_STRENGTH`.

Ini menyerupai gaya pegas, tetapi bukan simulasi pegas fisika lengkap:
tidak ada massa, satuan waktu eksplisit, atau integrator fisika khusus.

### Menerapkan friksi

``` python
self.velocities *= FRICTION
```

-   `*=` mengalikan nilai lama dengan faktor di kanan dan menyimpan
    hasilnya.
-   Jika `FRICTION` berada di antara 0 dan 1, kecepatan berkurang pada
    setiap pembaruan.
-   Nilai yang lebih dekat ke 1 mempertahankan gerak lebih lama.
-   Nilai yang lebih kecil membuat gerak lebih cepat mereda.

Walaupun namanya `FRICTION`, secara implementasi ini adalah faktor
redaman kecepatan.

### Memperbarui posisi

``` python
self.positions += self.velocities
```

Menambahkan kecepatan ke posisi:

\[ posisi\_{baru}=posisi\_{lama}+kecepatan\_{baru} \]

Karena tidak ada parameter *delta time* (`dt`), perubahan gerak
bergantung pada seberapa sering `update()` dipanggil. Jika frame rate
berubah, kecepatan gerak per detik juga dapat berubah.

### Memutar formasi selain hati

``` python
if self.current_mode != "HEART":
    self.rotation += 0.002
```

-   `!=` berarti tidak sama dengan.
-   Jika mode bukan `"HEART"`, sudut rotasi ditambah 0,002 radian setiap
    pembaruan.
-   Jika mode `"HEART"`, rotasi tidak bertambah agar bentuk hati tetap
    menghadap ke depan.

Nilai `0.002` adalah perubahan sudut per pemanggilan `update()`, bukan
per detik.

------------------------------------------------------------------------

## 13. Metode `project_3d()` --- proyeksi 3D ke 2D

``` python
def project_3d(self):
```

Metode ini mengubah posisi 3D partikel menjadi koordinat layar 2D
menggunakan pendekatan perspektif sederhana. Metode ini mengembalikan
koordinat X layar, Y layar, dan kedalaman.

### Memilih sudut rotasi

``` python
angle = 0 if self.current_mode == "HEART" else self.rotation
```

Ini adalah *conditional expression* atau ekspresi ternary.

Format umumnya:

``` python
nilai_jika_benar if kondisi else nilai_jika_salah
```

Jika mode hati, sudut dipaksa nol. Untuk mode lain, sudut memakai
`self.rotation`.

### Menghitung sinus dan cosinus sudut

``` python
cosine = math.cos(angle)
sine = math.sin(angle)
```

Nilai ini digunakan berulang untuk merotasi seluruh partikel.
Menghitungnya sekali di luar operasi per partikel lebih efisien daripada
menghitungnya berulang di dalam loop.

### Mengambil kolom koordinat

``` python
x = self.positions[:, 0]
y = self.positions[:, 1]
z = self.positions[:, 2]
```

Setiap baris `positions` menyimpan `[x, y, z]`.

-   `[:, 0]`: semua baris, kolom X.
-   `[:, 1]`: semua baris, kolom Y.
-   `[:, 2]`: semua baris, kolom Z.

Hasilnya tiga array 1D yang masing-masing berisi satu koordinat untuk
setiap partikel.

### Rotasi terhadap sumbu Y

``` python
rotated_x = x * cosine - z * sine
rotated_z = x * sine + z * cosine
```

Rumus rotasi terhadap sumbu Y:

\[ x'=x`\cos`{=tex}(`\theta`{=tex})-z`\sin`{=tex}(`\theta`{=tex}) \] \[
z'=x`\sin`{=tex}(`\theta`{=tex})+z`\cos`{=tex}(`\theta`{=tex}) \]

Koordinat Y tidak berubah karena rotasi dilakukan mengelilingi sumbu Y.
Efeknya, objek berputar secara horizontal dalam ruang 3D.

### Menghitung kedalaman

``` python
depth = CAMERA_DISTANCE + rotated_z
```

`CAMERA_DISTANCE` menjadi jarak dasar kamera virtual, lalu koordinat Z
hasil rotasi ditambahkan. Partikel dengan kedalaman lebih besar akan
memiliki nilai `depth` lebih besar.

### Mencegah kedalaman nol atau negatif

``` python
depth = np.maximum(depth, 1)
```

Setiap nilai kedalaman yang lebih kecil dari 1 diganti menjadi 1.

Ini mencegah pembagian dengan nol atau kedalaman negatif saat menghitung
perspektif. Namun, ini adalah pengaman numerik sederhana, bukan
pemotongan (*clipping*) kamera 3D yang lengkap.

### Menghitung skala perspektif

``` python
scale = FIELD_OF_VIEW / depth
```

Skala berbanding terbalik dengan kedalaman:

\[ scale=`\frac{FIELD\_OF\_VIEW}{depth}`{=tex} \]

-   Partikel lebih dekat (depth kecil) mendapat skala lebih besar.
-   Partikel lebih jauh (depth besar) mendapat skala lebih kecil.

`FIELD_OF_VIEW` di sini digunakan sebagai faktor proyeksi/skala.
Implementasi ini bukan perhitungan sudut field-of-view kamera dalam
derajat sebagaimana pada mesin 3D, melainkan konstanta numerik untuk
mengatur besar proyeksi.

### Menghitung posisi horizontal layar

``` python
screen_x = (
    self.width / 2
    + rotated_x * scale
)
```

-   `self.width / 2` adalah titik tengah horizontal layar.
-   `rotated_x * scale` adalah koordinat X yang sudah dipengaruhi
    perspektif.
-   Penjumlahan memindahkan koordinat dari sistem berpusat di origin ke
    sistem koordinat layar.

### Menghitung posisi vertikal layar

``` python
screen_y = (
    self.height / 2
    + y * scale
)
```

Logikanya sama dengan X, tetapi menggunakan tinggi layar dan koordinat
Y.

Perhatikan bahwa kode menggunakan `+ y * scale`. Dalam sistem koordinat
layar Pygame, Y positif mengarah ke bawah. Oleh karena itu, tanda ini
memengaruhi orientasi bentuk dibandingkan sistem koordinat matematika
yang Y positifnya ke atas.

### Mengembalikan hasil proyeksi

``` python
return screen_x, screen_y, depth
```

Mengembalikan tiga array:

1.  `screen_x`: posisi horizontal layar setiap partikel.
2.  `screen_y`: posisi vertikal layar setiap partikel.
3.  `depth`: kedalaman setiap partikel, yang masih dipakai untuk
    menentukan ukuran.

------------------------------------------------------------------------

## 14. Metode `draw()` --- menggambar partikel

``` python
def draw(self, screen):
```

Metode ini menggambar partikel pada objek permukaan Pygame.

-   `screen` biasanya merupakan objek `pygame.Surface`, misalnya layar
    utama yang dibuat dengan `pygame.display.set_mode()`.
-   Metode ini mengasumsikan objek layar sudah dibuat dan siap digambar.

### Memproyeksikan posisi

``` python
screen_x, screen_y, depth = self.project_3d()
```

Memanggil proyeksi 3D dan membongkar tiga array hasilnya ke variabel
masing-masing.

### Mengulang semua partikel

``` python
for index in range(PARTICLE_COUNT):
```

-   `for` membuat perulangan.
-   `range(PARTICLE_COUNT)` menghasilkan indeks dari 0 sampai
    `PARTICLE_COUNT - 1`.
-   `index` menunjukkan partikel yang sedang diproses.

### Mengubah koordinat menjadi integer

``` python
x = int(screen_x[index])
y = int(screen_y[index])
```

-   `screen_x[index]` mengambil posisi X layar partikel ke-`index`.
-   `int()` mengubah nilai menjadi bilangan bulat.
-   Pygame menggunakan koordinat piksel berbentuk bilangan bulat untuk
    menggambar lingkaran.

Konversi `int()` memotong bagian desimal menuju nol, bukan membulatkan
ke bilangan terdekat.

### Memeriksa batas layar

``` python
if (
    x < 0 or x >= self.width
    or y < 0 or y >= self.height
):
    continue
```

Kondisi ini memeriksa apakah titik pusat partikel berada di luar layar.

Operator:

-   `<`: lebih kecil dari.
-   `>=`: lebih besar dari atau sama dengan.
-   `or`: benar jika minimal salah satu kondisi benar.
-   `continue`: melewati sisa isi iterasi saat ini dan lanjut ke
    partikel berikutnya.

Pengecekan ini menghindari pemanggilan fungsi gambar untuk titik pusat
yang berada di luar batas layar. Pengecekan hanya berdasarkan pusat
partikel; sebagian lingkaran yang pusatnya masih di dalam layar dapat
tetap melampaui tepi layar.

### Menghitung skala kedalaman

``` python
scale = FIELD_OF_VIEW / depth[index]
```

Menghitung skala perspektif khusus untuk partikel saat ini. Nilai ini
dipakai untuk menentukan radius lingkaran.

### Menentukan radius lingkaran

``` python
radius = max(
    1,
    min(4, int(2.5 * scale))
)
```

Urutan evaluasinya:

1.  `2.5 * scale` menentukan ukuran dasar berdasarkan perspektif.
2.  `int(...)` mengubahnya menjadi integer.
3.  `min(4, ...)` membatasi ukuran maksimum menjadi 4 piksel.
4.  `max(1, ...)` membatasi ukuran minimum menjadi 1 piksel.

Jadi radius akhir selalu berada dalam rentang 1 sampai 4 piksel.

`max()` dan `min()` di sini adalah fungsi bawaan Python, bukan fungsi
NumPy.

### Memilih warna untuk Saturnus

``` python
if self.current_mode == "FIST":
    if index >= self.saturn_body_count:
        color = PURPLE
    else:
        color = BLUE
```

-   Pemeriksaan pertama memastikan mode sedang `FIST`.
-   `index >= self.saturn_body_count` berarti indeks sudah memasuki
    bagian array cincin.
-   Partikel cincin diberi `PURPLE`.
-   Partikel sebelum batas tersebut diberi `BLUE`.

Pembagian warna ini bekerja karena `create_saturn()` menggabungkan
`body` lebih dahulu dan `ring` setelahnya.

### Warna mode telapak terbuka

``` python
elif self.current_mode == "OPEN_PALM":
    color = CYAN
```

Semua partikel dalam mode `OPEN_PALM` menggunakan warna cyan.

### Warna mode hati

``` python
elif self.current_mode == "HEART":
    color = HEART_PINK
```

Semua partikel dalam mode hati menggunakan warna pink yang ditentukan di
konfigurasi.

### Warna mode normal

``` python
else:
    color = WHITE
```

Mode selain tiga mode khusus memakai warna putih. Ini mencakup mode
`IDLE` dan nama mode tak dikenal.

### Menggambar lingkaran

``` python
pygame.draw.circle(
    screen,
    color,
    (x, y),
    radius
)
```

Fungsi `pygame.draw.circle(surface, color, center, radius)` menggambar
lingkaran pada sebuah `Surface`.

Argumen:

1.  `screen`: permukaan tempat lingkaran digambar.
2.  `color`: warna lingkaran, biasanya tuple RGB atau RGBA.
3.  `(x, y)`: koordinat pusat lingkaran.
4.  `radius`: radius lingkaran dalam piksel.

Tidak ada argumen `width` pada pemanggilan ini, sehingga Pygame
menggambar lingkaran terisi penuh, bukan hanya garis tepinya.

------------------------------------------------------------------------

## 15. Alur kerja seluruh class

Berikut urutan kerja yang dimaksudkan saat aplikasi berjalan:

1.  Program membuat objek `ParticleSystem(width, height)`.
2.  Konstruktor menyiapkan array posisi, kecepatan, target, mode, dan
    rotasi.
3.  Bagian program lain memilih mode dengan memanggil
    `set_mode("FIST")`, `set_mode("OPEN_PALM")`, `set_mode("HEART")`,
    atau `set_mode("IDLE")`.
4.  `set_mode()` membangkitkan koordinat target untuk bentuk yang
    dipilih.
5.  Pada setiap frame, program memanggil `update(anchor)` untuk
    menggerakkan partikel.
6.  Program memanggil `draw(screen)` untuk memproyeksikan dan menggambar
    partikel.
7.  Pygame menampilkan frame yang sudah digambar melalui mekanisme loop
    aplikasi utama.

Contoh pola pemakaian konseptual:

``` python
particle_system = ParticleSystem(screen_width, screen_height)

# Ketika mode berubah:
particle_system.set_mode("HEART")

# Di dalam game loop:
particle_system.update(anchor=(0, 0))
particle_system.draw(screen)
```

Contoh ini hanya menunjukkan pola pemanggilan. Aplikasi lengkap tetap
perlu membuat jendela Pygame, menjalankan event loop, mengatur frame
rate, membersihkan layar sebelum menggambar frame baru, dan menampilkan
hasil frame sesuai struktur program utamanya.

------------------------------------------------------------------------

## 16. Bentuk data dan dimensi array

Dengan `N = PARTICLE_COUNT`, bentuk array utama adalah:

  Atribut            Bentuk Isi
  -------------- ---------- -----------------------
  `positions`      `(N, 3)` Posisi aktual X, Y, Z
  `velocities`     `(N, 3)` Kecepatan X, Y, Z
  `targets`        `(N, 3)` Target X, Y, Z
  `directions`     `(N, 3)` Vektor arah acak
  `screen_x`         `(N,)` Posisi layar X
  `screen_y`         `(N,)` Posisi layar Y
  `depth`            `(N,)` Kedalaman

Tanda `(N,)` berarti array satu dimensi dengan N elemen. Tanda `(N, 3)`
berarti array dua dimensi dengan N baris dan tiga kolom.

### Apa itu broadcasting?

Beberapa operasi seperti:

``` python
directions * distances
```

dapat berjalan meskipun bentuk array adalah `(N, 3)` dan `(N, 1)`. NumPy
menerapkan *broadcasting*: dimensi berukuran 1 dapat diperluas secara
konseptual agar cocok dengan dimensi lain. Hasilnya berbentuk `(N, 3)`.

------------------------------------------------------------------------

## 17. Rumus inti yang digunakan

### Tarikan menuju target

\[ `\Delta `{=tex}= target - posisi \]

\[ v\_{baru}=v\_{lama}+`\Delta `{=tex}`\cdot `{=tex}k \]

### Redaman kecepatan

\[ v\_{baru}=v\_{baru}`\cdot `{=tex}friction \]

### Pembaruan posisi

\[ posisi\_{baru}=posisi\_{lama}+v\_{baru} \]

### Rotasi terhadap sumbu Y

\[ x'=x`\cos`{=tex}(`\theta`{=tex})-z`\sin`{=tex}(`\theta`{=tex}) \]

\[ z'=x`\sin`{=tex}(`\theta`{=tex})+z`\cos`{=tex}(`\theta`{=tex}) \]

### Proyeksi perspektif sederhana

\[ scale=`\frac{F}{depth}`{=tex} \]

\[ screen_x=`\frac{width}{2}`{=tex}+x'`\cdot `{=tex}scale \]

\[ screen_y=`\frac{height}{2}`{=tex}+y`\cdot `{=tex}scale \]

`F` adalah `FIELD_OF_VIEW`, sedangkan `depth` adalah
`CAMERA_DISTANCE + rotated_z` yang dibatasi minimal 1.

------------------------------------------------------------------------

## 18. Temuan teknis dan hal yang perlu diperhatikan

Bagian ini penting agar dokumentasi tidak hanya menjelaskan maksud kode,
tetapi juga membedakan maksud desain dari perilaku aktualnya.

### 18.1 Target awal `IDLE` tidak benar-benar dibuat

Urutan saat ini:

``` python
self.current_mode = "IDLE"
self.set_mode("IDLE")
```

Di dalam `set_mode()` terdapat:

``` python
if mode == self.current_mode:
    return
```

Karena kedua nilainya sama, metode langsung berhenti. `self.targets`
tetap berisi nol dari `np.zeros()`, bukan bola dari `create_idle()`.

**Perbaikan yang disarankan:**

``` python
self.current_mode = None
self.set_mode("IDLE")
```

Dengan begitu, `"IDLE"` berbeda dari `None`, sehingga cabang `else`
dijalankan dan target bola dibuat.

Alternatif lain:

``` python
self.current_mode = "IDLE"
self.targets = self.create_idle()
```

Dalam alternatif kedua, tidak perlu memanggil `set_mode("IDLE")` saat
konstruktor.

### 18.2 `anchor` ditambahkan pada selisih target

Kode menambahkan `anchor_x` dan `anchor_y` ke `difference`, bukan
menggeser `targets` secara permanen. Secara matematis, efeknya adalah
target efektif pada sumbu X dan Y bergeser terhadap anchor setiap kali
update dilakukan.

Ini dapat benar jika anchor memang dimaksudkan sebagai offset pusat
formasi. Namun, nama variabel `anchor` saja belum cukup untuk memastikan
apakah perilaku ini sesuai dengan rancangan aplikasi. Perlu melihat
bagian kode yang menghasilkan nilai anchor.

### 18.3 Gerakan bergantung pada frame rate

`update()` tidak menerima `delta_time`. Karena itu, nilai penambahan
kecepatan dan rotasi diterapkan sekali setiap pemanggilan. Jika game
loop berjalan lebih cepat, simulasi juga berjalan lebih cepat per detik.

Untuk perilaku yang konsisten pada frame rate berbeda, desain dapat
dikembangkan dengan memasukkan `dt` dan menyesuaikan integrasi gerak
terhadap waktu.

### 18.4 `FIELD_OF_VIEW` adalah faktor proyeksi

Walaupun namanya *field of view*, kode menggunakannya langsung sebagai
pembilang `FIELD_OF_VIEW / depth`. Jadi ia bertindak sebagai faktor
skala proyeksi. Jangan menganggap nilainya otomatis merupakan sudut
kamera dalam derajat.

### 18.5 Tidak ada penyortiran berdasarkan kedalaman

Partikel digambar menurut urutan indeks array, bukan dari yang paling
jauh ke yang paling dekat. Karena lingkaran tidak memakai transparansi
dan ukurannya kecil, hal ini mungkin cukup untuk efek visual yang
diinginkan. Untuk objek 3D yang saling menutupi secara realistis,
biasanya diperlukan pengurutan kedalaman atau *depth buffer*.

### 18.6 Pemeriksaan batas hanya memeriksa pusat

Kode melewati partikel jika pusatnya berada di luar layar. Lingkaran
yang pusatnya masih di dalam layar dapat sedikit terpotong oleh tepi
layar. Ini umumnya tidak menjadi masalah untuk partikel kecil.

### 18.7 Mode tidak dikenal dianggap `IDLE` secara visual

Jika `set_mode()` menerima string yang tidak dikenal, target akan dibuat
menggunakan `create_idle()`. Pada `draw()`, warna juga jatuh ke `WHITE`.
Namun `current_mode` tetap menyimpan string yang tidak dikenal itu.

### 18.8 Atribut `saturn_body_count` dibuat saat Saturnus dibuat

`draw()` membaca `self.saturn_body_count` ketika mode `FIST`. Atribut
ini baru dibuat di `create_saturn()`. Dalam alur normal, pemanggilan
`set_mode("FIST")` membuat atribut tersebut sebelum `draw()` memakai
mode `FIST`. Hindari mengubah `current_mode` secara manual menjadi
`"FIST"` tanpa memanggil `set_mode()`.

### 18.9 Posisi awal acak dan target tidak sama

Partikel dimulai pada posisi acak, sedangkan target formasi dibuat
terpisah. Gerakan menuju formasi muncul secara bertahap dari selisih
posisi terhadap target. Jika target awal masih nol akibat masalah
inisialisasi di atas, partikel justru bergerak menuju sekitar origin
sampai mode diganti.

------------------------------------------------------------------------

## 19. Glosarium kata kunci dan operator Python

  -----------------------------------------------------------------------
  Kata kunci / simbol                 Makna
  ----------------------------------- -----------------------------------
  `import`                            Memuat modul

  `from ... import ...`               Mengambil nama tertentu dari modul

  `as`                                Memberi alias

  `class`                             Mendefinisikan class

  `def`                               Mendefinisikan fungsi atau metode

  `self`                              Referensi ke objek saat ini; secara
                                      teknis nama parameter biasa yang
                                      mengikuti konvensi

  `return`                            Mengakhiri fungsi dan mengembalikan
                                      nilai

  `if`                                Percabangan berdasarkan kondisi

  `elif`                              Kondisi alternatif

  `else`                              Cabang jika kondisi sebelumnya
                                      tidak terpenuhi

  `for`                               Perulangan

  `in`                                Mengambil elemen dari iterable atau
                                      menguji keanggotaan

  `continue`                          Melanjutkan ke iterasi berikutnya

  `=`                                 Penugasan

  `==`                                Perbandingan sama dengan

  `!=`                                Perbandingan tidak sama dengan

  `<`                                 Lebih kecil dari

  `>=`                                Lebih besar dari atau sama dengan

  `+`                                 Penjumlahan

  `-`                                 Pengurangan atau tanda negatif

  `*`                                 Perkalian

  `/`                                 Pembagian biasa

  `//`                                Pembagian bulat ke bawah

  `**`                                Pangkat

  `+=`                                Tambah lalu simpan kembali

  `-=`                                Kurang lalu simpan kembali

  `*=`                                Kali lalu simpan kembali

  `:`                                 Membuka blok atau memisahkan bagian
                                      indeks

  `()`                                Pemanggilan fungsi, pengelompokan
                                      ekspresi, atau tuple

  `[]`                                Membuat list atau
                                      mengakses/mengiris elemen

  `.`                                 Mengakses atribut atau metode

  `,`                                 Memisahkan argumen atau elemen

  `#`                                 Memulai komentar satu baris

  `None`                              Nilai khusus yang menandakan
                                      ketiadaan nilai

  `True` / `False`                    Nilai boolean

  `self.positions[:, 0]`              Semua baris dari kolom pertama

  `array[-1]`                         Elemen terakhir array

  `array[start:end]`                  Irisan dari `start` sampai sebelum
                                      `end`
  -----------------------------------------------------------------------

### Perbedaan fungsi bawaan Python dan fungsi library

**Bawaan Python** pada kode ini antara lain `int()`, `max()`, `min()`,
`range()`.

**Dari NumPy** antara lain `np.zeros()`, `np.empty()`, `np.arange()`,
`np.column_stack()`, `np.vstack()`, `np.linalg.norm()`, `np.maximum()`,
`np.random.uniform()`, `np.random.normal()`, `np.sqrt()`, `np.sin()`,
`np.cos()`, `np.diff()`, `np.hypot()`, `np.cumsum()`,
`np.concatenate()`, `np.linspace()`, dan `np.interp()`.

**Dari modul `math`** antara lain `math.pi`, `math.sqrt()`,
`math.sin()`, `math.cos()`, dan `math.radians()`.

**Dari Pygame** yang digunakan di sini adalah `pygame.draw.circle()`.

------------------------------------------------------------------------

## 20. Kesimpulan

`ParticleSystem` menggabungkan beberapa konsep pemrograman dan
matematika:

1.  **OOP (Object-Oriented Programming):** class, objek, atribut,
    konstruktor, dan metode.
2.  **Array numerik:** NumPy menyimpan koordinat, kecepatan, dan target
    dalam array dua dimensi.
3.  **Geometri 3D:** bola Fibonacci, koordinat polar, vektor arah, dan
    rotasi.
4.  **Interpolasi:** titik hati dipilih berdasarkan jarak sepanjang
    kurva agar distribusinya lebih merata.
5.  **Simulasi gerak:** partikel dipercepat menuju target dan
    kecepatannya diredam.
6.  **Proyeksi perspektif:** koordinat 3D diubah menjadi posisi dan
    ukuran 2D.
7.  **Rendering 2D:** Pygame menggambar setiap partikel sebagai
    lingkaran.

Secara keseluruhan, class ini bertugas mengubah sekumpulan titik menjadi
berbagai formasi visual yang dapat berubah secara halus. Bagian yang
paling penting untuk dipahami adalah hubungan `targets` → `update()` →
`project_3d()` → `draw()`: target menentukan bentuk, update menggerakkan
partikel, proyeksi menentukan letak di layar, dan draw menampilkan
hasilnya.
