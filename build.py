"""
Pembuat website statis WRS (Indonesia + Inggris).

Cara pakai:
    pip install -r requirements.txt     (sekali saja)
    python build.py                     (setiap selesai mengedit konten)
    python build.py --serve             (bangun lalu buka di http://localhost:8000)

Yang diedit:
    konten.py     teks bahasa Indonesia, daftar mal, kontak, nama file foto
    konten_en.py  teks bahasa Inggris (hanya bagian yang perlu diterjemahkan)
    video.py      daftar video dari kanal YouTube WRS
    assets/       tampilan (style.css) dan interaksi (app.js)

Hasil build ada di folder docs/ (folder inilah yang dipublikasikan GitHub Pages):
    docs/index.html ...        versi Indonesia
    docs/en/index.html ...     versi Inggris
"""

import hashlib
import json
import re
import shutil
import sys
from datetime import date, datetime
from html import escape
from pathlib import Path
from urllib.parse import quote_plus

from PIL import Image, ImageOps

try:  # foto iPhone berformat HEIC (opsional): pip install pillow-heif
    import pillow_heif
    pillow_heif.register_heif_opener()
except Exception:
    pass

import konten as KID

try:  # versi Inggris bersifat opsional: hapus konten_en.py kalau tidak diperlukan
    import konten_en as KEN
except ImportError:
    KEN = None
try:  # data peta bersifat opsional (tanpa peta.py, halaman Lokasi tampil tanpa peta)
    import peta as PT
except ImportError:
    PT = None
try:  # video bersifat opsional
    import video as V
except ImportError:
    V = None

BASE = Path(__file__).resolve().parent
OUT = BASE / "docs"
IMG = OUT / "images"

FOLDER_UPDATE = BASE / "update"   # satu folder per event: info.txt + foto-foto dokumentasi
FOLDER_PORTO = BASE / "portofolio"   # satu folder per proyek portofolio terbaru: info.txt + foto
FOLDER_DATA = BASE / "data"          # data yang diatur dari Panel Admin: galeri.json, instagram.json
FOLDER_GALERI = BASE / "galeri"      # foto galeri yang diunggah lewat Panel Admin (kegiatan/ dan portofolio/)
EKSTENSI_FOTO = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".heic", ".heif"}
FILE = {"home": "index.html", "event": "event.html", "portofolio": "portofolio.html", "lokasi": "lokasi.html", "kontak": "kontak.html"}
BAGIAN_BERANDA: dict = {}   # (tidak dipakai lagi) Portofolio punya halaman sendiri: portofolio.html
SITE = (KID.SITE_URL.rstrip("/") + "/") if KID.SITE_URL else ""
# Panel admin (docs/admin.html). Bisa diatur lewat konten.py: ADMIN_AKTIF = False untuk mematikan,
# ADMIN_REPO = "pemilik/nama-repo" kalau website tidak berada di alamat github.io.
ADMIN_AKTIF = bool(getattr(KID, "ADMIN_AKTIF", True))
ADMIN_REPO = str(getattr(KID, "ADMIN_REPO", "mhmdsablikmbipi-web/wrs-static"))

# =============================================================================
# TEKS ANTARMUKA (di luar konten.py): label tombol, form, dan sebagainya
# =============================================================================

UI = {
    "id": {
        "bahasa": "Bahasa",
        "buka_menu": "Buka menu",
        "chat_wa": "Chat WhatsApp",
        "taruh_foto": "Taruh foto di",
        "visi_misi": "Visi dan misi",
        "visi": "Visi",
        "misi": "Misi",
        "st_tahun": "tahun pengalaman",
        "st_mal": "lokasi mal mitra",
        "st_event": "jenis event andalan",
        "video_judul": "Video terbaru WRS",
        "putar": "Putar video",
        "tonton": "Tonton di YouTube",
        "lokasi_judul": "Lokasi mal mitra WRS",
        "lokasi_sub": "{total} lokasi proyek WRS. Klik nama mal untuk membuka Google Maps.",
        "lokasi_meta": "{total} lokasi mal mitra WRS di Jabodetabek dan kota-kota besar Indonesia.",
        "cari_label": "Cari mal atau wilayah",
        "cari_hint": "Contoh: Season City atau Tangerang",
        "jumlah": "{total} lokasi",
        "jumlah_saring": "{n} dari {total} lokasi",
        "kosong": "Mal tidak ditemukan. Coba kata kunci lain.",
        "alamat": "Alamat kantor pusat",
        "telepon": "Telepon",
        "email": "Email",
        "sosmed": "Sosial media",
        "btn_wa": "Chat via WhatsApp",
        "btn_maps": "Buka di Google Maps",
        "peta": "Peta kantor pusat WRS",
        "form_judul": "Kirim pesan lewat WhatsApp",
        "f_nama": "Nama",
        "f_usaha": "Nama usaha (boleh dikosongkan)",
        "f_butuh": "Kebutuhan",
        "f_pesan": "Pesan",
        "f_kirim": "Kirim lewat WhatsApp",
        "opsi": ["Sewa space di mal", "Pameran otomotif", "Pameran multi produk",
                 "Pameran furniture", "Bazaar", "Konsultasi strategi gratis"],
        "lb_tutup": "Tutup",
        "lb_sebelum": "Foto sebelumnya",
        "lb_sesudah": "Foto berikutnya",
        "lb_label": "Tampilan foto",
        "upd_judul": "Update event terbaru",
        "upd_sub": "Jadwal dan dokumentasi pameran WRS dari minggu ke minggu di berbagai mal.",
        "jenis_judul": "Jenis event WRS",
        "semua": "Semua",
        "filter": "Saring berdasarkan jenis event",
        "st_akan": "Akan datang",
        "st_jalan": "Sedang berlangsung",
        "st_selesai": "Selesai",
        "lagi": "Tampilkan event sebelumnya",
        "cari": "Cari event atau nama mal…",
        "cari_label": "Cari event",
        "hasil": "Menampilkan {a} dari {b} event",
        "kosong_cari": "Tidak ada event yang cocok. Coba kata kunci atau saringan lain.",
        "filter_status": "Saring berdasarkan status",
        "foto_lihat": "Lihat semua foto ({n})",
        "foto_tutup": "Tampilkan lebih sedikit",
        "foto_segera": "Foto dokumentasi segera hadir.",
        "scroll": "Gulir",
        "tk_sejak": "Sejak 2003",
        "tk_mal": "{total} mal mitra",
        "tk_konsul": "Konsultasi strategi gratis",
        "spes_judul": "Spesialisasi kami",
        "spes_sub": "Empat jenis event yang rutin kami selenggarakan di mal mitra.",
        "baca": "Baca selengkapnya",
        "upd_home_sub": "Pameran yang sedang dan baru berlangsung di mal mitra kami.",
        "lihat_update": "Lihat semua update event",
        "alasan_judul": "Kenapa memilih WRS",
        "alur_judul": "Alur kerja sama",
        "mitra_judul": "Mal mitra kami",
        "lihat_lokasi": "Lihat semua lokasi mal",
        "cta_judul": "Siap tampil di mal?",
        "cta_sub": "Ceritakan kebutuhan Anda. Konsultasi strategi dari tim WRS tanpa biaya.",
        "chip_gratis": "Konsultasi strategi gratis",
        "chip_wa": "Balasan lewat WhatsApp",
        "chip_event": "{n} jenis event",
        "chip_area": "{n} area dan kota",
        "chip_lokasi": "{n} lokasi mal",
        "chip_update": "{n} update event",
        "chip_berkala": "Diperbarui berkala",
        "jenis_nav": "Jenis event",
        "peta_judul": "Peta sebaran mal",
        "peta_catatan": "Penanda menunjukkan area (kota atau wilayah), bukan titik persis tiap mal. Klik penanda untuk melihat daftar mal, lalu buka lokasi persisnya di Google Maps.",
        "peta_semua": "Lihat semua area",
        "ke_peta": "Lihat di peta",
        "peta_gagal": "Peta tidak dapat dimuat. Gunakan daftar mal di bawah.",
        "wilayah_semua": "Semua wilayah",
        "n_mal": "{n} mal",
        "k_wa_sub": "Cara tercepat untuk bertanya soal slot, mal, dan jadwal.",
        "k_telp": "Telepon",
        "k_email": "Email",
        "k_alamat": "Kantor pusat",
        "k_sosmed": "Ikuti kami",
        "salin": "Salin",
        "disalin": "Tersalin",
        "rute": "Petunjuk arah",
        "form_sub": "Isi singkat saja, percakapan dilanjutkan lewat WhatsApp.",
        "mengirim": "Membuka WhatsApp...",
        "wa_manual": "WhatsApp tidak terbuka? Klik di sini.",
        "faq_judul": "Pertanyaan yang sering diajukan",
        "ke_atas": "Kembali ke atas",
        "foot_nav": "Menu",
        "foot_kontak": "Kontak",
        "foot_ikuti": "Ikuti kami",
        "lompat": "Lewati ke konten utama",
        "live_terbaru": "Update terbaru",
        "foot_cta": "Konsultasi via WhatsApp",
        "e404_judul": "Halaman tidak ditemukan",
        "e404_isi": "Alamat yang Anda buka tidak ada atau sudah dipindahkan. Silakan kembali ke beranda atau langsung hubungi tim WRS.",
        "e404_beranda": "Kembali ke beranda",
        "wa_awal": "Halo WRS, saya ",
        "wa_dari": " dari ",
        "wa_butuh": "Kebutuhan: ",
        "menu_porto": "Portofolio",
        "eyebrow": "Event Organizer & Promotion",
        "tk_eo": "Event Organizer & Promotion",
        "lay_judul": "Layanan Event Organizer & Promotion",
        "lay_sub": "Dari pameran di mal sampai promosi produk, WRS membantu bisnis Anda bertemu pembeli secara langsung.",
        "lay_lihat": "Lihat portofolio lengkap",
        "porto_judul": "Portofolio WRS",
        "porto_sub": "Rekam jejak WRS sebagai Event Organizer dan Promotion Service di mal-mal Indonesia, dari pameran otomotif sampai bazaar UMKM.",
        "porto_meta": "Portofolio PT. Wahana Rezeki Sempurna: pameran otomotif, multi produk, furniture, bazaar, dan promotion service di {total} mal mitra.",
        "chip_eo": "Event Organizer & Promotion",
        "chip_layanan": "{n} layanan",
        "chip_industri": "{n} industri",
        "st_event_doc": "event terdokumentasi",
        "st_industri": "industri yang dilayani",
        "gal_judul": "Galeri portofolio",
        "gal_sub": "Dokumentasi pameran dan event WRS. Klik foto untuk memperbesar.",
        "gal_filter": "Saring galeri berdasarkan jenis event",
        "ind_judul": "Industri yang kami layani",
        "jejak_judul": "Jejak lokasi WRS",
        "jejak_sub": "Sebaran {total} mal mitra per wilayah.",
        "jejak_peta": "Lihat peta dan daftar mal",
        "per_judul": "Perjalanan WRS",
        "video_sub": "Selalu menampilkan video terbaru dari kanal resmi YouTube WRS.",
        "video_kanal": "Buka kanal YouTube WRS",
        "video_pilihan": "Video pilihan",
        "video_lain": "Video tidak muncul?",
    },
    "en": {
        "bahasa": "Language",
        "buka_menu": "Open menu",
        "chat_wa": "Chat on WhatsApp",
        "taruh_foto": "Place photo in",
        "visi_misi": "Vision and mission",
        "visi": "Vision",
        "misi": "Mission",
        "st_tahun": "years of experience",
        "st_mal": "partner mall locations",
        "st_event": "signature event types",
        "video_judul": "Latest WRS videos",
        "putar": "Play video",
        "tonton": "Watch on YouTube",
        "lokasi_judul": "WRS partner mall locations",
        "lokasi_sub": "{total} WRS project locations. Click a mall name to open Google Maps.",
        "lokasi_meta": "{total} WRS partner mall locations across Greater Jakarta and major cities in Indonesia.",
        "cari_label": "Search mall or area",
        "cari_hint": "Example: Season City or Tangerang",
        "jumlah": "{total} locations",
        "jumlah_saring": "{n} of {total} locations",
        "kosong": "No mall found. Try another keyword.",
        "alamat": "Head office address",
        "telepon": "Phone",
        "email": "Email",
        "sosmed": "Social media",
        "btn_wa": "Chat on WhatsApp",
        "btn_maps": "Open in Google Maps",
        "peta": "WRS head office map",
        "form_judul": "Send a message via WhatsApp",
        "f_nama": "Name",
        "f_usaha": "Business name (optional)",
        "f_butuh": "What do you need?",
        "f_pesan": "Message",
        "f_kirim": "Send via WhatsApp",
        "opsi": ["Mall space rental", "Automotive exhibition", "Multi-product exhibition",
                 "Furniture exhibition", "Bazaar", "Free strategy consultation"],
        "lb_tutup": "Close",
        "lb_sebelum": "Previous photo",
        "lb_sesudah": "Next photo",
        "lb_label": "Photo viewer",
        "upd_judul": "Latest event updates",
        "upd_sub": "Weekly schedule and photo documentation of WRS exhibitions across partner malls.",
        "jenis_judul": "WRS event types",
        "semua": "All",
        "filter": "Filter by event type",
        "st_akan": "Upcoming",
        "st_jalan": "Ongoing",
        "st_selesai": "Finished",
        "lagi": "Show earlier events",
        "cari": "Search events or mall names…",
        "cari_label": "Search events",
        "hasil": "Showing {a} of {b} events",
        "kosong_cari": "No matching events. Try another keyword or filter.",
        "filter_status": "Filter by status",
        "foto_lihat": "See all photos ({n})",
        "foto_tutup": "Show fewer",
        "foto_segera": "Photo documentation coming soon.",
        "scroll": "Scroll",
        "tk_sejak": "Since 2003",
        "tk_mal": "{total} partner malls",
        "tk_konsul": "Free strategy consultation",
        "spes_judul": "What we do",
        "spes_sub": "Four types of events we regularly run in partner malls.",
        "baca": "Read more",
        "upd_home_sub": "Exhibitions running now and recently at our partner malls.",
        "lihat_update": "See all event updates",
        "alasan_judul": "Why choose WRS",
        "alur_judul": "How it works",
        "mitra_judul": "Our partner malls",
        "lihat_lokasi": "See all mall locations",
        "cta_judul": "Ready to be in a mall?",
        "cta_sub": "Tell us what you need. A strategy consultation with the WRS team is free.",
        "chip_gratis": "Free strategy consultation",
        "chip_wa": "Replies via WhatsApp",
        "chip_event": "{n} event types",
        "chip_area": "{n} areas and cities",
        "chip_lokasi": "{n} mall locations",
        "chip_update": "Event updates: {n}",
        "chip_berkala": "Updated regularly",
        "jenis_nav": "Event types",
        "peta_judul": "Mall distribution map",
        "peta_catatan": "Markers show areas (cities or regions), not the exact spot of each mall. Click a marker to see its malls, then open the exact location in Google Maps.",
        "peta_semua": "See all areas",
        "ke_peta": "Show on map",
        "peta_gagal": "The map could not be loaded. Please use the mall list below.",
        "wilayah_semua": "All regions",
        "n_mal": "{n} malls",
        "k_wa_sub": "The fastest way to ask about slots, malls, and schedules.",
        "k_telp": "Phone",
        "k_email": "Email",
        "k_alamat": "Head office",
        "k_sosmed": "Follow us",
        "salin": "Copy",
        "disalin": "Copied",
        "rute": "Get directions",
        "form_sub": "A short note is enough; we continue the conversation on WhatsApp.",
        "mengirim": "Opening WhatsApp...",
        "wa_manual": "WhatsApp did not open? Click here.",
        "faq_judul": "Frequently asked questions",
        "ke_atas": "Back to top",
        "foot_nav": "Menu",
        "foot_kontak": "Contact",
        "foot_ikuti": "Follow us",
        "lompat": "Skip to main content",
        "live_terbaru": "Latest update",
        "foot_cta": "Consult us on WhatsApp",
        "e404_judul": "Page not found",
        "e404_isi": "The address you opened does not exist or has been moved. Please go back to the home page or contact the WRS team directly.",
        "e404_beranda": "Back to home",
        "wa_awal": "Hello WRS, I'm ",
        "wa_dari": " from ",
        "wa_butuh": "Need: ",
        "menu_porto": "Portfolio",
        "eyebrow": "Event Organizer & Promotion",
        "tk_eo": "Event Organizer & Promotion",
        "lay_judul": "Event Organizer & Promotion services",
        "lay_sub": "From mall exhibitions to product promotion, WRS helps your business meet buyers face to face.",
        "lay_lihat": "See the full portfolio",
        "porto_judul": "WRS portfolio",
        "porto_sub": "WRS track record as an Event Organizer and Promotion Service in malls across Indonesia, from automotive exhibitions to MSME bazaars.",
        "porto_meta": "PT. Wahana Rezeki Sempurna portfolio: automotive, multi-product and furniture exhibitions, bazaars, and promotion services in {total} partner malls.",
        "chip_eo": "Event Organizer & Promotion",
        "chip_layanan": "{n} services",
        "chip_industri": "{n} industries",
        "st_event_doc": "documented events",
        "st_industri": "industries served",
        "gal_judul": "Portfolio gallery",
        "gal_sub": "Photo documentation of WRS exhibitions and events. Click a photo to enlarge it.",
        "gal_filter": "Filter the gallery by event type",
        "ind_judul": "Industries we serve",
        "jejak_judul": "WRS locations",
        "jejak_sub": "{total} partner malls, by region.",
        "jejak_peta": "See the map and mall list",
        "per_judul": "The WRS journey",
        "video_sub": "Always shows the latest video from the official WRS YouTube channel.",
        "video_kanal": "Open the WRS YouTube channel",
        "video_pilihan": "Featured videos",
        "video_lain": "Video not showing?",
    },
}
UI["id"].update({
    "proyek_judul": "Proyek terbaru",
    "proyek_sub": "Pekerjaan terbaru WRS: pameran, bazaar, dan promosi yang baru kami selesaikan bersama klien dan mal mitra.",
    "proyek_foto": "{n} foto",
    "st_proyek": "proyek terbaru",
    "chip_proyek": "{n} proyek terbaru",
    "ig_label": "Lihat postingan Instagram WRS untuk {nama}",
    "ig_judul": "Postingan Instagram proyek WRS",
    "ig_saja": "Ada postingan Instagram",
    "chip_ig": "{n} mal dengan postingan Instagram",
    "tentang_judul": "Tentang WRS",
    "tab_profil": "Profil",
    "tab_pendiri": "Pendiri",
    "tab_latar": "Latar belakang",
    "lay_jenis": "Jenis event unggulan",
    "lay_event_semua": "Lihat semua event terbaru",
    "foto_semua_n": "Lihat semua foto ({n})",
    "porto_home_sub": "Pameran, bazaar, dan promosi terbaru yang kami kerjakan bersama mal mitra.",
    "lihat_porto": "Lihat portofolio lengkap",
    "foto_kurang": "Tampilkan lebih sedikit",
    "proyek_semua_n": "Lihat semua proyek ({n})",
    "rekam_judul": "Rekam jejak lengkap: industri, wilayah, dan perjalanan WRS",
})
UI["en"].update({
    "proyek_judul": "Latest projects",
    "proyek_sub": "WRS's newest work: exhibitions, bazaars and promotions we recently delivered with clients and partner malls.",
    "proyek_foto": "{n} photos",
    "st_proyek": "latest projects",
    "chip_proyek": "{n} latest projects",
    "ig_label": "See WRS Instagram post for {nama}",
    "ig_judul": "WRS project post on Instagram",
    "ig_saja": "Has Instagram post",
    "chip_ig": "{n} malls with Instagram posts",
    "tentang_judul": "About WRS",
    "tab_profil": "Profile",
    "tab_pendiri": "Founder",
    "tab_latar": "Background",
    "lay_jenis": "Signature event types",
    "lay_event_semua": "See all latest events",
    "foto_semua_n": "See all photos ({n})",
    "porto_home_sub": "Our latest exhibitions, bazaars and promotions with partner malls.",
    "lihat_porto": "See the full portfolio",
    "foto_kurang": "Show fewer",
    "proyek_semua_n": "See all projects ({n})",
    "rekam_judul": "Full track record: industries, regions and the WRS journey",
})
# Bagian UI yang dikirim ke JavaScript (lightbox, pencarian mal, form WhatsApp)
KUNCI_JS = ["lb_tutup", "lb_sebelum", "lb_sesudah", "lb_label", "jumlah", "jumlah_saring",
            "wa_awal", "wa_dari", "wa_butuh", "st_akan", "st_jalan", "st_selesai", "foto_lihat", "foto_tutup", "hasil", "live_terbaru",
            "disalin", "mengirim", "wa_manual", "n_mal", "peta_gagal"]

