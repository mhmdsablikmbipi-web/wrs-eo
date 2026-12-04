# Jalankan SEKALI dari folder utama proyek:  python ganti_nama_menu.py
# Mengganti nama menu "Artikel Event" menjadi "Event Terbaru" di konten.py dan konten_en.py
# tanpa menimpa isi lain yang sudah Anda ubah di kedua file itu.
import io
GANTI = {
    "konten.py": [('("Artikel Event", "event")', '("Event Terbaru", "event")'),
                  ('EVENT_JUDUL = "Artikel event WRS"', 'EVENT_JUDUL = "Event terbaru WRS"')],
    "konten_en.py": [('("Event Articles", "event")', '("Latest Events", "event")'),
                     ('EVENT_JUDUL = "WRS event articles"', 'EVENT_JUDUL = "Latest WRS events"')],
}
for nama, pasangan in GANTI.items():
    with io.open(nama, encoding="utf-8") as f:
        s = f.read()
    for lama, baru in pasangan:
        if lama in s:
            s = s.replace(lama, baru); print("diganti  :", nama, "->", baru)
        elif baru in s:
            print("sudah     :", nama, "->", baru)
        else:
            print("TIDAK DITEMUKAN di", nama, ":", lama, "(ubah manual)")
    with io.open(nama, "w", encoding="utf-8", newline="") as f:
        f.write(s)
