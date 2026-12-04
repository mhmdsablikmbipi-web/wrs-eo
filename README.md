# Website PT. Wahana Rezeki Sempurna (statis)

Isi website ada di `konten.py`, tampilan di `assets/style.css`, foto asli di folder `foto/`.
Folder `docs/` adalah hasil jadi yang dipublikasikan GitHub Pages. Jangan diedit langsung,
karena akan ditimpa setiap kali `build.py` dijalankan.

## Mengubah isi website
1. Edit `konten.py` (teks, daftar mal, kontak, nomor WhatsApp) atau ganti foto di folder `foto/`.
2. Jalankan `python build.py`. Untuk melihat hasilnya di komputer: `python build.py --serve`, lalu buka http://localhost:8000.
3. Commit dan push ke GitHub. Website ikut diperbarui dalam beberapa menit.

Pertama kali: `pip install -r requirements.txt`.

## Memasang di GitHub Pages
1. Buat repository baru di GitHub, lalu unggah seluruh isi folder ini (termasuk folder `docs/`).
2. Di GitHub: Settings > Pages > Build and deployment > Source: Deploy from a branch.
3. Pilih Branch: `main`, folder: `/docs`, lalu Save.
4. Alamat website muncul di halaman yang sama, biasanya `https://NAMAANDA.github.io/NAMA-REPO/`.
5. Isi `SITE_URL` di `konten.py` dengan alamat itu, jalankan `python build.py` lagi, lalu push. Ini membuat sitemap untuk Google.

## Domain sendiri (opsional)
Di Settings > Pages > Custom domain, isi domain Anda. GitHub membuat file `docs/CNAME`; file ini aman dari build berikutnya.
Lalu atur DNS di registrar sesuai petunjuk GitHub dan aktifkan Enforce HTTPS.

## Animasi dan interaksi
Website memakai animasi ringan tanpa library tambahan: bagian yang muncul perlahan saat di-scroll,
angka yang menghitung naik, navbar yang mengecil saat digulir dan hamburger di HP, tombol WhatsApp
melayang, dan foto yang bisa diklik untuk diperbesar (geser dengan tombol panah atau usap di HP).
Semua animasi otomatis mati bagi pengunjung yang mengaktifkan pengaturan "kurangi gerakan".

Kode animasi ada di bagian paling bawah `assets/style.css` dan di `assets/app.js`.

### Angka di bawah hero (Home)
Secara bawaan angkanya dihitung otomatis: tahun pengalaman (tahun sekarang dikurangi 2003),
jumlah mal di daftar, dan jumlah jenis event. Untuk mengubahnya, tambahkan ke `konten.py` (opsional):

    TAHUN_BERDIRI = 2003
    STATISTIK = [            # (angka, akhiran, label)
        (23, "", "tahun pengalaman"),
        (107, "", "lokasi mal mitra"),
        (4, "", "jenis event andalan"),
    ]

Kalau `STATISTIK` tidak ditulis, angka bawaan dipakai.

## Dua bahasa (Indonesia dan Inggris)
Website punya dua versi: Indonesia di alamat utama dan Inggris di `/en/`. Tombol **ID | EN** di navbar
memindahkan pengunjung ke halaman yang sama dalam bahasa lain.

- Teks bahasa Indonesia: `konten.py` (seperti biasa).
- Teks bahasa Inggris: `konten_en.py`. File ini hanya berisi teks yang perlu diterjemahkan. Daftar mal, kontak,
  sosial media, nomor WhatsApp, dan nama file foto diambil otomatis dari `konten.py`, jadi tidak perlu ditulis dua kali.
- Kalau teks Indonesia diubah, ubah juga terjemahannya di `konten_en.py`.
- Label tombol dan form (di luar konten) ada di `build.py`, pada kamus `UI`.
- Tidak ingin versi Inggris? Hapus `konten_en.py`, lalu jalankan `python build.py`. Tombol bahasa otomatis hilang.
- Setelah `SITE_URL` diisi di `konten.py`, build ikut membuat tag `hreflang` dan sitemap untuk kedua bahasa.

## Video YouTube
Video ada di bagian paling bawah Home, diatur di `video.py`.