# Ikon (gaya garis) untuk bagian "Kenapa memilih WRS"
IKON = {
    "award": '<circle cx="12" cy="8" r="6"/><path d="M15.5 12.9 17 22l-5-3-5 3 1.5-9.1"/>',
    "pin": '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
    "grafik": '<line x1="12" y1="20" x2="12" y2="10"/><line x1="18" y1="20" x2="18" y2="4"/><line x1="6" y1="20" x2="6" y2="16"/>',
    "cek": '<path d="M22 11.1V12a10 10 0 1 1-5.9-9.1"/><polyline points="22 4 12 14 9 11"/>',
    "naik": '<polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/>',
    "chat": '<path d="M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8z"/>',
}
IKON["telp"] = '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>'
IKON["surel"] = '<path d="M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"/><polyline points="22,6 12,13 2,6"/>'
IKON["pameran"] = '<rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="9" y1="21" x2="9" y2="9"/>'
IKON["promosi"] = '<path d="M3 11v2a1 1 0 0 0 1 1h2l5 4V6L6 10H4a1 1 0 0 0-1 1z"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M18.5 5.5a9 9 0 0 1 0 13"/>'
IKON["space"] = '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/>'
IKON["bazaar"] = '<path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 0 1-8 0"/>'
IKON["kamera"] = '<path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/>'
IKON["bagi"] = '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.6" y1="13.5" x2="15.4" y2="17.5"/><line x1="15.4" y1="6.5" x2="8.6" y2="10.5"/>'

FAQ = {
    "id": [
        ("Layanan apa saja yang ditawarkan WRS?", "WRS adalah Event Organizer dan penyedia promotion service di mal: pameran otomotif, multi produk, dan furniture, bazaar, sewa space atau booth, serta dokumentasi event."),
        ("Apakah konsultasi strategi berbayar?", "Tidak. Tim WRS siap membantu menyusun strategi terbaik untuk pameran Anda tanpa biaya."),
        ("Jenis event apa saja yang diselenggarakan WRS?", "Pameran otomotif, pameran multi produk, pameran furniture, dan bazaar di mal mitra."),
        ("Di mana saja lokasi mal mitra WRS?", "Di Jabodetabek dan kota-kota besar seperti Bandung, Palembang, Medan, Pekanbaru, dan Surabaya. Daftar lengkapnya ada di halaman Lokasi Mal."),
        ("Bagaimana cara memesan slot atau menyewa space?", "Hubungi kami lewat WhatsApp atau formulir di halaman ini, lalu sebutkan jenis usaha, mal yang diminati, dan perkiraan tanggal. Tim kami membantu memilih lokasi dan jadwal."),
        ("Apakah usaha kecil (UMKM) bisa ikut?", "Bisa. WRS berawal dari penyewaan ruang usaha bagi UMKM, dan bazaar serta sewa counter tersedia untuk usaha yang ingin mulai tampil di mal."),
    ],
    "en": [
        ("What services does WRS offer?", "WRS is an Event Organizer and promotion service provider in malls: automotive, multi-product and furniture exhibitions, bazaars, space or booth rental, and event documentation."),
        ("Is the strategy consultation paid?", "No. The WRS team is ready to help you plan the best strategy for your exhibition at no cost."),
        ("What kinds of events does WRS organize?", "Automotive exhibitions, multi-product exhibitions, furniture exhibitions, and bazaars in partner malls."),
        ("Where are WRS partner malls located?", "In Greater Jakarta and major cities such as Bandung, Palembang, Medan, Pekanbaru, and Surabaya. The full list is on the Mall Locations page."),
        ("How do I book a slot or rent space?", "Contact us via WhatsApp or the form on this page, then tell us your business type, the malls you are interested in, and your estimated dates. Our team helps you choose a location and schedule."),
        ("Can small businesses (MSMEs) take part?", "Yes. WRS began by renting business space to MSMEs, and bazaars and counter rentals are available for businesses that want to start showing up in malls."),
    ],
}

# (ikon, judul, isi). Teks diambil dari isi website WRS sebelumnya; sesuaikan bila perlu.
BERANDA = {
    "id": {
        "alasan": [
            ("award", "Berpengalaman sejak 2003", "Puluhan ribu bisnis dan pameran di berbagai industri sudah kami bantu tampil di mal."),
            ("pin", "Jaringan mal mitra luas", "Pilih lokasi dan jadwal di Jabodetabek dan kota-kota besar di berbagai pulau."),
            ("grafik", "Analisa yang matang", "Setiap event kami mulai dengan analisa yang detail dan menyeluruh."),
            ("cek", "Eksekusi yang rapi", "Tim profesional kami menjalankan setiap proyek dengan persiapan yang matang."),
            ("naik", "Biaya jadi investasi", "Kami berupaya agar setiap biaya yang Anda keluarkan menjadi investasi yang menguntungkan."),
            ("chat", "Konsultasi strategi gratis", "Baru pertama kali ikut pameran di mal? Tim kami siap membantu menyusun strategi terbaik tanpa biaya."),
        ],
        "alur": [
            ("Konsultasi", "Ceritakan produk dan target Anda. Konsultasi strategi dari tim WRS tanpa biaya."),
            ("Pilih mal dan tanggal", "Tentukan lokasi dan jadwal di antara mal mitra WRS."),
            ("Persiapan dan penataan", "Tim kami menyiapkan area, penataan, dan promosi event."),
            ("Event berlangsung", "Pameran berjalan, dan dokumentasinya kami tampilkan di website."),
        ],
    },
    "en": {
        "alasan": [
            ("award", "Experienced since 2003", "We have helped tens of thousands of businesses and exhibitions across many industries show up in malls."),
            ("pin", "A wide partner mall network", "Choose locations and dates in Greater Jakarta and major cities across several islands."),
            ("grafik", "Thorough analysis", "Every event starts with a detailed and comprehensive analysis."),
            ("cek", "Neat execution", "Our professional team runs every project with careful preparation."),
            ("naik", "Costs become investments", "We work so that every cost you spend becomes a profitable investment."),
            ("chat", "Free strategy consultation", "First time exhibiting in a mall? Our team is ready to help you plan the best strategy at no cost."),
        ],
        "alur": [
            ("Consultation", "Tell us about your product and goals. A strategy consultation with the WRS team is free."),
            ("Choose mall and dates", "Pick a location and schedule among WRS partner malls."),
            ("Preparation and layout", "Our team prepares the area, layout, and event promotion."),
            ("Event day", "The exhibition runs, and we publish the documentation on the website."),
        ],
    },
}


# Data bawaan halaman Portofolio dan bagian Layanan. Boleh diganti lewat LAYANAN, INDUSTRI, PERJALANAN
# di konten.py (tulis langsung daftar, atau kamus {"id": [...], "en": [...]} agar ikut dua bahasa).
# "{n}" pada teks otomatis diganti jumlah mal mitra.
PORTO = {
    "id": {
        "layanan": [
            ("pameran", "Pameran di mal", "Pameran otomotif, multi produk, dan furniture di area publik mal. Kami mengatur penataan area dan alur pengunjung."),
            ("promosi", "Promotion service", "Promosi event dan produk Anda langsung kepada pengunjung mal, media komunikasi promosi yang menjangkau target market luas."),
            ("space", "Sewa space dan booth", "Pilih lokasi, tanggal, dan ukuran space di antara {n} mal mitra. Tim kami membantu memilihnya."),
            ("bazaar", "Bazaar dan UMKM", "Counter dan kios terjangkau untuk fashion, F&B, aksesori, dan usaha kecil yang ingin mulai tampil di mal."),
            ("kamera", "Dokumentasi event", "Foto kegiatan kami tampilkan di website dan di kanal resmi WRS: YouTube, Instagram, dan TikTok."),
            ("chat", "Konsultasi strategi", "Ceritakan produk dan target Anda. Konsultasi strategi dari tim WRS tanpa biaya."),
        ],
        "industri": ["Otomotif", "Properti", "Teknologi", "Furniture", "Perbankan", "Travel", "Fashion", "F&B", "Aksesori"],
        "perjalanan": [
            ("Awal 2000-an", "Dari ruang usaha UMKM", "Rizal Mulyana mulai menekuni bisnis dengan mengelola penyewaan ruang usaha bagi UMKM di ITC Mangga Dua, Jakarta."),
            ("Sekitar 2003", "WRS berdiri", "PT. Wahana Rezeki Sempurna berkembang menjadi Exhibition Organizer dan penyedia jasa pameran serta promosi."),
            ("Kini", "{n} mal mitra", "Pameran dan bazaar WRS hadir di Jabodetabek dan kota-kota besar di berbagai pulau, dengan dokumentasi yang rutin diperbarui."),
        ],
    },
    "en": {
        "layanan": [
            ("pameran", "Mall exhibitions", "Automotive, multi-product, and furniture exhibitions in public mall areas. We plan the area layout and visitor flow."),
            ("promosi", "Promotion service", "Promote your event and products directly to mall visitors, a promotional channel that reaches a wide target market."),
            ("space", "Space and booth rental", "Choose the location, dates, and space size among {n} partner malls. Our team helps you pick."),
            ("bazaar", "Bazaars and MSMEs", "Affordable counters and kiosks for fashion, F&B, accessories, and small businesses starting out in malls."),
            ("kamera", "Event documentation", "We publish event photos on the website and on WRS official channels: YouTube, Instagram, and TikTok."),
            ("chat", "Strategy consultation", "Tell us about your product and goals. A strategy consultation with the WRS team is free."),
        ],
        "industri": ["Automotive", "Property", "Technology", "Furniture", "Banking", "Travel", "Fashion", "F&B", "Accessories"],
        "perjalanan": [
            ("Early 2000s", "From MSME business space", "Rizal Mulyana began in business by managing business-space rentals for MSMEs at ITC Mangga Dua, Jakarta."),
            ("Around 2003", "WRS is founded", "PT. Wahana Rezeki Sempurna grows into an Exhibition Organizer and provider of exhibition and promotion services."),
            ("Today", "{n} partner malls", "WRS exhibitions and bazaars run in Greater Jakarta and major cities across several islands, with documentation updated regularly."),
        ],
    },
}


def porto_data(kunci: str):
    """Data dari konten.py kalau ada (daftar, atau kamus per bahasa); kalau tidak, data bawaan."""
    data = getattr(K, kunci.upper(), None)
    if isinstance(data, dict):
        data = data.get(LANG)
    return data or PORTO[LANG][kunci]


# Bahasa yang sedang dibangun (diatur oleh pakai())
K = KID
T = UI["id"]
LANG = "id"
PREFIX = ""   # "../" untuk halaman di dalam folder en/
NAMA = K.PERUSAHAAN["nama"]


