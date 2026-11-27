# DESIGN.md — Deteksi Jenis Sampah Cerdas

Dokumen ini adalah sumber kebenaran tampilan aplikasi. Baca seluruhnya sebelum mengubah UI.
Setiap keputusan warna, huruf, jarak, dan kata-kata harus mengikuti dokumen ini.

## 0. Aturan yang tidak boleh dilanggar

- Jangan ubah logika model: `detector.py` (kecuali nilai warna `COLORS` agar sama dengan token di bawah), `model.keras`, urutan `CLASS_NAMES`, dan preprocessing (resize 224×224, nilai piksel 0–255, tanpa `/255`).
- Fitur wajib tugas harus selalu terlihat: upload gambar, gambar asli dan hasil berdampingan, informasi hasil (label, keyakinan, jumlah per kelas di mode grid).
- Aplikasi harus tetap bisa dideploy ke Streamlit Community Cloud. Tanpa library berat baru.
- CSS hanya boleh menarget class buatan sendiri berawalan `sk-`. Jangan menarget class internal Streamlit (`.st-emotion-cache-*`), karena berubah antar versi.

## 1. Konsep: "Lajur pemilahan"

Subjeknya tempat pemilahan sampah: tiga tong berkode warna. Tampilan mengambil bahasa itu, bukan bahasa dashboard AI umum.

- **Warna hanya berarti kelas.** Biru = Recyclable, Merah = Electronic, Hijau = Organic. Warna-warna ini tidak pernah dipakai untuk dekorasi, tombol, atau judul. Merek aplikasi sendiri netral (tinta dan kertas), supaya hijau tidak tertukar dengan kelas Organic. Versi sebelumnya memakai hijau sebagai warna merek dan itu membingungkan.
- **Satu momen yang diingat: kartu hasil berbentuk tutup tong.** Setelah gambar diperiksa, kelas hasil muncul sebagai blok warna penuh. Semua elemen lain dibuat tenang.
- **Struktur berarti informasi.** Garis, pembatas, dan kotak dipakai hanya jika membedakan isi. Tidak ada garis aksen di sisi kartu, tidak ada gradien, tidak ada bayangan dekoratif.

## 2. Token warna

Semua warna lolos kontras WCAG AA (teks putih di atas warna kelas: 5,1–6,1; warna kelas di atas kertas: 4,7–5,7).

| Token | Hex | Pemakaian |
|---|---|---|
| `--sk-ink` | `#14241C` | Teks utama, judul, tombol utama |
| `--sk-paper` | `#F5F7F4` | Latar halaman |
| `--sk-panel` | `#FFFFFF` | Latar panel dan kartu |
| `--sk-line` | `#D9DFD9` | Garis tipis 1px |
| `--sk-muted` | `#56635B` | Teks sekunder |
| `--sk-recyclable` | `#1F5FBF` | Kelas Recyclable |
| `--sk-electronic` | `#C62F2F` | Kelas Electronic |
| `--sk-organic` | `#2A7D46` | Kelas Organic |
| `--sk-unsure` | `#5E6A64` | "Tidak yakin" (abu-abu, bukan kelas) |

Aturan pemakaian:
1. Warna kelas selalu disertai teks nama kelas dan ikon. Jangan mengandalkan warna saja.
2. Tidak ada warna kuning/krem untuk catatan. Catatan memakai panel putih dengan garis `--sk-line` dan ikon info berwarna tinta.
3. Warna di gambar hasil (`COLORS` di `detector.py`) harus sama dengan token kelas: Recyclable (31, 95, 191), Electronic (198, 47, 47), Organic (42, 125, 70), Tidak yakin (94, 106, 100).

## 3. Tipografi

Dua keluarga huruf, di-host sendiri di folder `static/fonts/` (woff2, sekitar 90 KB total) dan didaftarkan lewat `.streamlit/config.toml` (`[[theme.fontFaces]]`, `font`, `headingFont`) dengan `server.enableStaticServing = true`. Jangan memakai `@import` Google Fonts di blok CSS: tidak andal dan butuh internet saat presentasi.

- **Judul:** Bricolage Grotesque, bobot 700 dan 800. Dipakai untuk judul halaman, nama kelas pada kartu hasil, dan angka besar.
- **Isi:** Instrument Sans, bobot 400, 500, 600. Dipakai untuk semua teks lain.
- Cadangan: `sans-serif` (sudah ada di `config.toml`).

Skala (rasio sekitar 1,25):

| Peran | Ukuran | Bobot | Tinggi baris |
|---|---|---|---|
| Nama kelas pada kartu hasil | 56px (HP: 40px) | 800 | 1,0 |
| Judul halaman | 36px (HP: 28px) | 800 | 1,1 |
| Judul bagian | 22px | 700 | 1,25 |
| Isi | 16px | 400 | 1,6 |
| Keterangan kecil | 14px | 500 | 1,4 |