- **Otomatis (bawaan):** pemutar selalu memuat video **terbaru** dari kanal "WRS EO OFFICIAL" (@wrseo3919). Begitu WRS mengunggah video baru ke YouTube, video itu muncul sendiri di website, tanpa edit dan tanpa build ulang. Caranya lewat daftar putar "upload" kanal, dari `KANAL_ID` di `video.py`. Ubah `VIDEO_TERBARU_OTOMATIS` menjadi `False` untuk mematikannya.
- **Video pilihan (opsional):** tempel link video tertentu di daftar `VIDEO`, misalnya aftermovie event besar. Pemutarnya baru dimuat saat gambar diklik.

Kalau pemutar otomatis kosong, kemungkinan kanal membatasi penyematan; pengunjung tetap bisa membuka kanal lewat tautan di bawah pemutar.

## Halaman Portofolio dan layanan EO & Promotion
Halaman **Portofolio** muncul otomatis di menu (setelah Event Terbaru), dalam dua bahasa. Isinya: angka rekam jejak, enam layanan Event Organizer dan Promotion, galeri foto berfilter jenis event (klik untuk memperbesar), event terbaru, industri yang dilayani, jejak lokasi per wilayah, perjalanan WRS, dan video terbaru. Beranda juga punya bagian "Layanan Event Organizer & Promotion" dan label "Event Organizer & Promotion" di atas judul hero.

- **Galeri** terisi otomatis dari foto jenis event (`EVENT_TIPE`) dan foto dokumentasi di folder `update/`. Tidak ada yang perlu diisi manual.
- **Layanan, industri, perjalanan** punya teks bawaan di `build.py`. Untuk menggantinya, tambahkan di `konten.py` salah satu dari `LAYANAN`, `INDUSTRI`, `PERJALANAN`. Contoh:

```python
LAYANAN = {
    "id": [("pameran", "Pameran di mal", "Penjelasan singkat."), ...],
    "en": [("pameran", "Mall exhibitions", "Short description."), ...],
}
INDUSTRI = {"id": ["Otomotif", "Properti"], "en": ["Automotive", "Property"]}
```
Ikon yang tersedia: `pameran`, `promosi`, `space`, `bazaar`, `kamera`, `chat`, `award`, `pin`, `grafik`, `cek`, `naik`. Tulis `{n}` di teks untuk jumlah mal mitra otomatis.

## Update event mingguan (halaman Event Terbaru)
Di bagian atas halaman Event Terbaru ada daftar **Update event terbaru**: tiap event punya periode, mal, kota,
penjelasan, dan foto dokumentasi. Ada filter jenis event (otomotif, bazaar, dst.), status otomatis
(Akan datang / Sedang berlangsung / Selesai, mengikuti tanggal hari ini di perangkat pengunjung), dan tombol
"Tampilkan event sebelumnya" kalau event sudah banyak. Foto diklik untuk diperbesar dan digeser per event.

**Satu event = satu folder di `update/`**, berisi `info.txt` dan foto-foto. Tanpa coding:

    update/
      2026-09-28_ambassador-mall/
        info.txt
        01.jpg  02.jpg  03.jpg ...

Isi `info.txt`:

    judul: Event Ambassador
    kategori: otomotif
    mal: Mall Ambassador
    kota: Jakarta Selatan
    periode: 28 September sd 4 Oktober 2026
    deskripsi: Pameran otomotif di Mall Ambassador ...

- Template ada di `update/_TEMPLATE/`. Folder berawalan `_` diabaikan (cocok untuk template atau draf).
- Penulisan periode fleksibel: `28 September sd 4 Oktober 2026`, `28-09-2026 s/d 04-10-2026`, `12 Oktober 2026` (satu hari).
- Foto: JPG, PNG, atau WebP (HEIC bila `pip install pillow-heif`). Nama file bebas, urutan mengikuti nama file.
  Foto dari HP otomatis ditegakkan dan dikecilkan; tidak perlu diedit dulu.