def pakai(bahasa: str) -> None:
    global K, T, LANG, PREFIX, NAMA
    LANG = bahasa
    K = KEN if bahasa == "en" else KID
    T = UI[bahasa]
    PREFIX = "../" if bahasa == "en" else ""
    NAMA = K.PERUSAHAAN["nama"]


# =============================================================================
# FOTO: cari file, kecilkan, simpan ke docs/images/
# =============================================================================

_cache: dict = {}
HILANG: list = []


def slug(nama: str) -> str:
    """Nama berkas keluaran dari nama sumber. Untuk path bertingkat (galeri/kegiatan/foto-001.jpg) folder ikut
    dipakai supaya dua foto bernama sama di folder berbeda tidak saling menimpa."""
    return re.sub(r"[^a-z0-9]+", "-", str(Path(nama).with_suffix("")).lower()).strip("-")


PENGGANTI: list = []   # foto yang ditemukan dengan nama sedikit berbeda (huruf besar/kecil atau ekstensi)


def cari_file(nama: str):
    """Cari foto di foto/, images/, atau folder utama. Tahan perbedaan huruf besar/kecil dan ekstensi:
    Windows tidak membedakan "Pendiri.PNG" dan "pendiri.png", tetapi GitHub Actions (Linux) membedakannya,
    sehingga foto yang tampil di komputer bisa hilang di website. Di sini keduanya dianggap sama."""
    folders = (BASE / "foto", BASE / "images", BASE)
    for folder in folders:
        if (folder / nama).is_file():
            return folder / nama
    kecil = nama.lower()
    stem = Path(nama).stem.lower()
    for folder in folders:
        if not folder.is_dir():
            continue
        berkas = [f for f in folder.iterdir() if f.is_file()]
        for f in berkas:                                   # nama sama, huruf besar/kecil beda
            if f.name.lower() == kecil:
                PENGGANTI.append((nama, f.name))
                return f
        for f in sorted(berkas, key=lambda x: x.name.lower()):   # nama sama, ekstensi beda
            if f.stem.lower() == stem and f.suffix.lower() in EKSTENSI_FOTO:
                PENGGANTI.append((nama, f.name))
                return f
    return None


def punya_transparansi(im) -> bool:
    """True hanya kalau gambar benar-benar punya bagian transparan (mis. logo)."""
    if "transparency" in im.info:
        return True
    if im.mode in ("RGBA", "LA"):
        return im.getchannel("A").getextrema()[0] < 255
    return False


def img_url(nama: str, sisi: int = 1200) -> str:
    """Alamat foto relatif terhadap folder docs/. Kosong kalau file tidak ditemukan."""
    if not nama:
        return ""
    if nama.startswith(("http://", "https://")):
        return nama
    kunci = (nama, sisi)
    if kunci in _cache:
        return _cache[kunci]
    src = cari_file(nama)
    if not src:
        HILANG.append(nama)
        _cache[kunci] = ""
        return ""
    im = ImageOps.exif_transpose(Image.open(src))  # foto dari HP sering tersimpan miring
    im.thumbnail((sisi, sisi))
    ekor = "" if sisi == 1200 else f"-{sisi}"
    if punya_transparansi(im):
        nama_out = f"{slug(nama)}{ekor}.png"
        im.convert("RGBA").save(IMG / nama_out, "PNG", optimize=True)
    else:
        nama_out = f"{slug(nama)}{ekor}.webp"
        im.convert("RGB").save(IMG / nama_out, "WEBP", quality=80, method=6)
    _cache[kunci] = f"images/{nama_out}"
    return _cache[kunci]


def aset(url: str) -> str:
    """Tambahkan awalan folder untuk halaman di dalam en/ (kecuali alamat luar)."""
    return url if url.startswith(("http://", "https://")) or not url else PREFIX + url


def foto(nama: str, kelas: str, alt: str = "", lazy: bool = True) -> str:
    if not nama:
        return ""
    url = img_url(nama)
    if url:
        muat = ' loading="lazy"' if lazy else ""
        return f'<img class="{kelas}" src="{aset(url)}" alt="{escape(alt)}"{muat}>'
    return f'<div class="{kelas} slot"><span>{escape(T["taruh_foto"])}<br>foto/{escape(nama)}</span></div>'


# =============================================================================
# KOMPONEN KECIL
# =============================================================================

def tujuan(t: str) -> str:
    return href_menu(t[5:]) if t.startswith("?hal=") else t


def tombol(teks: str, t: str, gaya: str) -> str:
    t = tujuan(t)
    luar = ' target="_blank" rel="noopener"' if t.startswith("http") else ""
    return f'<a class="btn {gaya}" href="{escape(t)}"{luar}>{escape(teks)}</a>'


def paragraf(daftar) -> str:
    return "".join(f"<p>{escape(p)}</p>" for p in daftar)


def tautan_telepon(teks: str) -> str:
    def ganti(m):
        nomor = re.sub(r"[^\d+]", "", m.group(1))
        return f'<a href="tel:{nomor}">{m.group(1)}</a>'
    return re.sub(r"([+\d(][\d()\s+-]{7,}\d)", ganti, escape(teks))


def teks_bahasa(nilai) -> str:
    """Teks biasa, atau kamus {"id": "...", "en": "..."} yang dipilih sesuai bahasa."""
    if isinstance(nilai, dict):
        return nilai.get(LANG) or next(iter(nilai.values()), "")
    return nilai


def maps_url() -> str:
    return K.KANTOR_LINK or "https://www.google.com/maps/search/?api=1&query=" + quote_plus(K.KANTOR_QUERY)


def maps_embed() -> str:
    return "https://maps.google.com/maps?q=" + quote_plus(K.KANTOR_QUERY) + "&output=embed"


def wa_url() -> str:
    return f"https://wa.me/{K.WA_NOMOR}?text={quote_plus(K.WA_PESAN)}"


IKON_IG = ('<rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.9"/>'
           '<circle cx="12" cy="12" r="4.1" fill="none" stroke="currentColor" stroke-width="1.9"/>'
           '<circle cx="17.3" cy="6.7" r="1.2" fill="currentColor"/>')
IKON_YT = ('<rect x="2.5" y="5.5" width="19" height="13" rx="4" fill="none" stroke="currentColor" stroke-width="1.9"/>'
           '<path d="M10 9.2v5.6l5-2.8z" fill="currentColor"/>')
IKON_TT = ('<path d="M14.2 3.5v10.3a3.4 3.4 0 1 1-3.4-3.4" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>'
           '<path d="M14.2 3.5c.3 2.5 1.9 4.2 4.6 4.5" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>')
IKON_SOSMED = {"youtube": IKON_YT, "instagram": IKON_IG, "tiktok": IKON_TT}
IKON_WA = (
    "M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"
)


def versi(nama: str) -> str:
    """Kode pendek dari isi file di assets/. Berubah setiap file diedit, sehingga browser
    tidak memakai style.css/app.js lama yang tersimpan (cache)."""
    return hashlib.md5((BASE / "assets" / nama).read_bytes()).hexdigest()[:8]


def href_menu(kode: str) -> str:
    """Alamat untuk satu item menu: halaman sendiri, atau bagian di beranda (Portofolio)."""
    return BAGIAN_BERANDA.get(kode) or FILE[kode]


def daftar_menu() -> list:
    """Menu dari konten.py. Halaman Portofolio disisipkan otomatis setelah Event Terbaru
    (kecuali menu "portofolio" sudah ditulis sendiri di MENU)."""
    menu = list(K.MENU)
    if all(k != "portofolio" for _, k in menu):
        pos = next((i for i, (_, k) in enumerate(menu) if k == "event"), len(menu) - 1)
        menu.insert(pos + 1, (T["menu_porto"], "portofolio"))
    return menu


def alamat_halaman(kode: str, bahasa: str) -> str:
    """Alamat lengkap halaman (hanya dipakai kalau SITE_URL diisi)."""
    folder = "en/" if bahasa == "en" else ""
    return SITE + folder + ("" if kode == "home" else FILE[kode])


def tombol_bahasa(kode: str) -> str:
    if not KEN:
        return ""
    if LANG == "id":
        href_id, href_en = FILE[kode], "en/" + FILE[kode]
    else:
        href_id, href_en = "../" + FILE[kode], FILE[kode]
    on = ' class="on" aria-current="true"'
    return (
        f'<div class="lang" role="group" aria-label="{escape(T["bahasa"])}">'
        f'<a href="{href_id}" lang="id" hreflang="id" title="Bahasa Indonesia"{on if LANG == "id" else ""}>ID</a>'
        f'<a href="{href_en}" lang="en" hreflang="en" title="English"{on if LANG == "en" else ""}>EN</a></div>'
    )


def kerangka(kode: str, deskripsi: str, isi: str, jsonld: str = "", judul: str = "", tambahan_head: str = "") -> str:
    logo = aset(img_url(K.PERUSAHAAN["logo"], 512))
    label = {k: t for t, k in daftar_menu()}[kode]
    judul_penuh = judul or (NAMA if kode == "home" else f"{label} | {NAMA}")
    on = ' class="on"'
    tautan = "".join(f'<a href="{href_menu(k)}"{on if k == kode else ""}>{escape(t)}</a>' for t, k in daftar_menu())
    og = (
        f'<meta property="og:type" content="website"><meta property="og:title" content="{escape(judul_penuh)}">'
        f'<meta property="og:description" content="{escape(deskripsi)}">'
        f'<meta property="og:site_name" content="{escape(NAMA)}">'
        f'<meta property="og:locale" content="{"en_US" if LANG == "en" else "id_ID"}">'
    )
    kanon = ""
    if SITE:
        alamat = alamat_halaman(kode, LANG)
        kanon = f'<link rel="canonical" href="{alamat}">'
        if KEN:
            kanon += (
                f'<link rel="alternate" hreflang="id" href="{alamat_halaman(kode, "id")}">'
                f'<link rel="alternate" hreflang="en" href="{alamat_halaman(kode, "en")}">'
                f'<link rel="alternate" hreflang="x-default" href="{alamat_halaman(kode, "id")}">'
            )
        kartu_share = f"{SITE}images/share.jpg" if (IMG / "share.jpg").exists() else f"{SITE}{img_url(K.PERUSAHAAN['logo'], 512)}"
        og += (f'<meta property="og:url" content="{alamat}"><meta property="og:image" content="{kartu_share}">'
               f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
               f'<meta property="og:image:alt" content="{escape(NAMA)}">'
               f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{escape(judul_penuh)}">'
               f'<meta name="twitter:description" content="{escape(deskripsi)}"><meta name="twitter:image" content="{kartu_share}">')
    ld = f'<script type="application/ld+json">{jsonld}</script>' if jsonld else ""
    pakai_peta = kode == "lokasi" and PT is not None
    leaflet_css = f'<link rel="stylesheet" href="{PREFIX}assets/vendor/leaflet/leaflet.css">\n' if pakai_peta else ""
    leaflet_js = f'<script src="{PREFIX}assets/vendor/leaflet/leaflet.js" defer></script>\n' if pakai_peta else ""
    data_js = escape(json.dumps({k: T[k] for k in KUNCI_JS}, ensure_ascii=False), quote=True)
    return f"""<!DOCTYPE html>
<html lang="{LANG}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(judul_penuh)}</title>
<meta name="description" content="{escape(deskripsi)}">
<meta name="theme-color" content="#1B1108">
{kanon}{og}{tambahan_head}
<script>document.documentElement.classList.add("js")</script>
<link rel="icon" type="image/png" href="{PREFIX}images/favicon.png">
<link rel="apple-touch-icon" href="{PREFIX}images/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800&family=Instrument+Sans:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{PREFIX}assets/style.css?v={versi('style.css')}">
{leaflet_css}{ld}
</head>
<body data-t="{data_js}">
<a class="lompat" href="#isi">{escape(T['lompat'])}</a>
<div class="progres" aria-hidden="true"></div>
<div class="nav"><a class="brand" href="index.html"><img src="{logo}" alt="Logo {escape(NAMA)}"><span>{escape(NAMA)}</span></a><nav class="links" id="menu-utama">{tautan}</nav>{tombol_bahasa(kode)}<button class="burger" type="button" aria-label="{escape(T['buka_menu'])}" aria-expanded="false" aria-controls="menu-utama"><span></span><span></span><span></span></button></div>
<main id="isi" class="p-{kode}">
{isi}
</main>
{footer_html()}
<button class="ke-atas" type="button" aria-label="{escape(T['ke_atas'])}"><svg viewBox="0 0 24 24" aria-hidden="true"><polyline points="18 15 12 9 6 15"/></svg></button>
<a class="wa-float" href="{escape(wa_url())}" target="_blank" rel="noopener" aria-label="{escape(T['chat_wa'])}"><svg viewBox="0 0 24 24" width="32" height="32" aria-hidden="true"><path d="{IKON_WA}"/></svg></a>
{leaflet_js}<script src="{PREFIX}assets/app.js?v={versi('app.js')}" defer></script>
</body>
</html>
"""


def footer_html() -> str:
    logo = aset(img_url(K.PERUSAHAAN["logo"], 512))
    menu = "".join(f'<a href="{href_menu(k)}">{escape(t)}</a>' for t, k in daftar_menu())
    alamat = "<br>".join(escape(x) for x in K.KONTAK["alamat"])
    telepon = "<br>".join(tautan_telepon(x) for x in K.KONTAK["telepon"])
    email = escape(K.KONTAK["email"])
    sosmed = "".join(
        f'<a class="foot-sos" href="{escape(u)}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true">'
        f'{IKON_SOSMED.get(n.lower(), IKON_IG)}</svg><span>{escape(n)}</span></a>' for n, _, u in K.SOSMED)
    return f"""<footer class="foot-besar"><div class="inner foot-grid">
<div class="foot-merek"><a class="foot-logo" href="index.html"><img src="{logo}" alt="Logo {escape(NAMA)}"><span>{escape(NAMA)}</span></a>
<p>{escape(K.HERO['deskripsi'])}</p>
<a class="btn gold foot-wa" href="{escape(wa_url())}" target="_blank" rel="noopener">{escape(T['foot_cta'])}</a></div>
<div class="foot-kol"><h4>{escape(T['foot_nav'])}</h4>{menu}</div>
<div class="foot-kol"><h4>{escape(T['foot_kontak'])}</h4><p>{alamat}</p><p>{telepon}</p><p><a href="mailto:{email}">{email}</a></p></div>
<div class="foot-kol"><h4>{escape(T['foot_ikuti'])}</h4>{sosmed}</div>
</div><div class="foot-bawah"><div class="inner"><span>{escape(K.FOOTER)}</span></div></div></footer>"""


def kepala(judul: str, sub: str, chips=()) -> str:
    baris = "".join(f'<span class="phead-chip">{escape(c)}</span>' for c in chips)
    baris = f'<div class="phead-chips">{baris}</div>' if baris else ""
    return (f'<div class="phead" data-partikel><div class="inner"><h1>{escape(judul)}</h1>'
            f'<p>{escape(sub)}</p>{baris}</div></div>')


# =============================================================================
# UPDATE EVENT: satu folder di update/ = satu event (info.txt + foto dokumentasi)
# =============================================================================

PERINGATAN: list = []
UPDATE: list = []
PROYEK: list = []
IG_JUMLAH = [0]   # jumlah mal yang punya tautan Instagram (diisi daftar_mal)