Aturan: panjang baris maksimal 70 karakter, rata kiri di semua tempat (jangan rata tengah, kecuali satu baris pendek di keadaan kosong). Tidak ada teks HURUF KAPITAL untuk label. Pakai sentence case. Tidak ada satu kata berwarna di tengah judul.

## 4. Bentuk dan jarak

- Jarak dasar kelipatan 8px: 8, 16, 24, 32, 48.
- Radius berjenjang, bukan satu angka untuk semuanya:
  - 4px untuk input dan chip kecil,
  - 12px untuk panel dan gambar,
  - 20px hanya untuk kartu hasil (tutup tong),
  - 999px hanya untuk pil status.
- Tanpa bayangan. Pemisah memakai garis 1px `--sk-line`. Satu-satunya elemen yang terasa terangkat adalah kartu hasil, dan itu lewat warna penuh, bukan bayangan.
- Lebar konten maksimal 1100px, rata kiri, margin samping 24px (HP: 16px).

## 5. Tata letak

Prinsip posisi: tidak semua blok selebar penuh dan berbaris vertikal. Hasil adalah tokoh utama, jadi ia mendapat kolom lebih lebar dan jawabannya terlihat tanpa menggulir.

Aturan:
1. **Tanpa sidebar.** Mode pemeriksaan pindah ke kontrol segmented (`st.segmented_control`) di atas area upload. Sidebar dikecilkan/disembunyikan.
2. **Legenda kelas hanya satu tempat**: di kanan masthead, berupa teks biasa dengan titik warna, tanpa kotak berbingkai. Jangan diulang di sidebar atau di bawah judul.
3. **Kolom tidak sama lebar.** Pada hasil: kolom kiri 5/12 (Asli + batang peluang), kolom kanan 7/12 (Hasil, lebih besar).
4. **Kartu hasil menggantung di tepi foto Hasil**, bukan balok di bawah semuanya. Ia menimpa sudut kiri bawah foto Hasil (naik 40px, masuk 16px dari kiri), sehingga label kelas dan keyakinan langsung terbaca bersama foto.
5. **Rata kiri, margin tidak simetris**: konten dimulai dari garis kiri yang sama dengan judul. Judul halaman 36px, bukan banner raksasa.
6. Jarak vertikal tidak seragam: 48px antar bagian besar, 16px di dalam bagian. Jangan semua 24px.

```
Judul kiri (36px)                                      ● Recyclable  ● Electronic  ● Organic
--------------------------------------------------------------------------------------------
[ Satu objek | Banyak objek ]      (segmented, kiri)
[ unggah foto: dropzone selebar kolom kiri + petunjuk singkat di kanannya ]

Asli  (5/12)                         Hasil  (7/12)
+--------------+                     +-------------------------+
|     foto     |                     |       foto + label      |
+--------------+                     |                         |
                                     |                         |
Peluang tiap kelas                   +--+----------------------+
Organic     ████████████░░  96,3%       | Organic        96,3% |  <- kartu tutup tong, menimpa tepi foto
Recyclable  █░░░░░░░░░░░░░   3,1%       | keyakinan            |
Electronic  ░░░░░░░░░░░░░░   0,6%       +----------------------+
--------------------------------------------------------------------------------------------
Footer kiri, 14px
```

Mode grid: struktur sama. Di bawah foto Hasil, deretan `sk-tally` (empat angka) sejajar kiri; tabel detail tetap di dalam `st.expander`.

Pada HP: semua menumpuk satu kolom; urutan Hasil, kartu hasil, Asli, batang peluang.

## 6. Komponen

Semua class berawalan `sk-`.

**Masthead (`sk-mast`)**: tanpa banner dan tanpa kotak ikon. Satu baris: judul 36px di kiri, legenda kelas di kanan (titik warna + nama, teks biasa tanpa bingkai). Garis bawah 1px.

**Area upload kosong (`sk-empty`)**: panel putih, garis putus-putus 1px `--sk-line`, radius 12px. Ikon kamera garis (bukan emoji), judul 22px, satu kalimat petunjuk. Ini ajakan bertindak, bukan hiasan.

**Pasangan gambar (`sk-pair`)**: dua kolom sama lebar, rasio gambar dipertahankan, radius 12px, keterangan "Asli" dan "Hasil" di atas masing-masing gambar dengan teks 14px `--sk-muted`.