- Versi Inggris opsional: `judul_en:` dan `deskripsi_en:`.
- Setelah `python build.py`, pesan `PERHATIAN:` di layar menjelaskan folder yang dilewati dan alasannya.
- Panduan untuk staf (bahasa awam) ada di `update/PANDUAN-STAF.txt`.
- Opsional di `konten.py`: `UPDATE_PER_HALAMAN = 6` (jumlah event per tampilan) dan `UPDATE_FOTO_TAMPIL = 6` (foto yang langsung tampil per event).
- **Daftar update event yang ringkas:** bila event lebih dari `UPDATE_RINGKAS_MULAI` (bawaan 3), daftar tampil sebagai satu baris per event
  (foto kecil, judul, tanggal, mal, status). Hanya event terbaru yang langsung terbuka; baris lain diklik untuk membuka deskripsi dan foto.
  Baris tampil 5 dulu, lalu tombol "Tampilkan event sebelumnya" memuat 5 berikutnya, jadi halaman tidak panjang berapa pun jumlah event.
  Saringan jenis event muncul saat event lebih dari 6, dan kolom cari + saringan status muncul saat event lebih dari 10. Tidak ada batas jumlah event di kode.
  Pengaturan opsional di `konten.py`: `UPDATE_RINGKAS_MULAI = 3`, `UPDATE_PER_HALAMAN_RINGKAS = 5`, `UPDATE_TERBUKA = 1` (0 = semua baris tertutup),
  `UPDATE_FOTO_TAMPIL_RINGKAS = 3` (foto yang langsung tampil di baris terbuka), `UPDATE_FILTER_MULAI = 6`, `UPDATE_CARI_MULAI = 10`.

### Staf mengunggah lewat GitHub, website memperbarui diri
File `.github/workflows/build.yml` menjalankan `python build.py` otomatis setiap ada perubahan di repository
(selain di folder `docs/`), lalu menyimpan hasilnya ke `docs/`. Jadi staf cukup menyeret folder event ke
`update/` lewat situs github.com, tanpa Python dan tanpa Git. Syaratnya:
1. Staf ditambahkan sebagai kolaborator: Settings > Collaborators (hak akses Write).
2. Di GitHub: Settings > Actions > General > Workflow permissions, pilih "Read and write permissions".
3. Sebelum `git push` dari komputer Anda, jalankan `git pull` dulu, karena robot GitHub ikut menyimpan perubahan ke `docs/`.

## Beranda yang lebih hidup
Beranda memakai pola yang umum di situs event organizer profesional: hero dengan foto yang bergantian pelan,
teks berjalan, penghitung angka, kartu spesialisasi bergambar, update event terbaru, alasan memilih WRS,
alur kerja sama, baris mal mitra yang bergerak, galeri, video, dan ajakan kontak di akhir.
Bilah emas tipis di atas layar menunjukkan seberapa jauh halaman sudah digulir.

Yang bisa Anda atur:
- **Foto hero:** otomatis memakai 5 foto pertama dari `GALERI_HOME`. Untuk memilih sendiri, tambahkan di `konten.py`:
  `HERO_FOTO = ["otomotif-1.png", "bazaar-2.png", ...]`
- **Kenapa memilih WRS dan Alur kerja sama:** teks bawaannya ada di `build.py` (kamus `BERANDA`, bahasa Indonesia dan Inggris).
  Untuk menggantinya tanpa menyentuh `build.py`, tambahkan `ALASAN` atau `ALUR` di `konten.py` (dan `konten_en.py`):
  `ALASAN = [("award", "Judul", "Penjelasan"), ...]` (ikon: award, pin, grafik, cek, naik, chat)
  `ALUR = [("Judul langkah", "Penjelasan"), ...]`
- **Teks berjalan** memakai nama keempat jenis event, tahun berdiri, jumlah mal, dan konsultasi gratis.
- **Mal mitra** memakai nama-nama mal dari daftar `MAL` secara otomatis.
- Kartu **Update event terbaru** di beranda mengambil 3 event terbaru dari folder `update/`; bagian ini hilang bila folder kosong.

## Efek 3D dan interaksi (seluruh website)
- **Logo koin emas 3D di hero:** miring mengikuti kursor, bergoyang pelan saat kursor diam atau di layar sentuh,
  dan berputar 360 derajat kalau diklik atau diketuk. Tepinya tebal dan ada kilau yang bergeser mengikuti kemiringan.
- **Cahaya dan partikel emas** di hero, kepala setiap halaman, dan ajakan akhir. Cahayanya mengikuti kursor,
  partikelnya menghindari kursor.
- **Kartu miring 3D** dengan kilau yang mengikuti kursor (spesialisasi, kenapa memilih WRS, visi, update event),
  **tombol magnetik** yang sedikit tertarik ke kursor, dan **parallax** pada latar hero serta foto kartu spesialisasi.
- **Kilau emas yang melintas di judul**, garis emas yang memanjang di bawah judul bagian, dan logo di navbar yang
  berputar saat disentuh kursor.