BULAN = {
    "januari": 1, "jan": 1, "january": 1, "februari": 2, "pebruari": 2, "feb": 2, "february": 2,
    "maret": 3, "mar": 3, "march": 3, "april": 4, "apr": 4, "mei": 5, "may": 5,
    "juni": 6, "jun": 6, "june": 6, "juli": 7, "jul": 7, "july": 7,
    "agustus": 8, "agu": 8, "agt": 8, "aug": 8, "august": 8,
    "september": 9, "sep": 9, "sept": 9, "oktober": 10, "okt": 10, "oct": 10, "october": 10,
    "november": 11, "nov": 11, "nop": 11, "desember": 12, "des": 12, "dec": 12, "december": 12,
}
BULAN_NAMA = {
    "id": ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus",
           "September", "Oktober", "November", "Desember"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August",
           "September", "October", "November", "December"],
}
KATEGORI = {
    "otomotif": {"id": "Otomotif", "en": "Automotive"},
    "multiproduk": {"id": "Multi produk", "en": "Multi-product"},
    "furniture": {"id": "Furniture", "en": "Furniture"},
    "bazaar": {"id": "Bazaar", "en": "Bazaar"},
    "lainnya": {"id": "Lainnya", "en": "Other"},
}
ALIAS_KATEGORI = {"automotive": "otomotif", "multiproduct": "multiproduk", "bazar": "bazaar"}
KUNCI_INFO = {
    "judul": "judul", "title": "judul", "nama_event": "judul", "nama": "judul",
    "judul_en": "judul_en", "title_en": "judul_en",
    "kategori": "kategori", "category": "kategori", "jenis": "kategori",
    "mal": "mal", "mall": "mal", "lokasi": "mal", "kota": "kota", "city": "kota",
    "periode": "periode", "period": "periode", "tanggal": "periode",
    "mulai": "mulai", "start": "mulai", "selesai": "selesai", "end": "selesai",
    "deskripsi": "deskripsi", "description": "deskripsi", "keterangan": "deskripsi",
    "deskripsi_en": "deskripsi_en", "description_en": "deskripsi_en",
    "klien": "klien", "client": "klien", "brand": "klien",
}


def urut_alami(p: Path) -> list:
    """Urutan nama file yang wajar: foto2 sebelum foto10."""
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", p.name.lower())]


def slug_teks(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "event"


def baca_teks(path: Path) -> str:
    data = path.read_bytes()
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252", errors="replace")


def baca_info(path: Path) -> dict:
    """info.txt: baris 'kunci: isi'. Baris tanpa kunci melanjutkan isi sebelumnya;
    baris kosong memisahkan paragraf (untuk deskripsi)."""
    mentah, kunci = {}, None
    for baris in baca_teks(path).splitlines():
        if baris.lstrip().startswith("#"):   # baris catatan, diabaikan
            continue
        m = re.match(r"^\s*([A-Za-z_ ]{2,20}?)\s*[:=]\s*(.*)$", baris)
        if m:
            k = KUNCI_INFO.get(re.sub(r"[\s_]+", "_", m.group(1).strip().lower()))
            if k:
                kunci = k
                mentah[k] = [m.group(2).strip()]
                continue
        if kunci is not None:
            mentah[kunci].append(baris.strip())
    hasil = {}
    for k, baris in mentah.items():
        paras, cur = [], []
        for x in baris:
            if x:
                cur.append(x)
            elif cur:
                paras.append(" ".join(cur))
                cur = []
        if cur:
            paras.append(" ".join(cur))
        hasil[k] = paras
    return hasil


def urai_tanggal(s: str) -> tuple:
    """(hari, bulan, tahun); bagian yang tidak ditulis bernilai None."""
    s = s.strip()
    m = re.match(r"^(\d{1,4})[-/.](\d{1,2})[-/.](\d{1,4})$", s)
    if m:
        a, b_, c = (int(x) for x in m.groups())
        return (c, b_, a) if len(m.group(1)) == 4 else (a, b_, c)
    tahun = re.search(r"\b(\d{4})\b", s)
    sisa = s.replace(tahun.group(1), " ") if tahun else s
    hari = re.search(r"\b(\d{1,2})\b", sisa)
    bulan = next((BULAN[w.lower()] for w in re.findall(r"[A-Za-z]+", s) if w.lower() in BULAN), None)
    return (int(hari.group(1)) if hari else None, bulan, int(tahun.group(1)) if tahun else None)


PEMISAH_PERIODE = re.compile(
    r"\s*(?:\bs\s*/\s*d\b\.?|\bs\.\s*d\.?|\bsd\b|\bsampai\b|\bhingga\b|\bto\b|\buntil\b|\s-\s|–|—)\s*", re.I
)


def urai_periode(teks: str) -> tuple:
    """'28 September sd 4 Oktober 2026' -> (date, date). Bulan/tahun yang hilang di awal dilengkapi."""
    bagian = [p for p in PEMISAH_PERIODE.split(teks.strip()) if p.strip()]
    if not bagian or len(bagian) > 2:
        raise ValueError("format periode tidak dikenali")
    kiri = list(urai_tanggal(bagian[0]))
    kanan = list(urai_tanggal(bagian[-1]))
    if len(bagian) == 1:
        kanan = kiri[:]
    if kanan[0] is None:
        raise ValueError("tanggal akhir tidak terbaca")
    kanan[2] = kanan[2] or kiri[2]
    kanan[1] = kanan[1] or kiri[1]
    if kanan[1] is None or kanan[2] is None or kiri[0] is None:
        raise ValueError("bulan atau tahun belum ditulis")
    if kiri[1] is None:                       # contoh "28 - 4 Oktober 2026" -> September
        kiri[1] = kanan[1] - 1 if kiri[0] > kanan[0] else kanan[1]
        if kiri[1] == 0:
            kiri[1], kiri[2] = 12, (kiri[2] or kanan[2]) - 1
    if kiri[2] is None:
        kiri[2] = kanan[2] - 1 if kiri[1] > kanan[1] else kanan[2]
    try:
        a, b_ = date(kiri[2], kiri[1], kiri[0]), date(kanan[2], kanan[1], kanan[0])
    except ValueError:
        raise ValueError("ada tanggal yang tidak ada di kalender")
    if a > b_:
        raise ValueError("tanggal selesai lebih awal dari tanggal mulai")
    return a, b_


def format_periode(a: date, b_: date, bahasa: str) -> str:
    n = BULAN_NAMA[bahasa]
    if a == b_:
        return f"{a.day} {n[a.month - 1]} {a.year}"
    if (a.year, a.month) == (b_.year, b_.month):
        return f"{a.day} – {b_.day} {n[a.month - 1]} {a.year}"
    if a.year == b_.year:
        return f"{a.day} {n[a.month - 1]} – {b_.day} {n[b_.month - 1]} {a.year}"
    return f"{a.day} {n[a.month - 1]} {a.year} – {b_.day} {n[b_.month - 1]} {b_.year}"


def simpan_foto_update(src: Path, awalan: str, nomor: int, prefiks: str = "u"):
    """Simpan dua ukuran: kecil (kisi di halaman) dan besar (saat foto diklik)."""
    try:
        im = ImageOps.exif_transpose(Image.open(src))
        hasil = []
        for sisi, akhir in ((640, "-k"), (1400, "")):
            x = im.copy()
            x.thumbnail((sisi, sisi))
            nama = f"{prefiks}-{awalan}-{nomor:02d}{akhir}.webp"
            x.convert("RGB").save(IMG / nama, "WEBP", quality=80, method=4)
            hasil.append(f"images/{nama}")
        return tuple(hasil)
    except Exception as e:
        PERINGATAN.append(f"Foto {src.parent.parent.name}/{src.parent.name}/{src.name} tidak bisa dibaca ({type(e).__name__}); dilewati. "
                          "Simpan ulang sebagai JPG atau PNG.")
        return None


def muat_update() -> list:
    """Baca semua folder event di update/. Folder berawalan _ atau . diabaikan (untuk template/draf)."""
    if not FOLDER_UPDATE.is_dir():
        return []
    hasil = []
    for folder in sorted(p for p in FOLDER_UPDATE.iterdir() if p.is_dir() and not p.name.startswith(("_", "."))):
        nama = folder.name
        txt = sorted((f for f in folder.iterdir() if f.suffix.lower() == ".txt"), key=urut_alami)
        if not txt:
            PERINGATAN.append(f"Folder update/{nama} dilewati: tidak ada file info.txt di dalamnya.")
            continue
        info = baca_info(txt[0])
        try:
            if info.get("periode"):
                mulai, selesai = urai_periode(" ".join(info["periode"]))
            elif info.get("mulai"):
                mulai = urai_periode(" ".join(info["mulai"]))[0]
                selesai = urai_periode(" ".join(info["selesai"]))[0] if info.get("selesai") else mulai
                if selesai < mulai:
                    raise ValueError("tanggal selesai lebih awal dari tanggal mulai")
            else:
                raise ValueError("baris 'periode:' belum diisi")
        except ValueError as e:
            PERINGATAN.append(f"Folder update/{nama} dilewati: {e}. Contoh yang benar -> periode: 28 September sd 4 Oktober 2026")
            continue
        judul = " ".join(info.get("judul", [])).strip() or re.sub(
            r"^\d{4}-\d{2}-\d{2}[ _-]*", "", nama).replace("-", " ").replace("_", " ").strip().title()
        k_mentah = " ".join(info.get("kategori", [])).strip()
        k_norm = re.sub(r"[^a-z]", "", k_mentah.lower())
        k_norm = ALIAS_KATEGORI.get(k_norm, k_norm) or "lainnya"
        label = KATEGORI.get(k_norm) or {"id": k_mentah.title(), "en": k_mentah.title()}
        awalan = slug_teks(nama)
        fotos, srcs = [], []
        berkas = sorted((f for f in folder.iterdir() if f.suffix.lower() in EKSTENSI_FOTO), key=urut_alami)
        for i, f in enumerate(berkas, 1):
            sudah = simpan_foto_update(f, awalan, i)
            if sudah:
                fotos.append(sudah)
                srcs.append(f.relative_to(BASE).as_posix())
        hasil.append({
            "id": awalan,
            "judul": {"id": judul, "en": " ".join(info.get("judul_en", [])).strip() or judul},
            "kat": k_norm, "label": label, "src": srcs,
            "mal": " ".join(info.get("mal", [])).strip(), "kota": " ".join(info.get("kota", [])).strip(),
            "mulai": mulai, "selesai": selesai,
            "isi": {"id": info.get("deskripsi", []), "en": info.get("deskripsi_en") or info.get("deskripsi", [])},
            "foto": fotos,
        })
    hasil.sort(key=lambda u: (u["mulai"], u["selesai"], u["id"]), reverse=True)
    return hasil


def status_update(u: dict, hari: date) -> str:
    return "akan" if hari < u["mulai"] else ("selesai" if hari > u["selesai"] else "jalan")


def kartu_update(u: dict, hari: date, ringkas: bool = False, terbuka: bool = False) -> str:
    judul = u["judul"][LANG]
    lokasi = " · ".join(x for x in (u["mal"], u["kota"]) if x)
    st = status_update(u, hari)
    batas = int(getattr(KID, "UPDATE_FOTO_TAMPIL_RINGKAS", 3)) if ringkas else int(getattr(KID, "UPDATE_FOTO_TAMPIL", 6))
    foto_html = "".join(
        f'<img class="upd-img{" extra" if i >= batas else ""}" src="{aset(t)}" data-besar="{aset(b_)}" '
        f'data-grup="{u["id"]}" alt="{escape(judul + (" - " + u["mal"] if u["mal"] else ""))}" loading="lazy">'
        for i, (t, b_) in enumerate(u["foto"])
    )
    if foto_html:
        n = len(u["foto"])
        lebih = (
            f'<button class="upd-lebih" type="button" data-n="{n}" aria-expanded="false">'
            f'{escape(T["foto_lihat"].format(n=n))}</button>' if n > batas else ""
        )
        galeri = f'<div class="upd-foto" data-n="{2 if min(n, batas) == 4 else min(n, 3)}">{foto_html}</div>{lebih}'
    else:
        galeri = f'<p class="upd-kosong">{escape(T["foto_segera"])}</p>'
    periode = format_periode(u["mulai"], u["selesai"], LANG)
    if ringkas:
        # satu baris per event; foto dan deskripsi baru dimuat saat baris dibuka (foto di dalam <details> yang tertutup tidak diunduh)
        cari = " ".join((judul, u["mal"], u["kota"], u["label"][LANG], periode)).lower()
        th = (f'<img class="upd-th" src="{aset(u["foto"][0][0])}" alt="" loading="lazy">' if u["foto"]
              else '<span class="upd-th kosong" aria-hidden="true"></span>')
        return (
            f'<details class="upd upd-r" id="update-{u["id"]}" data-kat="{u["kat"]}" data-status="{st}" '
            f'data-mulai="{u["mulai"].isoformat()}" data-selesai="{u["selesai"].isoformat()}" '
            f'data-cari="{escape(cari)}"{" open" if terbuka else ""}>'
            f'<summary class="upd-s">{th}<span class="upd-s-teks"><h3 class="upd-s-judul">{escape(judul)}</h3>'
            f'<span class="upd-s-meta">{escape(periode)}{" · " + escape(lokasi) if lokasi else ""}</span></span>'
            f'<span class="badge st-{st}">{escape(T["st_" + st])}</span><span class="upd-s-panah" aria-hidden="true"></span></summary>'
            f'<div class="upd-isi"><div class="upd-kepala"><span class="upd-tag">{escape(u["label"][LANG])}</span></div>'
            f'{paragraf(u["isi"][LANG])}{galeri}</div></details>'
        )
    return (
        f'<article class="upd" id="update-{u["id"]}" data-kat="{u["kat"]}" data-status="{st}" '
        f'data-mulai="{u["mulai"].isoformat()}" data-selesai="{u["selesai"].isoformat()}">'
        f'<div class="upd-kepala"><span class="badge st-{st}">{escape(T["st_" + st])}</span>'
        f'<span class="upd-tag">{escape(u["label"][LANG])}</span></div>'
        f'<h3>{escape(judul)}</h3>'
        f'<p class="upd-meta"><span>{escape(format_periode(u["mulai"], u["selesai"], LANG))}</span>'
        f'{"<span>" + escape(lokasi) + "</span>" if lokasi else ""}</p>'
        f'{paragraf(u["isi"][LANG])}{galeri}</article>'
    )


def bagian_update() -> str:
    if not UPDATE:
        return ""
    hari = date.today()
    urut = []
    for u in UPDATE:
        if all(u["kat"] != k for k, _ in urut):
            urut.append((u["kat"], u["label"][LANG]))
    chips = ""
    if len(urut) > 1:
        chips = '<div class="chips" role="group" aria-label="' + escape(T["filter"]) + '">' + (
            f'<button class="chip on" type="button" data-kat="semua" aria-pressed="true">{escape(T["semua"])}</button>'
            + "".join(f'<button class="chip" type="button" data-kat="{k}" aria-pressed="false">{escape(lb)}</button>'
                      for k, lb in urut)
        ) + "</div>"
    n_upd = len(UPDATE)
    ringkas = n_upd > int(getattr(KID, "UPDATE_RINGKAS_MULAI", 3))
    terbuka_n = int(getattr(KID, "UPDATE_TERBUKA", 1))
    if ringkas:
        batch = int(getattr(KID, "UPDATE_PER_HALAMAN_RINGKAS", 5))
        kartu = "".join(kartu_update(u, hari, True, i < terbuka_n) for i, u in enumerate(UPDATE))
        alat = ""
        if n_upd > int(getattr(KID, "UPDATE_CARI_MULAI", 10)):
            # banyak event: kolom cari + saringan status
            status_chip = (
                '<div class="chips chips-st" role="group" aria-label="' + escape(T["filter_status"]) + '">'
                f'<button class="chip on" type="button" data-st="semua" aria-pressed="true">{escape(T["semua"])}</button>'
                + "".join(f'<button class="chip" type="button" data-st="{k}" aria-pressed="false">{escape(T["st_" + k])}</button>'
                          for k in ("jalan", "akan", "selesai"))
                + "</div>")
            alat += (f'<div class="upd-tools"><input class="upd-cari" type="search" placeholder="{escape(T["cari"])}" '
                     f'aria-label="{escape(T["cari_label"])}" autocomplete="off">{status_chip}</div>')
        if n_upd > int(getattr(KID, "UPDATE_FILTER_MULAI", 6)):
            alat += chips   # saringan jenis event
        if alat or n_upd > batch:
            alat += '<p class="upd-hasil" aria-live="polite"></p>'
        alat += f'<p class="upd-kosong-cari" hidden>{escape(T["kosong_cari"])}</p>'
        chips = ""
    else:
        batch = int(getattr(KID, "UPDATE_PER_HALAMAN", 6))
        kartu = "".join(kartu_update(u, hari) for u in UPDATE)
        alat = chips
    return f"""
<section class="sec"><div class="inner">
<h2>{escape(T['upd_judul'])}</h2>
<p class="upd-sub">{escape(T['upd_sub'])}</p>
{alat}
<div class="upd-list{' ringkas' if ringkas else ''}" data-batch="{batch}">{kartu}</div>
<div class="upd-lagi"><button class="btn-lagi" type="button" hidden>{escape(T['lagi'])}</button></div>
</div></section>
"""


# =============================================================================
# DATA DARI PANEL ADMIN: data/galeri.json dan data/instagram.json
# =============================================================================

IG_URL = re.compile(r"^https://(?:www\.)?instagram\.com/(?:p|reel|reels|tv)/[A-Za-z0-9_-]+/?(?:\?[^\s#]*)?$")
GALERI: dict = {}       # isi data/galeri.json
INSTAGRAM: dict = {}    # nama mal -> daftar tautan postingan Instagram


def muat_json(nama: str):
    path = FOLDER_DATA / nama
    if not path.is_file():
        return None
    try:
        return json.loads(baca_teks(path))
    except ValueError as e:
        PERINGATAN.append(f"data/{nama} tidak bisa dibaca ({e}); diabaikan. Perbaiki lewat Panel Admin atau hapus file-nya.")
        return None


def muat_data() -> None:
    g = muat_json("galeri.json")
    GALERI.clear()
    if isinstance(g, dict):
        GALERI.update(g)
    ig = muat_json("instagram.json")
    INSTAGRAM.clear()
    if isinstance(ig, dict):
        for mal, urls in ig.items():
            urls = [urls] if isinstance(urls, str) else (urls if isinstance(urls, list) else [])
            bagus = []
            for u in urls:
                u = (u.get("url") if isinstance(u, dict) else u) or ""
                u = str(u).strip()
                if IG_URL.match(u):
                    bagus.append(u)
                elif u:
                    PERINGATAN.append(f"Instagram untuk \"{mal}\": tautan \"{u}\" dilewati (harus berupa link postingan "
                                      "instagram.com/p/..., /reel/... atau /tv/...).")
            if bagus:
                INSTAGRAM[str(mal).strip().lower()] = bagus


def keterangan(d: dict) -> str:
    return (d.get("ket_en") if LANG == "en" else d.get("ket")) or d.get("ket") or ""


def galeri_kegiatan() -> list:
    """Foto Galeri kegiatan (beranda): daftar dari data/galeri.json kalau ada, kalau tidak dari GALERI_HOME di konten.py.
    Mengembalikan [(nama_file, keterangan)]."""
    daftar = GALERI.get("kegiatan")
    if isinstance(daftar, list):
        hasil = []
        for d in daftar:
            if not isinstance(d, dict) or not d.get("file"):
                continue
            if not cari_file(str(d["file"])):
                PERINGATAN.append(f"Galeri kegiatan: file \"{d['file']}\" tidak ditemukan; dilewati.")
                continue
            hasil.append((str(d["file"]), keterangan(d)))
        return hasil
    return list(K.GALERI_HOME)


# =============================================================================
# PORTOFOLIO TERBARU: satu folder di portofolio/ = satu proyek (info.txt + foto)
# =============================================================================

def muat_proyek() -> list:
    """Baca folder portofolio/. Mirip update/, tetapi 'periode' boleh kosong
    (tanggal diambil dari awalan nama folder, contoh 2026-10-05_nama-proyek)."""
    if not FOLDER_PORTO.is_dir():
        return []
    hasil = []
    for folder in sorted(p for p in FOLDER_PORTO.iterdir() if p.is_dir() and not p.name.startswith(("_", "."))):
        nama = folder.name
        txt = sorted((f for f in folder.iterdir() if f.suffix.lower() == ".txt"), key=urut_alami)
        if not txt:
            PERINGATAN.append(f"Folder portofolio/{nama} dilewati: tidak ada file info.txt di dalamnya.")
            continue
        info = baca_info(txt[0])
        mulai = selesai = None
        try:
            if info.get("periode"):
                mulai, selesai = urai_periode(" ".join(info["periode"]))
        except ValueError as e:
            PERINGATAN.append(f"Portofolio {nama}: periode tidak dipakai ({e}).")
        if mulai is None:
            m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", nama)
            try:
                mulai = selesai = date(int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None
            except ValueError:
                mulai = selesai = None
        judul = " ".join(info.get("judul", [])).strip() or re.sub(
            r"^\d{4}-\d{2}-\d{2}[ _-]*", "", nama).replace("-", " ").replace("_", " ").strip().title()
        k_mentah = " ".join(info.get("kategori", [])).strip()
        k_norm = re.sub(r"[^a-z]", "", k_mentah.lower())
        k_norm = ALIAS_KATEGORI.get(k_norm, k_norm) or "lainnya"
        label = KATEGORI.get(k_norm) or {"id": k_mentah.title(), "en": k_mentah.title()}
        awalan = slug_teks(nama)
        fotos, srcs = [], []
        berkas = sorted((f for f in folder.iterdir() if f.suffix.lower() in EKSTENSI_FOTO), key=urut_alami)
        for i, f in enumerate(berkas, 1):
            sudah = simpan_foto_update(f, awalan, i, "p")
            if sudah:
                fotos.append(sudah)
                srcs.append(f.relative_to(BASE).as_posix())
        hasil.append({
            "id": awalan,
            "judul": {"id": judul, "en": " ".join(info.get("judul_en", [])).strip() or judul},
            "kat": k_norm, "label": label, "src": srcs,
            "klien": " ".join(info.get("klien", [])).strip(),
            "mal": " ".join(info.get("mal", [])).strip(), "kota": " ".join(info.get("kota", [])).strip(),
            "mulai": mulai, "selesai": selesai,
            "isi": {"id": info.get("deskripsi", []), "en": info.get("deskripsi_en") or info.get("deskripsi", [])},
            "foto": fotos,
        })
    hasil.sort(key=lambda p: (p["mulai"] or date.min, p["id"]), reverse=True)
    return hasil


def kartu_proyek(p: dict, ringkas: bool = False, lebih: bool = False) -> str:
    judul = p["judul"][LANG]
    grup = "pr-" + p["id"]
    alt = judul + (" - " + p["mal"] if p["mal"] else "")
    meta = [x for x in (p["klien"], p["mal"], p["kota"]) if x]
    if p["mulai"]:
        meta.append(format_periode(p["mulai"], p["selesai"], LANG))
    foto_html = []
    for i, (t, b_) in enumerate(p["foto"]):
        kelas = "proyek-img" + ("" if i == 0 else (" proyek-thumb" if i <= 3 and not ringkas else " proyek-extra"))
        foto_html.append(
            f'<img class="{kelas}" src="{aset(t)}" data-besar="{aset(b_)}" data-grup="{grup}" '
            f'alt="{escape(alt)}" loading="lazy">')
    if foto_html:
        cover = foto_html[0]
        thumbs = "".join(foto_html[1:])
        n = len(p["foto"])
        jml = f'<span class="proyek-jml">{escape(T["proyek_foto"].format(n=n))}</span>' if n > 1 else ""
        media = f'<div class="proyek-media">{cover}{jml}</div>'
        strip = f'<div class="proyek-strip">{thumbs}</div>' if thumbs else ""
    else:
        media = f'<div class="proyek-media proyek-kosong"><span>{escape(p["label"][LANG])}</span></div>'
        strip = ""
    return (
        f'<article class="proyek{" lebih" if lebih else ""}" id="proyek-{p["id"]}" data-kat="{p["kat"]}">{media}'
        f'<div class="proyek-isi"><span class="upd-tag">{escape(p["label"][LANG])}</span>'
        f'<h3>{escape(judul)}</h3>'
        f'{"<p class=proyek-meta>" + escape(" · ".join(meta)) + "</p>" if meta else ""}'
        f'{paragraf(p["isi"][LANG])}{strip}</div></article>'
    )


def bagian_proyek() -> str:
    if not PROYEK:
        return ""
    maks = int(getattr(KID, "PROYEK_MAKS", 12))
    kartu = "".join(kartu_proyek(p) for p in PROYEK[:maks])
    return f"""
<section class="sec" id="proyek"><div class="inner">
<h2>{escape(T['proyek_judul'])}</h2>
<p class="sub">{escape(T['proyek_sub'])}</p>
<div class="proyek-grid">{kartu}</div>
</div></section>
"""


# =============================================================================
# VIDEO YOUTUBE
# =============================================================================

def id_youtube(s: str) -> str:
    """Ambil kode video dari link YouTube (atau terima kodenya langsung)."""
    s = s.strip()
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})", s)
    return m.group(1) if m else s