**Kartu hasil / tutup tong (`sk-verdict`)**: blok warna kelas penuh seukuran isinya (bukan selebar halaman), teks putih, radius 20px, padding 20px 28px, menimpa sudut kiri bawah foto Hasil (lihat bagian 5). Kiri: nama kelas 56px dan satu kalimat contoh benda. Kanan: keyakinan dalam persen (angka besar 800) dan kata "keyakinan". Ikon kelas 32px di pojok. Satu-satunya elemen yang berwarna penuh di halaman.

**Batang peluang (`sk-bars`)**: tiga baris, urutan tetap (Recyclable, Electronic, Organic), tinggi batang 10px, radius 999px, latar `--sk-line`, isi warna kelas, persen rata kanan. Animasi isi batang 400ms hanya saat hasil pertama muncul.

**Ringkasan grid (`sk-tally`)**: empat chip sejajar (Recyclable, Electronic, Organic, Tidak yakin), tiap chip berisi titik warna, nama, dan angka besar 28px. Chip putih berbingkai 1px, bukan berwarna penuh. Total petak ditulis sebagai satu baris teks di atasnya. Tabel detail petak di dalam `st.expander` berjudul "Detail tiap petak".

**Catatan (`sk-note`)**: panel putih, bingkai 1px, ikon info tinta di kiri, teks 16px. Dipakai untuk peringatan mode grid eksperimental dan keyakinan rendah.

**Ikon**: set SVG garis sendiri, 24px, goresan 2px, ujung bulat: kamera, daur ulang, steker, daun, info. Tidak memakai emoji, karena tampilannya berbeda di tiap perangkat.

**Footer**: satu baris 14px `--sk-muted`: "Muhammad Farhan Alafif · Informatika USK". Dipisah garis 1px.

## 7. Gerak

- Hanya dua: (1) isi batang peluang dan kartu hasil muncul saat hasil pertama tampil, 400ms, `ease-out`; (2) respons langsung terhadap aksi pengguna (hover tombol, fokus input) 120ms.
- Tidak ada animasi masuk pada setiap bagian, tidak ada hover bergerak pada kartu.
- Hormati `prefers-reduced-motion`: matikan animasi (1).

## 8. Bahasa

- Sentence case, kata kerja biasa, tanpa kalimat promosi. Tulis dari sudut pandang pengguna.
- Satu istilah untuk satu hal di seluruh aplikasi:

| Gunakan | Jangan |
|---|---|
| Periksa (tombol/aksi tab) | Deteksi, Analisis, Proses |
| Keyakinan | Confidence, Skor, Akurasi (untuk satu gambar) |
| Petak | Kotak, Grid cell |
| Tidak yakin | Unknown, Lainnya |
| Foto | Gambar (untuk yang diunggah pengguna) |

- Keadaan kosong: arahkan tindakan. Contoh: "Seret foto sampah ke sini, atau pilih dari perangkat."
- Pesan kesalahan menyebut apa yang salah dan cara memperbaikinya, tanpa permintaan maaf. Contoh: "Foto tidak bisa dibaca. Coba unggah ulang dalam format JPG atau PNG."
- Keyakinan di bawah 60%: "Keyakinan rendah. Foto mungkin berisi lebih dari satu objek atau kurang jelas."

## 9. Aksesibilitas dan responsif

- Kontras teks minimal 4,5:1 (semua token di atas sudah lolos).
- Fokus keyboard selalu terlihat: outline 2px `--sk-ink` dengan offset 2px.
- Semua gambar punya teks alternatif ("Foto asli", "Hasil klasifikasi: Organic").
- Di bawah 768px: kolom menumpuk, nama kelas 40px, tombol minimal 44px tingginya.

## 10. Yang harus dihindari

- Banner gradien hijau, kartu-kartu seragam dengan garis aksen di sisi kiri, label HURUF KAPITAL kecil di atas judul, string dipisah titik tengah ("A · B · C") untuk informasi penting, emoji sebagai ikon, bayangan abu-abu di semua kartu, kotak catatan kuning.
- Menambah warna baru di luar token. Jika perlu warna baru, tambahkan dulu ke bagian 2.

## 11. Daftar periksa sebelum selesai

- [ ] Hanya token di bagian 2 yang dipakai; tidak ada hex lain di CSS.
- [ ] Hijau hanya muncul untuk kelas Organic.
- [ ] Kartu hasil adalah satu-satunya blok berwarna penuh.
- [ ] Label, keyakinan, dan jumlah per kelas muncul; asli dan hasil berdampingan.
- [ ] Foto yang sama memberi label dan keyakinan yang sama seperti sebelum redesign.
- [ ] Tampilan HP (lebar 390px) rapi, tanpa gulir samping.
- [ ] Tidak ada error di terminal; build Streamlit Cloud tetap berhasil.