- **Transisi halus antarhalaman** (browser yang mendukung; yang lain berpindah seperti biasa).
- Semua efek mati otomatis bagi pengunjung yang mengaktifkan "kurangi gerakan". Efek kursor hanya aktif untuk mouse;
  di HP, koin tetap bergoyang dan bisa diketuk. Efek yang tidak terlihat di layar dihentikan agar hemat baterai.
- Kode efek ada di bagian paling bawah `assets/style.css` dan di `assets/app.js` (bagian "efek 3D dan interaksi kursor").
  Mau mengurangi? Hapus bagian efek yang tidak diinginkan, misalnya kanvas partikel, tanpa memengaruhi isi website.

## Halaman Lokasi, Event, dan Contact yang lebih hidup
**Lokasi Mal**
- **Peta interaktif** (Leaflet + peta OpenStreetMap, file Leaflet disimpan lokal di `assets/vendor/leaflet/`).
  Penanda menunjukkan **area/kota**, bukan titik persis tiap mal: angka di penanda adalah jumlah mal di area itu.
  Penanda yang berdekatan otomatis menggabung (warna maroon) dan memecah saat peta diperbesar. Klik penanda untuk
  melihat daftar mal, lalu klik nama mal untuk membuka lokasi persisnya di Google Maps.
- Pencarian dan chip wilayah (Semua / Jabodetabek / Luar kota) ikut menyaring penanda di peta.
  Tombol "Lihat di peta" di setiap kelompok mal menerbangkan peta ke area itu.
- Data area dan koordinat ada di `peta.py`. Menambah mal baru di `konten.py` biasanya tidak perlu mengubah `peta.py`
  selama nama mal atau kelompoknya mengandung nama kota yang sudah ada. Untuk kota baru, tambahkan di `AREA` dan `ATURAN`.
  Koordinat di `peta.py` adalah titik pusat kota yang dibulatkan; periksa di Google Maps bila ingin lebih presisi.
- Peta memakai gambar peta dari openstreetmap.org (dengan atribusi). Itu layak untuk lalu lintas website company profile,
  tetapi kalau pengunjung nanti sangat banyak, pertimbangkan penyedia peta berlangganan.

**Event Terbaru**
- Update event tampil sebagai **garis waktu** (titik hijau berdenyut = sedang berlangsung).
- Bagian "Jenis event WRS" punya **navigasi samping** yang menandai bagian yang sedang dibaca (di HP berupa tab yang bisa digeser),
  dan nomor besar 01 sampai 04 di setiap artikel.

**Contact**
- Kartu kontak (WhatsApp, telepon, email, kantor pusat, sosial media) dengan tombol **Salin** dan **Petunjuk arah**.
- Formulir memakai **pilihan kebutuhan berbentuk chip**, dan setelah dikirim tampil tautan cadangan kalau WhatsApp tidak terbuka.
- **FAQ** yang bisa dibuka-tutup. Teks bawaan ada di `build.py` (kamus `FAQ`, bahasa Indonesia dan Inggris);
  untuk menggantinya, tambahkan `FAQ = [("Pertanyaan", "Jawaban"), ...]` di `konten.py` (dan `konten_en.py`).

**Semua halaman**
- Footer lengkap (profil singkat, menu, kontak, sosial media), tombol kembali ke atas, dan chip ringkasan di kepala setiap halaman.

## Panel admin: event, portofolio, galeri foto, dan Instagram mal langsung dari website

Alamat: `alamat-website/admin.html` (tidak ada di menu, tidak diindeks Google). Panduan lengkap untuk staf ada di
`update/PANDUAN-ADMIN.txt`.

- "Login" memakai kunci akses GitHub (fine-grained token, izin Contents: Read and write), bukan username/password,
  karena GitHub Pages tidak punya server. Panel berjalan di browser dan memanggil API GitHub langsung.
- Panel membuat/mengubah folder `update/<tanggal_mal>/` (event) dan `portofolio/<tanggal_nama>/` (proyek), memuat
  `info.txt` + foto dalam satu commit. GitHub Actions lalu membangun ulang website seperti biasa.
- Foto dikecilkan di browser (maks 1800 px, JPEG) dan data GPS-nya terbuang.
- Menu panel: Ringkasan (dashboard), Event, Portofolio, Galeri kegiatan, Galeri portofolio, Instagram mal.
- **Galeri kegiatan** (marquee beranda) dan **Galeri portofolio**: admin bisa menambah, mengganti, menghapus, mengurutkan
  (seret atau tombol panah), memberi keterangan ID/EN, dan menyembunyikan foto otomatis. Disimpan di `data/galeri.json`;
  foto unggahan di `galeri/kegiatan/` dan `galeri/portofolio/`. Kalau `data/galeri.json` tidak ada, beranda memakai
  `GALERI_HOME` di konten.py seperti biasa.