def url_kanal() -> str:
    kanal = getattr(V, "KANAL_ID", "") if V else ""
    manual = getattr(V, "KANAL_URL", "") if V else ""
    if manual:
        return manual
    return f"https://www.youtube.com/channel/{kanal}/videos" if kanal else ""


def kartu_video(v: dict) -> str:
    vid = id_youtube(v["id"])
    judul = teks_bahasa(v.get("judul", ""))
    mulai, selesai = int(v.get("mulai") or 0), int(v.get("selesai") or 0)
    embed = f"https://www.youtube-nocookie.com/embed/{vid}?autoplay=1&rel=0&modestbranding=1&playsinline=1"
    watch = f"https://www.youtube.com/watch?v={vid}"
    if mulai:
        embed += f"&start={mulai}"
        watch += f"&t={mulai}s"
    if selesai:
        embed += f"&end={selesai}"
    thumb = f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
    putar = escape(f"{T['putar']}: {judul}")
    return (
        '<figure class="vid">'
        f'<button class="vid-btn" type="button" data-embed="{escape(embed)}" data-judul="{escape(judul)}" aria-label="{putar}">'
        f'<img src="{thumb}" alt="" loading="lazy" onerror="this.remove()">'
        '<span class="vid-play" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg></span></button>'
        f'<figcaption><span>{escape(judul)}</span>'
        f'<a href="{escape(watch)}" target="_blank" rel="noopener">{escape(T["tonton"])}</a></figcaption></figure>'
    )


def bagian_video(ringkas: bool = False) -> str:
    """Pemutar yang selalu memuat video TERBARU kanal YouTube WRS (lewat daftar putar "upload" kanal),
    ditambah video pilihan manual dari video.py (opsional)."""
    kanal = getattr(V, "KANAL_ID", "").strip() if V else ""
    otomatis = bool(kanal) and bool(getattr(V, "VIDEO_TERBARU_OTOMATIS", True))
    pilihan = list(getattr(V, "VIDEO", []) or []) if V else []
    if not otomatis and not pilihan:
        return ""
    utama = ""
    if otomatis:
        daftar_putar = "UU" + kanal[2:] if kanal.startswith("UC") else kanal   # UC... -> UU... = semua upload kanal
        embed = (f"https://www.youtube-nocookie.com/embed/videoseries?list={escape(daftar_putar)}"
                 "&rel=0&modestbranding=1&playsinline=1")
        judul = T["video_judul"]
        utama = (
            '<div class="vids solo"><figure class="vid vid-otomatis">'
            f'<iframe class="vid-frame" src="{embed}" title="{escape(judul)}" loading="lazy" '
            'allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>'
            f'<figcaption><span>{escape(T["video_lain"])}</span>'
            f'<a href="{escape(url_kanal())}" target="_blank" rel="noopener">{escape(T["tonton"])}</a></figcaption></figure></div>'
        )
    manual = ""
    if pilihan:
        kartu = "".join(kartu_video(v) for v in pilihan)
        solo = " solo" if len(pilihan) == 1 else ""
        sub = f'<h3 class="vid-sub">{escape(T["video_pilihan"])}</h3>' if otomatis else ""
        manual = f'{sub}<div class="vids{solo}">{kartu}</div>'
    kanal_url = url_kanal()
    tombol_kanal = (f'<p class="vid-kanal"><a class="btn gold" href="{escape(kanal_url)}" target="_blank" '
                    f'rel="noopener">{escape(T["video_kanal"])}</a></p>') if kanal_url else ""
    sub_teks = f'<p class="sub">{escape(T["video_sub"])}</p>' if otomatis else ""
    if ringkas:
        return f"""
<section class="sec video-sec video-ringkas"><div class="inner vid-kolom">
<div class="vid-teks"><h2>{escape(T['video_judul'])}</h2>{sub_teks}{tombol_kanal}</div>
<div class="vid-isi">{utama}{manual}</div>
</div></section>
"""
    return f"""
<section class="sec video-sec"><div class="inner">
<h2>{escape(T['video_judul'])}</h2>
{sub_teks}
<div class="vid-isi">{utama}{manual}</div>
{tombol_kanal}
</div></section>
"""


# =============================================================================
# HALAMAN
# =============================================================================

# =============================================================================
# BAGIAN BERANDA YANG BARU (hero foto, teks berjalan, spesialisasi, dst.)
# =============================================================================

def hero_foto() -> tuple:
    """Latar hero: foto-foto bergantian (crossfade) dengan gerak zoom pelan."""
    nama = getattr(K, "HERO_FOTO", None) or [f for f, _ in galeri_kegiatan()[:5]]
    urls = [u for u in (img_url(n, 1600) for n in nama) if u]
    if not urls:
        return "", ""
    n = len(urls)
    kf = ""
    if n > 1:
        e = 100 / n
        kf = (
            "<style>@keyframes herogeser{0%{opacity:0;transform:scale(1)}5%{opacity:1}"
            f"{e:.2f}%{{opacity:1}}{e + 5:.2f}%{{opacity:0;transform:scale(1.1)}}100%{{opacity:0;transform:scale(1.1)}}}}</style>"
        )
    per = 7
    slide = "".join(
        f'<i style="background-image:url(\'{aset(u)}\');animation-delay:{k * per}s"></i>' for k, u in enumerate(urls)
    )
    return f'<span class="hero-bg" aria-hidden="true" style="--total:{n * per}s">{slide}</span>', kf


def koin_html(logo: str) -> str:
    """Logo sebagai koin emas 3D: dua sisi + tepi bertumpuk. Digerakkan oleh app.js mengikuti kursor."""
    tepi = "".join(f'<i style="--z:{z}px"></i>' for z in range(-8, 9))
    return (
        '<div class="koin-wrap"><div class="koin"><span class="koin-cahaya"></span><span class="koin-cincin"></span>'
        f'<div class="koin-badan">{tepi}'
        f'<img class="koin-belakang" src="{logo}" alt="">'
        f'<img class="koin-muka" src="{logo}" alt="Logo {escape(NAMA)}">'
        '<span class="koin-kilau"></span></div><span class="koin-bayangan"></span></div></div>'
    )


def bagian_ticker() -> str:
    _, total = daftar_mal()
    kata = [T["tk_eo"]] + [e["judul"] for e in K.EVENT_TIPE] + [
        T["tk_sejak"], T["tk_mal"].format(total=total), T["tk_konsul"]]
    himpunan = "".join(f'<span class="tk">{escape(k)}</span>' for k in kata * 2)
    durasi = max(30, len(kata) * 2 * 4)
    return (
        f'<div class="ticker" aria-hidden="true"><div class="run" style="--dur:{durasi}s"><div class="run-track">'
        f'<div class="run-set">{himpunan}</div><div class="run-set">{himpunan}</div></div></div></div>'
    )


def bagian_spesialisasi() -> str:
    kartu = []
    for e in K.EVENT_TIPE:
        url = img_url(e["foto"][0]) if e.get("foto") else ""
        gambar = f'<img src="{aset(url)}" alt="{escape(e["judul"])}" loading="lazy">' if url else ""
        kartu.append(
            f'<a class="spes-kartu" href="event.html#{slug(e["judul"])}">{gambar}'
            f'<span class="spes-isi"><h3>{escape(e["judul"])}</h3><p>{escape(e["lead"])}</p>'
            f'<span>{escape(T["baca"])} →</span></span></a>'
        )
    return f"""
<section class="sec"><div class="inner">
<h2>{escape(T['spes_judul'])}</h2>
<p class="sub">{escape(T['spes_sub'])}</p>
<div class="spes">{''.join(kartu)}</div>
</div></section>
"""


def pil_update_terbaru() -> str:
    """Pil kecil di hero: event terbaru + statusnya (status dihitung ulang di browser oleh app.js)."""
    if not UPDATE:
        return ""
    u = UPDATE[0]
    st = status_update(u, date.today())
    label = T["live_terbaru"] if st == "selesai" else T["st_" + st]
    lokasi = u["mal"] or u["kota"]
    return (
        f'<a class="hero-live st-{st}" href="event.html#update-{u["id"]}" data-mulai="{u["mulai"].isoformat()}" '
        f'data-selesai="{u["selesai"].isoformat()}"><i class="live-titik" aria-hidden="true"></i>'
        f'<b class="live-st">{escape(label)}</b><span class="live-judul">{escape(u["judul"][LANG])}'
        f'{" · " + escape(lokasi) if lokasi else ""}</span>'
        f'<span class="live-tgl">{escape(format_periode(u["mulai"], u["selesai"], LANG))}</span>'
        f'<span class="live-panah" aria-hidden="true">→</span></a>'
    )


def bagian_update_beranda() -> str:
    if not UPDATE:
        return ""
    hari = date.today()
    kartu = []
    for u in UPDATE[:3]:
        judul = u["judul"][LANG]
        lokasi = " · ".join(x for x in (u["mal"], u["kota"]) if x)
        if u["foto"]:
            gambar = f'<img class="upd-mini-foto" src="{aset(u["foto"][0][0])}" alt="{escape(judul)}" loading="lazy">'
        else:
            gambar = f'<div class="upd-mini-foto">{escape(u["label"][LANG])}</div>'
        st = status_update(u, hari)
        kartu.append(
            f'<a class="upd-mini" href="event.html#update-{u["id"]}" data-mulai="{u["mulai"].isoformat()}" '
            f'data-selesai="{u["selesai"].isoformat()}">{gambar}<span class="upd-mini-isi">'
            f'<span class="badge st-{st}">{escape(T["st_" + st])}</span><h3>{escape(judul)}</h3>'
            f'<p class="upd-mini-meta">{escape(format_periode(u["mulai"], u["selesai"], LANG))}'
            f'{" · " + escape(lokasi) if lokasi else ""}</p></span></a>'
        )
    return f"""
<section class="sec"><div class="inner">
<h2>{escape(T['upd_judul'])}</h2>
<p class="sub">{escape(T['upd_home_sub'])}</p>
<div class="upd-mini-grid" data-n="{len(kartu)}">{''.join(kartu)}</div>
<a class="lihat-semua" href="event.html">{escape(T['lihat_update'])} →</a>
</div></section>
"""


def bagian_alasan() -> str:
    data = getattr(K, "ALASAN", None) or BERANDA[LANG]["alasan"]
    kartu = "".join(
        f'<div class="alasan-kartu"><span class="ikon"><svg viewBox="0 0 24 24" aria-hidden="true">{IKON.get(ik, IKON["cek"])}</svg></span>'
        f'<h3>{escape(j)}</h3><p>{escape(t)}</p></div>'
        for ik, j, t in data
    )
    return f"""
<section class="sec"><div class="inner">
<h2>{escape(T['alasan_judul'])}</h2>
<div class="alasan">{kartu}</div>
</div></section>
"""


def bagian_alur() -> str:
    data = getattr(K, "ALUR", None) or BERANDA[LANG]["alur"]
    langkah = "".join(
        f'<div class="langkah"><b>{i}</b><h3>{escape(j)}</h3><p>{escape(t)}</p></div>'
        for i, (j, t) in enumerate(data, 1)
    )
    return f"""
<section class="sec"><div class="inner">
<h2>{escape(T['alur_judul'])}</h2>
<div class="alur">{langkah}</div>
</div></section>
"""


def bagian_mitra() -> str:
    nama = []
    for _, grup in K.MAL:
        for _, _, daftar in grup:
            nama += [m[0] if isinstance(m, tuple) else m for m in daftar[:3]]
    nama = nama[:48]
    baris = [nama[0::2], nama[1::2]]
    rows = []
    for i, isi in enumerate(baris):
        chips = "".join(f'<span class="mitra-chip">{escape(n)}</span>' for n in isi)
        balik = " balik" if i else ""
        rows.append(
            f'<div class="run{balik}" style="--dur:{max(40, len(isi) * 3)}s" aria-hidden="true"><div class="run-track">'
            f'<div class="run-set">{chips}</div><div class="run-set">{chips}</div></div></div>'
        )
    return f"""
<section class="sec mitra"><div class="inner">
<h2>{escape(T['mitra_judul'])}</h2>
</div>
{''.join(rows)}
<div class="inner"><a class="lihat-semua" href="lokasi.html">{escape(T['lihat_lokasi'])} →</a></div>
</section>
"""


def bagian_cta() -> str:
    return f"""
<section class="cta" data-partikel><div class="inner">
<h2>{escape(T['cta_judul'])}</h2>
<p>{escape(T['cta_sub'])}</p>
<div>{tombol(T['btn_wa'], wa_url(), 'wa')}{tombol(K.HERO['tombol_kedua'][0], K.HERO['tombol_kedua'][1], 'line')}</div>
</div></section>
"""


def bagian_layanan(gelap: bool = True, tautan: bool = True) -> str:
    _, total = daftar_mal()
    kartu = "".join(
        f'<div class="lay-kartu"><span class="ikon"><svg viewBox="0 0 24 24" aria-hidden="true">{IKON.get(ik, IKON["cek"])}</svg></span>'
        f'<h3>{escape(j)}</h3><p>{escape(t.replace("{n}", str(total)))}</p></div>'
        for ik, j, t in porto_data("layanan")
    )
    lihat = f'<a class="lihat-semua" href="{href_menu("portofolio")}">{escape(T["lay_lihat"])} →</a>' if tautan else ""
    kelas = "sec layanan" if gelap else "sec terang"
    return f"""
<section class="{kelas}"><div class="inner">
<h2>{escape(T['lay_judul'])}</h2>
<p class="sub">{escape(T['lay_sub'])}</p>
<div class="lay">{kartu}</div>
{lihat}
</div></section>
"""


def kunci_jenis(e: dict) -> str:
    j = e["judul"].lower()
    for kata, k in (("otomotif", "otomotif"), ("automotive", "otomotif"), ("multi", "multiproduk"),
                    ("furniture", "furniture"), ("bazaar", "bazaar"), ("bazar", "bazaar")):
        if kata in j:
            return k
    return slug_teks(j)


def sumber_foto_jenis() -> list:
    """Foto jenis event dari konten.py sebagai kandidat galeri: [(src_repo, kat, label_id, label_en, judul_id, judul_en)]."""
    hasil = []
    for e in KID.EVENT_TIPE:
        k = kunci_jenis(e)
        lab = KATEGORI.get(k) or {"id": e["judul"], "en": e["judul"]}
        for n in e.get("foto", []):
            f = cari_file(n)
            if f:
                hasil.append((f.relative_to(BASE).as_posix(), k, lab["id"], lab["en"], e["judul"], n))
    return hasil


def item_galeri() -> list:
    """Foto galeri portofolio. Urutan: foto tambahan dari Panel Admin, lalu foto jenis event (konten.py) dan
    dokumentasi event/proyek yang digilir per jenis. Foto yang disembunyikan lewat Panel Admin dilewati."""
    pf = GALERI.get("portofolio") if isinstance(GALERI.get("portofolio"), dict) else {}
    sembunyi = {str(x) for x in pf.get("sembunyi", []) if isinstance(x, str)}
    maks = int(getattr(KID, "GALERI_MAKS", 60))
    depan = []
    for d in pf.get("tambah", []) if isinstance(pf.get("tambah"), list) else []:
        if not isinstance(d, dict) or not d.get("file"):
            continue
        besar, kecil = img_url(str(d["file"])), img_url(str(d["file"]), 640)
        if not (besar and kecil):
            PERINGATAN.append(f"Galeri portofolio: file \"{d['file']}\" tidak ditemukan; dilewati.")
            continue
        k = re.sub(r"[^a-z]", "", str(d.get("kat", "")).lower()) or "lainnya"
        k = ALIAS_KATEGORI.get(k, k)
        label = (KATEGORI.get(k) or {"id": k.title(), "en": k.title()})[LANG]
        depan.append((k, label, aset(kecil), aset(besar), keterangan(d) or label))
    grup: dict = {}
    for e in K.EVENT_TIPE:
        k = kunci_jenis(e)
        label = (KATEGORI.get(k) or {"id": e["judul"], "en": e["judul"]})[LANG]
        for n in e.get("foto", []):
            f = cari_file(n)
            if f and f.relative_to(BASE).as_posix() in sembunyi:
                continue
            besar, kecil = img_url(n), img_url(n, 640)
            if besar and kecil:
                grup.setdefault(k, (label, []))[1].append((aset(kecil), aset(besar), e["judul"]))
    for sumber in (UPDATE, PROYEK):
        for u in sumber:
            lokasi = f" · {u['mal']}" if u["mal"] else ""
            for (kecil, besar), src in zip(u["foto"], u["src"]):
                if src in sembunyi:
                    continue
                grup.setdefault(u["kat"], (u["label"][LANG], []))[1].append(
                    (aset(kecil), aset(besar), u["judul"][LANG] + lokasi))
    daftar, putaran = list(depan), 0
    while len(daftar) < maks and any(len(v[1]) > putaran for v in grup.values()):
        for k, (label, isi) in grup.items():
            if len(isi) > putaran and len(daftar) < maks:
                daftar.append((k, label) + isi[putaran])
        putaran += 1
    return daftar


def bagian_galeri_porto() -> str:
    item = item_galeri()
    if not item:
        return ""
    urut = []
    for k, label, *_ in item:
        if all(k != x for x, _ in urut):
            urut.append((k, label))
    chips = ""
    if len(urut) > 1:
        chips = f'<div class="chips pf-chips" role="group" aria-label="{escape(T["gal_filter"])}">' + (
            f'<button class="chip pf-chip on" type="button" data-kat="semua" aria-pressed="true">{escape(T["semua"])}</button>'
            + "".join(f'<button class="chip pf-chip" type="button" data-kat="{k}" aria-pressed="false">{escape(lb)}</button>'
                      for k, lb in urut)
        ) + "</div>"
    kotak = "".join(
        f'<figure class="pf-item" data-kat="{k}"><img class="pf-img" src="{t}" data-besar="{b_}" data-grup="pf" '
        f'alt="{escape(ket)}" loading="lazy"><figcaption><span class="pf-tag">{escape(label)}</span>'
        f'<span>{escape(ket)}</span></figcaption></figure>'
        for k, label, t, b_, ket in item
    )
    return f"""
<section class="sec"><div class="inner">
<h2>{escape(T['gal_judul'])}</h2>
<p class="sub">{escape(T['gal_sub'])}</p>
{chips}
<div class="pf-grid">{kotak}</div>
</div></section>
"""


def bagian_industri() -> str:
    chips = "".join(f'<span class="mitra-chip">{escape(x)}</span>' for x in porto_data("industri"))
    return f"""
<section class="sec"><div class="inner">
<h2>{escape(T['ind_judul'])}</h2>
<div class="industri">{chips}</div>
</div></section>
"""


def bagian_jejak() -> str:
    nama_w = getattr(K, "NAMA_WILAYAH", {})
    baris, total = [], 0
    for _, grup in K.MAL:
        for label, _, daftar in grup:
            baris.append((nama_w.get(label, label), len(daftar)))
            total += len(daftar)
    if not baris:
        return ""
    baris.sort(key=lambda x: -x[1])
    mx = baris[0][1] or 1
    isi = "".join(
        f'<div class="jb"><span class="jb-nama">{escape(n)}</span>'
        f'<span class="jb-bar"><i style="--w:{c / mx:.3f}"></i></span><b>{c}</b></div>'
        for n, c in baris
    )
    return f"""
<section class="sec"><div class="inner">
<h2>{escape(T['jejak_judul'])}</h2>
<p class="sub">{escape(T['jejak_sub'].format(total=total))}</p>
<div class="jejak">{isi}</div>
<a class="lihat-semua" href="{FILE['lokasi']}">{escape(T['jejak_peta'])} →</a>
</div></section>
"""


def bagian_perjalanan() -> str:
    _, total = daftar_mal()
    item = "".join(
        f'<div class="perj-item"><span class="perj-th">{escape(th)}</span><h3>{escape(j.replace("{n}", str(total)))}</h3>'
        f'<p>{escape(t.replace("{n}", str(total)))}</p></div>'
        for th, j, t in porto_data("perjalanan")
    )
    return f"""
<section class="sec"><div class="inner">
<h2>{escape(T['per_judul'])}</h2>
<div class="perj">{item}</div>
</div></section>
"""


def tombol_buka(untuk: str, teks_buka: str, teks_tutup: str) -> str:
    return (f'<button class="buka" type="button" data-untuk="{untuk}" data-buka="{escape(teks_buka)}" '
            f'data-tutup="{escape(teks_tutup)}" aria-expanded="false" aria-controls="{untuk}">{escape(teks_buka)}</button>')


def tab_ui(kode: str, tabs: list) -> str:
    """Tab yang tetap terbaca tanpa JavaScript (semua panel tampil); dengan JS hanya satu panel yang terbuka."""
    nav, panel = [], []
    for i, (k, label, isi) in enumerate(tabs):
        on = i == 0
        nav.append(
            f'<button class="tab-btn{" on" if on else ""}" type="button" role="tab" id="tb-{kode}-{k}" '
            f'aria-controls="tp-{kode}-{k}" aria-selected="{"true" if on else "false"}" tabindex="{0 if on else -1}">'
            f'{escape(label)}</button>')
        panel.append(
            f'<div class="tab-panel{" on" if on else ""}" role="tabpanel" id="tp-{kode}-{k}" '
            f'aria-labelledby="tb-{kode}-{k}">{isi}</div>')
    return f'<div class="tabs-ui"><div class="tab-nav" role="tablist">{"".join(nav)}</div>{"".join(panel)}</div>'