- **Instagram per mal**: `data/instagram.json` berbentuk `{"Nama Mal": ["https://www.instagram.com/p/...", ...]}`.
  Tautan valid (p, reel, tv) menjadi tombol "Lihat di Instagram" di kartu mal pada halaman Lokasi Mal, plus saringan
  "Ada Instagram". Tautan tidak valid dilewati dengan peringatan saat build.
- Folder `portofolio/` juga bisa diisi manual lewat GitHub (lihat `portofolio/_TEMPLATE/info.txt`).
  Hasilnya tampil di bagian "Proyek terbaru" pada halaman Portofolio (portofolio.html).
- Pengaturan opsional di `konten.py`: `ADMIN_AKTIF = False` (matikan panel), `ADMIN_REPO = "pemilik/nama"`
  (kalau website tidak di alamat github.io), `PROYEK_MAKS = 12` (jumlah proyek tampil).
- Keamanan: panel memakai Content-Security-Policy ketat (script hanya dari situs sendiri, koneksi hanya ke
  api.github.com), semua teks ditulis lewat `textContent`, kunci disimpan di sessionStorage (localStorage hanya jika
  "Ingat di perangkat ini" dicentang). Siapa pun yang memegang kunci bisa mengubah isi repo, jadi cabut kunci yang hilang.

## Sistem desain (konsistensi seluruh halaman)

Semua halaman memakai satu set aturan yang tertulis di bagian paling atas dan paling bawah `assets/style.css`
(cari tulisan `SISTEM DESAIN`). Untuk mengubah tampilan di seluruh website, cukup ubah nilai di blok `:root` paling atas.

| Hal | Aturan |
| --- | --- |
| Font | Fraunces untuk judul, Instrument Sans untuk isi. Tidak ada font lain. |
| Judul bagian (h2) | `--t-h2`, sama di semua halaman |
| Judul kartu (h3) | `--t-h3` (1.15rem) |
| Isi teks / isi kartu / keterangan | 1rem / .95rem / .85rem |
| Jarak antar bagian | `--sec-y`, judul ke isi `--gap-head` |
| Sudut | 12px (tile kecil), 16px (foto), 20px (kartu) |
| Foto kartu dan galeri | rasio 4:3, `object-fit: cover`, tanpa bayangan diam |

Aturan penulisan: jangan memberi `style="padding..."` atau `style="margin..."` langsung di `build.py`.
Atur jarak lewat CSS supaya halaman baru otomatis ikut irama yang sama.

## Sentuhan akhir (tampil sebagai company profile profesional)

- **Pratinjau saat link dibagikan:** `build.py` membuat gambar `images/share.jpg` (1200x630: foto event, logo, nama perusahaan) otomatis,
  dipakai WhatsApp, LinkedIn, Facebook, dan Twitter/X. Semua halaman juga punya `theme-color` (warna bilah browser di HP).
- **SEO teknis:** aktif karena `SITE_URL` di `konten.py` diisi. Ikut dibuat: `sitemap.xml`, `robots.txt`, alamat resmi (canonical),
  versi bahasa (hreflang), dan data terstruktur Organization di semua halaman. **Kalau pindah ke domain sendiri (misalnya `https://wrs-eo.com/`),
  cukup ganti `SITE_URL`.**
- **404.html:** halaman "tidak ditemukan" bermerek dengan tombol ke beranda dan WhatsApp (dibuat bila `SITE_URL` diisi).
- **Ajakan di akhir halaman Lokasi Mal:** bagian "Siap tampil di mal?" dengan tombol WhatsApp dan Konsultasi gratis, sama seperti Beranda dan Portofolio.
- **Pil "Update terbaru" di beranda:** menampilkan event terbaru dan statusnya (Sedang berlangsung, Akan datang, atau Update terbaru), tautannya
  langsung membuka event itu di halaman Event Terbaru. Isinya mengikuti folder `update/` atau panel admin, tanpa pengaturan tambahan.
- **Footer:** ikon YouTube, Instagram, TikTok, dan tombol "Konsultasi via WhatsApp".
- **Aksesibilitas:** tautan "Lewati ke konten utama" untuk pengguna keyboard dan pembaca layar.