def bagian_tentang() -> str:
    visi = "".join(f'<div class="vm-kartu"><h3>{escape(j)}</h3><p>{escape(t)}</p></div>' for j, t in K.VISI)
    misi = "".join(f"<li>{escape(m)}</li>" for m in K.MISI)
    profil = (f'<div class="t-profil"><div class="split-teks"><h3>{escape(K.PROFIL["judul"])}</h3>{paragraf(K.PROFIL["paragraf"])}</div>'
              f'{foto(K.PROFIL["foto"], "foto-about", K.PROFIL["judul"])}</div>')
    pendiri = (f'<div class="t-pendiri">{foto(K.PENDIRI["foto"], "potret", K.PENDIRI["nama"])}'
               f'<div><h3>{escape(K.PENDIRI["nama"])}</h3><p class="jab">{escape(K.PENDIRI["jabatan"])}</p>'
               f'{paragraf(K.PENDIRI["cerita"])}</div></div>')
    vm = (f'<div class="t-vm"><h3 class="vm-sub">{escape(T["visi"])}</h3><div class="vm-grid">{visi}</div>'
          f'<h3 class="vm-sub">{escape(T["misi"])}</h3><ul class="misi">{misi}</ul></div>')
    latar = f'<div class="t-latar"><h3>{escape(K.LATAR["judul"])}</h3><div class="latar-teks">{paragraf(K.LATAR["paragraf"])}</div></div>'
    tabs = tab_ui("tentang", [("profil", T["tab_profil"], profil), ("pendiri", T["tab_pendiri"], pendiri),
                              ("visimisi", T["visi_misi"], vm), ("latar", T["tab_latar"], latar)])
    return f'<section class="sec tentang" id="tentang"><div class="inner"><h2>{escape(T["tentang_judul"])}</h2>{tabs}</div></section>'


def bagian_portofolio() -> str:
    """Cuplikan Portofolio di beranda: beberapa foto terbaru + tombol ke halaman Portofolio (portofolio.html)."""
    item = item_galeri()[:5]
    if not item:
        return ""
    kotak = "".join(
        f'<figure class="pf-item" data-kat="{k}"><img class="pf-img" src="{t}" data-besar="{b_}" data-grup="pf-home" '
        f'alt="{escape(ket)}" loading="lazy"><figcaption><span class="pf-tag">{escape(label)}</span>'
        f'<span>{escape(ket)}</span></figcaption></figure>'
        for k, label, t, b_, ket in item)
    return f"""
<section class="sec porto-cuplik" id="portofolio"><div class="inner">
<h2>{escape(T['menu_porto'])}</h2>
<p class="sub">{escape(T['porto_home_sub'])}</p>
<div class="pf-grid" id="pf-grid-home">{kotak}</div>
<a class="btn gold porto-tombol" href="{FILE['portofolio']}">{escape(T['lihat_porto'])} →</a>
</div></section>
"""


def halaman_portofolio() -> str:
    """Halaman Portofolio sendiri: proyek terbaru, galeri foto, industri, jangkauan wilayah, dan perjalanan WRS."""
    _, total = daftar_mal()
    chips = [T["chip_eo"], T["chip_layanan"].format(n=len(porto_data("layanan"))), T["chip_lokasi"].format(n=total),
             T["chip_industri"].format(n=len(porto_data("industri")))]
    if PROYEK:
        chips.append(T["chip_proyek"].format(n=len(PROYEK)))
    return (kepala(T["porto_judul"], T["porto_sub"], chips) + bagian_proyek() + bagian_galeri_porto()
            + bagian_layanan(True, False) + bagian_industri() + bagian_jejak() + bagian_perjalanan() + bagian_cta())


def bagian_layanan_ringkas() -> str:
    _, total = daftar_mal()
    kartu = "".join(
        f'<div class="lay-kartu"><span class="ikon"><svg viewBox="0 0 24 24" aria-hidden="true">{IKON.get(ik, IKON["cek"])}</svg></span>'
        f'<h3>{escape(j)}</h3><p>{escape(t.replace("{n}", str(total)))}</p></div>'
        for ik, j, t in porto_data("layanan"))
    jenis = []
    for e in K.EVENT_TIPE:
        url = img_url(e["foto"][0], 640) if e.get("foto") else ""
        gambar = f'<img src="{aset(url)}" alt="" loading="lazy">' if url else ""
        jenis.append(f'<a class="jenis-mini" href="event.html#{slug(e["judul"])}">{gambar}'
                     f'<span><b>{escape(e["judul"])}</b><i>{escape(e["lead"])}</i></span></a>')
    return f"""
<section class="sec layanan lay-ringkas"><div class="inner">
<h2>{escape(T['lay_judul'])}</h2>
<p class="sub">{escape(T['lay_sub'])}</p>
<div class="lay">{kartu}</div>
<h3 class="lay-jenis">{escape(T['lay_jenis'])}</h3>
<div class="jenis-mini-grid">{''.join(jenis)}</div>
<a class="lihat-semua" href="event.html">{escape(T['lay_event_semua'])} →</a>
</div></section>
"""


def bagian_kenapa() -> str:
    data = getattr(K, "ALASAN", None) or BERANDA[LANG]["alasan"]
    alasan = "".join(
        f'<div class="alasan-kartu"><span class="ikon"><svg viewBox="0 0 24 24" aria-hidden="true">{IKON.get(ik, IKON["cek"])}</svg></span>'
        f'<h3>{escape(j)}</h3><p>{escape(t)}</p></div>' for ik, j, t in data)
    alur_d = getattr(K, "ALUR", None) or BERANDA[LANG]["alur"]
    langkah = "".join(f'<div class="langkah"><b>{i}</b><h3>{escape(j)}</h3><p>{escape(t)}</p></div>'
                      for i, (j, t) in enumerate(alur_d, 1))
    return f"""
<section class="sec kenapa"><div class="inner">
<h2>{escape(T['alasan_judul'])}</h2>
<div class="alasan">{alasan}</div>
<h3 class="alur-judul">{escape(T['alur_judul'])}</h3>
<div class="alur">{langkah}</div>
</div></section>
"""


def halaman_home() -> str:
    logo = aset(img_url(K.PERUSAHAAN["logo"], 512))
    kegiatan = galeri_kegiatan()
    galeri = "".join(
        f'<figure class="gal">{foto(f, "gal-img", ket, lazy=False)}<figcaption>{escape(ket)}</figcaption></figure>'
        for f, ket in kegiatan
    )
    bg, kf = hero_foto()
    kelas_hero = "hero hero-foto" if bg else "hero"
    galeri_html = ""
    if kegiatan:
        galeri_html = f"""<section class="sec galeri-kegiatan"><div class="inner">
<h2>{escape(K.GALERI_JUDUL)}</h2>
<div class="marquee" style="--dur:{max(len(kegiatan), 1) * K.GALERI_DETIK}s">
<div class="track"><div class="set">{galeri}</div><div class="set" aria-hidden="true">{galeri}</div></div>
</div>
</div></section>"""
    return f"""{kf}
<div class="{kelas_hero}" data-partikel>{bg}<div>
<span class="eyebrow">{escape(T['eyebrow'])}</span>
<h1>{escape(K.HERO['judul'])}</h1>
<p>{escape(K.HERO['deskripsi'])}</p>
{tombol(*K.HERO['tombol_utama'], 'gold')}{tombol(*K.HERO['tombol_kedua'], 'line')}
{pil_update_terbaru()}
</div>{koin_html(logo)}
<a class="scroll-cue" href="#stat"><span>{escape(T['scroll'])}</span><i></i></a></div>

{bagian_ticker()}

{bagian_statistik()}

{bagian_tentang()}

{bagian_portofolio()}

{bagian_layanan_ringkas()}

{bagian_update_beranda()}

{bagian_kenapa()}

{bagian_mitra()}

{galeri_html}
{bagian_video(True)}
{bagian_cta()}"""


def artikel_event(i: int, e: dict) -> str:
    kelas = "art rev" if i % 2 else "art"
    fotos = "".join(foto(f, "mo", e["judul"]) for f in e["foto"])
    return (
        f'<article class="{kelas}" id="{slug(e["judul"])}">'
        f'<div class="art-teks"><span class="art-no" aria-hidden="true">{i + 1:02d}</span><h2>{escape(e["judul"])}</h2>'
        f'<p class="lead">{escape(e["lead"])}</p>{paragraf(e["isi"])}</div>'
        f'<div class="mosaic">{fotos}</div></article>'
    )


def halaman_event() -> str:
    artikel = "".join(artikel_event(i, e) for i, e in enumerate(K.EVENT_TIPE))
    navigasi = "".join(
        f'<a href="#{slug(e["judul"])}"><b>{i + 1:02d}</b><span>{escape(e["judul"])}</span></a>'
        for i, e in enumerate(K.EVENT_TIPE)
    )
    chips = [T["chip_event"].format(n=len(K.EVENT_TIPE))]
    if UPDATE:
        chips.insert(0, T["chip_update"].format(n=len(UPDATE)))
    chips.append(T["chip_berkala"])
    return kepala(K.EVENT_JUDUL, K.EVENT_DESKRIPSI, chips) + bagian_update() + (
        f'<section class="sec"><div class="inner">'
        f'<h2>{escape(T["jenis_judul"])}</h2>'
        f'<div class="jenis"><nav class="jenis-nav" aria-label="{escape(T["jenis_nav"])}">{navigasi}</nav>'
        f'<div class="jenis-isi">{artikel}</div></div></div></section>'
    )


AREA_DATA: list = []   # diisi oleh daftar_mal(): area yang punya mal, untuk peta


def area_mal(nama: str, q: str, label: str):
    if not PT:
        return None
    teks = f"{nama} {q}".lower()
    for kata, kunci in PT.ATURAN:
        if kata in teks:
            return kunci
    return PT.LABEL_AREA.get(label)


def daftar_mal() -> tuple:
    nama_wilayah = getattr(K, "NAMA_WILAYAH", {})  # terjemahan nama wilayah (opsional)
    total, hasil, area_pakai, n_ig_total = 0, [], {}, 0
    for idx, (wilayah, grup) in enumerate(K.MAL):
        w_tampil = nama_wilayah.get(wilayah, wilayah)
        kelompok = []
        for label, kueri, daftar in grup:
            l_tampil = nama_wilayah.get(label, label)
            kartu, area_grup = [], []
            for m in daftar:
                total += 1
                nama, q = m if isinstance(m, tuple) else (m, f"{m} {kueri}".strip())
                url = "https://www.google.com/maps/search/?api=1&query=" + quote_plus(q)
                ak = area_mal(nama, q, label)
                if ak and ak in PT.AREA:
                    area_pakai[ak] = area_pakai.get(ak, 0) + 1
                    if ak not in area_grup:
                        area_grup.append(ak)
                cari = f"{nama} {l_tampil} {w_tampil} {label} {wilayah}".lower()
                ig = INSTAGRAM.get(nama.strip().lower(), [])
                if ig:
                    n_ig_total += 1
                tombol_ig = "".join(
                    f'<a class="mal-ig" href="{escape(u)}" target="_blank" rel="noopener" '
                    f'aria-label="{escape(T["ig_label"].format(nama=nama) + (f" ({i})" if len(ig) > 1 else ""))}" '
                    f'title="{escape(T["ig_judul"])}"><svg viewBox="0 0 24 24" aria-hidden="true">{IKON_IG}</svg>'
                    f'{f"<b>{i}</b>" if len(ig) > 1 else ""}</a>'
                    for i, u in enumerate(ig[:4], 1)
                )
                kartu.append(
                    f'<div class="mal" data-cari="{escape(cari)}" data-area="{ak or ""}" data-wil="w{idx}" '
                    f'data-nama="{escape(nama)}" data-ig="{1 if ig else 0}">'
                    f'<a class="mal-nama" href="{escape(url)}" target="_blank" rel="noopener">'
                    f'<span class="no">{total:02d}</span><span class="mal-teks">{escape(nama)}</span></a>{tombol_ig}</div>'
                )
            ke_peta = ""
            if area_grup:
                ke_peta = (f'<button class="ke-peta" type="button" data-areas="{",".join(area_grup)}">'
                           f'{escape(T["ke_peta"])}</button>')
            kelompok.append(
                f'<div class="kel"><div class="grp-baris"><h3 class="grp">{escape(l_tampil)}</h3>{ke_peta}</div>'
                f'<div class="malgrid">{"".join(kartu)}</div></div>'
            )
        hasil.append(f'<div class="wilayah"><h2 class="wil">{escape(w_tampil)}</h2>{"".join(kelompok)}</div>')
    IG_JUMLAH[0] = n_ig_total
    AREA_DATA[:] = [
        {"k": k, "n": PT.AREA[k][0 if LANG == "id" else 1], "lat": PT.AREA[k][2], "lng": PT.AREA[k][3]}
        for k in PT.AREA if k in area_pakai
    ] if PT else []
    return "".join(hasil), total


def statistik() -> list:
    """Angka di bawah hero: (angka, akhiran, label). Bisa diganti lewat STATISTIK di konten.py."""
    kustom = getattr(K, "STATISTIK", None)
    if kustom:
        return kustom
    berdiri = getattr(K, "TAHUN_BERDIRI", 2003)
    _, total = daftar_mal()
    return [
        (date.today().year - berdiri, "", T["st_tahun"]),
        (total, "", T["st_mal"]),
        (len(K.EVENT_TIPE), "", T["st_event"]),
    ]


def bagian_statistik() -> str:
    item = "".join(
        f'<div class="stat"><b data-n="{n}" data-akhiran="{escape(a)}">{n}{escape(a)}</b><span>{escape(l)}</span></div>'
        for n, a, l in statistik()
    )
    return f'<section class="stats" id="stat"><div class="inner">{item}</div></section>'


def halaman_lokasi() -> tuple:
    daftar, total = daftar_mal()
    n_area = len(AREA_DATA)
    nama_wilayah = getattr(K, "NAMA_WILAYAH", {})
    chips_wil = f'<button class="chip chip-wil on" type="button" data-wil="semua" aria-pressed="true">{escape(T["wilayah_semua"])}</button>' + "".join(
        f'<button class="chip chip-wil" type="button" data-wil="w{i}" aria-pressed="false">{escape(nama_wilayah.get(w, w))}</button>'
        for i, (w, _) in enumerate(K.MAL)
    )
    peta = ""
    if PT and AREA_DATA:
        data = json.dumps(AREA_DATA, ensure_ascii=False).replace("</", "<\\/")
        peta = f"""
<div class="peta-bungkus">
<div id="peta" class="peta" role="region" aria-label="{escape(T['peta_judul'])}"></div>
<div class="peta-aksi"><p class="peta-catatan">{escape(T['peta_catatan'])}</p>
<button class="chip" id="peta-semua" type="button">{escape(T['peta_semua'])}</button></div>
</div>
<script type="application/json" id="peta-data">{data}</script>
"""
    chips = [T["chip_lokasi"].format(n=total)]
    if n_area:
        chips.append(T["chip_area"].format(n=n_area))
    if IG_JUMLAH[0]:
        chips.append(T["chip_ig"].format(n=IG_JUMLAH[0]))
    chip_ig = (f'<button class="chip chip-ig" type="button" aria-pressed="false">'
               f'<svg viewBox="0 0 24 24" aria-hidden="true">{IKON_IG}</svg>{escape(T["ig_saja"])} ({IG_JUMLAH[0]})</button>'
               if IG_JUMLAH[0] else "")
    isi = kepala(T["lokasi_judul"], T["lokasi_sub"].format(total=total), chips) + f"""
<section class="sec"><div class="inner">
{peta}
<div class="cari" data-total="{total}">
<label for="cari">{escape(T['cari_label'])}</label>
<input id="cari" type="search" placeholder="{escape(T['cari_hint'])}" autocomplete="off">
<div class="chips" role="group">{chips_wil}{chip_ig}</div>
<p class="jumlah" id="jumlah" aria-live="polite">{escape(T['jumlah'].format(total=total))}</p>
</div>
{daftar}
<div class="kosong" id="kosong" hidden>{escape(T['kosong'])}</div>
</div></section>
""" + bagian_cta()
    return isi, total


def ikon_svg(nama: str) -> str:
    return f'<span class="ikon"><svg viewBox="0 0 24 24" aria-hidden="true">{IKON[nama]}</svg></span>'


def nomor_dari(teks: str) -> str:
    m = re.search(r"([+\d(][\d()\s+-]{7,}\d)", teks)
    return m.group(1) if m else teks


def rapikan_nomor(n: str) -> str:
    """628161415671 -> +62 816 1415 671 (bentuk lain ditampilkan apa adanya dengan tanda +)."""
    d = re.sub(r"\D", "", n)
    if d.startswith("62") and len(d) >= 11:
        return f"+62 {d[2:5]} {d[5:9]} {d[9:]}"
    return "+" + d


def tombol_salin(nilai: str) -> str:
    return f'<button class="salin" type="button" data-salin="{escape(nilai)}">{escape(T["salin"])}</button>'


def bagian_faq() -> str:
    data = getattr(K, "FAQ", None) or FAQ[LANG]
    item = "".join(
        f'<div class="faq-item"><h3><button class="faq-tanya" type="button" aria-expanded="false">'
        f'<span>{escape(q)}</span><i aria-hidden="true"></i></button></h3>'
        f'<div class="faq-jawab"><div><p>{escape(a)}</p></div></div></div>'
        for q, a in data
    )
    return f"""
<section class="sec faq"><div class="inner">
<h2>{escape(T['faq_judul'])}</h2>
<div class="faq-daftar">{item}</div>
</div></section>
"""


def halaman_kontak() -> str:
    alamat = "<br>".join(escape(x) for x in K.KONTAK["alamat"])
    telp = "".join(
        f'<div class="baris-salin"><span>{tautan_telepon(x)}</span>{tombol_salin(nomor_dari(x))}</div>'
        for x in K.KONTAK["telepon"]
    )
    email = escape(K.KONTAK["email"])
    sosmed = "".join(
        f'<a class="pil" href="{escape(u)}" target="_blank" rel="noopener">{escape(n)}<span>{escape(t)}</span></a>'
        for n, t, u in K.SOSMED
    )
    rute = "https://www.google.com/maps/dir/?api=1&destination=" + quote_plus(K.KANTOR_QUERY)
    opsi = "".join(
        f'<label class="opsi"><input type="radio" name="butuh" value="{escape(o)}"{" checked" if i == 0 else ""}>'
        f'<span>{escape(o)}</span></label>'
        for i, o in enumerate(T["opsi"])
    )
    kartu = f"""
<section class="sec kartu-sec"><div class="inner kartu-grid">
<div class="kartu-kontak utama">{ikon_svg('chat')}<h3>WhatsApp</h3><p>{escape(T['k_wa_sub'])}</p>
<p class="besar">{escape(rapikan_nomor(K.WA_NOMOR))}</p>{tombol(T['btn_wa'], wa_url(), 'wa')}</div>
<div class="kartu-kontak">{ikon_svg('telp')}<h3>{escape(T['k_telp'])}</h3>{telp}</div>
<div class="kartu-kontak">{ikon_svg('surel')}<h3>{escape(T['k_email'])}</h3>
<div class="baris-salin"><span><a href="mailto:{email}">{email}</a></span>{tombol_salin(K.KONTAK['email'])}</div></div>
<div class="kartu-kontak">{ikon_svg('pin')}<h3>{escape(T['k_alamat'])}</h3><p>{alamat}</p>
{tombol(T['rute'], rute, 'gold')}</div>
<div class="kartu-kontak lebar">{ikon_svg('bagi')}<h3>{escape(T['k_sosmed'])}</h3><div class="pils">{sosmed}</div></div>
</div></section>
"""
    return kepala(K.KONTAK["judul"], K.KONTAK["deskripsi"], [T["chip_gratis"], T["chip_wa"]]) + kartu + f"""
<section class="kontak"><div class="inner cols">
<div>
<h2>{escape(T['form_judul'])}</h2>
<p class="form-sub">{escape(T['form_sub'])}</p>
<form class="form" id="form-wa" data-wa="{escape(K.WA_NOMOR)}">
<label>{escape(T['f_nama'])}<input name="nama" required autocomplete="name"></label>
<label>{escape(T['f_usaha'])}<input name="usaha" autocomplete="organization"></label>
<fieldset class="opsi-grup"><legend>{escape(T['f_butuh'])}</legend>{opsi}</fieldset>
<label>{escape(T['f_pesan'])}<textarea name="pesan" required></textarea></label>
<button type="submit">{escape(T['f_kirim'])}</button>
<p class="form-info" hidden><a href="#" target="_blank" rel="noopener">{escape(T['wa_manual'])}</a></p>
</form>
</div>
<div>
<iframe title="{escape(T['peta'])}" src="{escape(maps_embed())}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
{tombol(T['btn_maps'], maps_url(), "gold")}{tombol(T['rute'], rute, "line")}
</div>
</div></section>
{bagian_faq()}
"""


def json_ld() -> str:
    data = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": NAMA,
        "foundingDate": "2003",
        "description": K.HERO["deskripsi"],
        "inLanguage": LANG,
        "email": K.KONTAK["email"],
        "telephone": K.KONTAK["telepon"][0],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": " ".join(K.KONTAK["alamat"]),
            "addressCountry": "ID",
        },
        "sameAs": [u for _, _, u in K.SOSMED],
        "makesOffer": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": j}}
            for _, j, _ in porto_data("layanan")
        ],
    }
    if SITE:
        data["url"] = SITE
    return json.dumps(data, ensure_ascii=False)


# =============================================================================
# PANEL ADMIN: halaman tunggal docs/admin.html (tidak muncul di menu, tidak diindeks mesin pencari)
# =============================================================================

def halaman_admin() -> str:
    kategori = [{"k": k, "l": v["id"]} for k, v in KATEGORI.items()]
    mal = []
    for _, grup in KID.MAL:
        for label, _, daftar in grup:
            for m in daftar:
                mal.append({"n": m[0] if isinstance(m, tuple) else m, "k": label})
    kegiatan_awal = []
    for (nama_f, ket_id), (_, ket_en) in zip(KID.GALERI_HOME, (KEN or KID).GALERI_HOME):
        f = cari_file(nama_f)
        if f:
            kegiatan_awal.append({"file": f.relative_to(BASE).as_posix(), "ket": ket_id, "ket_en": ket_en})
    porto_konten = [{"src": src, "kat": k, "judul": j} for src, k, _, _, j, _ in sumber_foto_jenis()]
    cfg = json.dumps({"repo": ADMIN_REPO, "kategori": kategori, "mal": mal, "kegiatan_awal": kegiatan_awal,
                      "porto_konten": porto_konten, "galeri_maks": int(getattr(KID, "GALERI_MAKS", 60))},
                     ensure_ascii=False).replace("</", "<\\/")
    csp = ("default-src 'none'; script-src 'self'; style-src 'self' https://fonts.googleapis.com; "
           "font-src https://fonts.gstatic.com; img-src 'self' data: blob: https://raw.githubusercontent.com https://avatars.githubusercontent.com; "
           "connect-src https://api.github.com; base-uri 'none'; form-action 'none'")
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<meta name="referrer" content="no-referrer">
<meta name="robots" content="noindex, nofollow">
<title>Panel Admin | {escape(NAMA)}</title>
<link rel="icon" type="image/png" href="images/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,800&family=Instrument+Sans:wght@400;500;600&display=swap">
<link rel="stylesheet" href="assets/admin.css?v={versi('admin.css')}">
</head>
<body>
<header class="ah"><a class="ah-brand" href="index.html"><img src="images/favicon.png" alt=""><span>Panel Admin</span></a>
<div class="ah-kanan"><a class="lihat" href="index.html">Lihat website</a><div id="bar-user" hidden></div></div></header>
<main id="app"><noscript><p class="kartu">Panel admin membutuhkan JavaScript. Aktifkan JavaScript di browser lalu muat ulang halaman ini.</p></noscript></main>
<div id="toast" class="toast" role="status" aria-live="polite"></div>
<script type="application/json" id="cfg">{cfg}</script>
<script src="assets/admin.js?v={versi('admin.js')}" defer></script>
</body>
</html>
"""


# =============================================================================
# BUILD
# =============================================================================

def bersihkan() -> None:
    OUT.mkdir(exist_ok=True)
    for item in OUT.iterdir():
        if item.name == "CNAME":  # dipakai GitHub Pages untuk domain sendiri
            continue
        shutil.rmtree(item) if item.is_dir() else item.unlink()
    IMG.mkdir(parents=True)


def tulis_bahasa(bahasa: str, folder: Path) -> int:
    """Bangun keempat halaman untuk satu bahasa. Mengembalikan jumlah halaman."""
    pakai(bahasa)
    folder.mkdir(exist_ok=True)
    lokasi, total = halaman_lokasi()
    halaman = {
        "home": (K.HERO["deskripsi"], halaman_home(), json_ld()),
        "event": (K.EVENT_DESKRIPSI, halaman_event(), json_ld()),
        "portofolio": (T["porto_sub"], halaman_portofolio(), json_ld()),
        "lokasi": (T["lokasi_meta"].format(total=total), lokasi, json_ld()),
        "kontak": (K.KONTAK["deskripsi"], halaman_kontak(), json_ld()),
    }
    for kode, (deskripsi, isi, ld) in halaman.items():
        (folder / FILE[kode]).write_text(kerangka(kode, deskripsi, isi, ld), encoding="utf-8")
    return len(halaman)


def buat_kartu_share() -> None:
    """Gambar 1200x630 untuk pratinjau saat link dibagikan (WhatsApp, LinkedIn, Facebook...). Foto hero + logo + nama."""
    try:
        from PIL import ImageDraw, ImageFont
        pakai("id")
        nama_foto = (getattr(K, "HERO_FOTO", None) or [f for f, _ in galeri_kegiatan()[:1]] or [""])[0]
        sumber = cari_file(nama_foto) if nama_foto else None
        lebar, tinggi = 1200, 630
        if sumber:
            dasar = ImageOps.fit(ImageOps.exif_transpose(Image.open(sumber)).convert("RGB"), (lebar, tinggi), Image.LANCZOS)
        else:
            dasar = Image.new("RGB", (lebar, tinggi), (27, 17, 8))
        # gelapkan dari kiri ke kanan supaya tulisan terbaca, foto tetap terlihat di kanan
        mask = Image.new("L", (lebar, 1))
        mask.putdata([int(240 - 150 * (x / lebar)) for x in range(lebar)])
        dasar = Image.composite(Image.new("RGB", (lebar, tinggi), (27, 17, 8)), dasar, mask.resize((lebar, tinggi)))
        gambar = ImageDraw.Draw(dasar)
        gambar.rectangle((0, tinggi - 14, lebar, tinggi), fill=(217, 152, 43))
        logo = cari_file(KID.PERUSAHAAN["logo"])
        if logo:
            lg = Image.open(logo).convert("RGBA")
            lg.thumbnail((230, 230))
            dasar.paste(lg, (72, 92), lg)
        try:
            def huruf(n):
                return ImageFont.load_default(size=n)
            gambar.text((72, 350), "PT. Wahana Rezeki", font=huruf(66), fill=(255, 247, 227))
            gambar.text((72, 424), "Sempurna", font=huruf(66), fill=(246, 217, 138))
            gambar.text((72, 520), T["eyebrow"], font=huruf(30), fill=(235, 217, 180))
        except TypeError:
            pass   # Pillow lama tanpa ukuran huruf: kartu tanpa teks (nama sudah tampil di judul pratinjau)
        dasar.save(IMG / "share.jpg", "JPEG", quality=86, optimize=True, progressive=True)
    except Exception as e:   # kartu share hanya pemanis; jangan sampai menggagalkan build
        PERINGATAN.append(f"Gambar pratinjau share tidak dibuat ({type(e).__name__}: {e}).")


def halaman_404() -> str:
    """Halaman 404 bermerek. GitHub Pages dan Hostinger menampilkannya untuk alamat yang salah."""
    pakai("id")
    isi = (f'<div class="phead" data-partikel><div class="inner"><h1>{escape(T["e404_judul"])}</h1><p>{escape(T["e404_isi"])}</p>'
           f'<div class="phead-chips"><span class="phead-chip">404</span></div>'
           f'<div class="e404-aksi">{tombol(T["e404_beranda"], "index.html", "gold")}{tombol(T["chat_wa"], wa_url(), "line")}</div>'
           f'</div></div>')
    return kerangka("home", T["e404_isi"], isi, "", f"{T['e404_judul']} | {NAMA}",
                    f'<base href="{SITE}"><meta name="robots" content="noindex">')


def build() -> None:
    bersihkan()
    shutil.copytree(BASE / "assets", OUT / "assets")
    (OUT / ".nojekyll").write_text("")
    logo_src = cari_file(KID.PERUSAHAAN["logo"])
    if logo_src:
        fav = Image.open(logo_src).convert("RGBA")
        fav.thumbnail((192, 192))
        fav.save(IMG / "favicon.png", "PNG", optimize=True)

    muat_data()
    UPDATE[:] = muat_update()
    PROYEK[:] = muat_proyek()
    if SITE:
        buat_kartu_share()
    halaman = tulis_bahasa("id", OUT)
    bahasa = ["id"]
    if KEN:
        halaman += tulis_bahasa("en", OUT / "en")
        bahasa.append("en")
    pakai("id")
    if ADMIN_AKTIF:
        (OUT / "admin.html").write_text(halaman_admin(), encoding="utf-8")

    if SITE:
        (OUT / "404.html").write_text(halaman_404(), encoding="utf-8")
        urls = "".join(
            f"<url><loc>{alamat_halaman(k, b)}</loc></url>" for b in bahasa for k in FILE
        )
        (OUT / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
            encoding="utf-8",
        )
        (OUT / "robots.txt").write_text(
            f"User-agent: *\nAllow: /\nDisallow: /admin.html\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")

    print(f"Selesai: {halaman} halaman ({', '.join(bahasa)}), {len(list(IMG.glob('*')))} file gambar -> {OUT}")
    print(f"Update event: {len(UPDATE)} event, {sum(len(u['foto']) for u in UPDATE)} foto dokumentasi")
    print(f"Portofolio terbaru: {len(PROYEK)} proyek, {sum(len(p['foto']) for p in PROYEK)} foto")
    for p in PERINGATAN:
        print("PERHATIAN:", p)
    if V and getattr(V, "KANAL_ID", "") and getattr(V, "VIDEO_TERBARU_OTOMATIS", True):
        print(f"Video YouTube: terbaru otomatis dari kanal {V.KANAL_ID}" +
              (f" + {len(V.VIDEO)} video pilihan" if getattr(V, "VIDEO", []) else ""))
    elif V and getattr(V, "VIDEO", []):
        print(f"Video YouTube: {len(V.VIDEO)} video pilihan")
    for dicari, dipakai in sorted(set(PENGGANTI)):
        print(f"Catatan: konten.py menulis \"{dicari}\", yang dipakai file \"{dipakai}\". Sebaiknya samakan namanya.")
    if HILANG:
        print("FOTO TIDAK DITEMUKAN (tampil sebagai kotak putus-putus):", ", ".join(sorted(set(HILANG))))
        print("  -> pastikan file-nya ada di folder foto/ pada GitHub dan namanya sama persis dengan di konten.py.")
    if "XXXX" in KID.WA_NOMOR:
        print("Peringatan: WA_NOMOR di konten.py belum diisi.")


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        import functools
        import http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print("Buka http://localhost:8000  (Ctrl+C untuk berhenti)")
        http.server.ThreadingHTTPServer(("", 8000), handler).serve_forever()
