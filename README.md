# Gerbang Malam

Website 3D malam hari dengan huruf raksasa NUCHO: masuk lewat gerbang bata, menyusuri taman kamboja, sampai ke meru beratap tujuh. Tempatnya fiktif. Dunianya dimodelkan dengan Blender lewat Python, lalu ditampilkan dengan Three.js.

## Menjalankan

Butuh Node.js 18 atau lebih baru.

```bash
npm install
npm run dev
```

Buka http://localhost:5247. Untuk hasil akhir, jalankan `npm run build`, lalu unggah isi folder `situs/` ke hosting statis mana pun.

## Isi repo

| Folder | Isi |
| --- | --- |
| `src/main.js` | Pemuatan aset, kamera yang mengikuti gulir, efek akhir, interaksi |
| `src/dunia.js` | Langit, bulan, kabut, rumput, huruf NUCHO, kelopak, kunang-kunang |
| `situs/` | Halaman siap pakai: HTML, CSS, font, model, dan tekstur |
| `blender/` | Skrip pembuat bangunan, bake cahaya, dan gambar galeri |
| `alat/mampat.mjs` | Mengecilkan model GLB dengan meshopt |

## Membangun ulang dari Blender

Tidak wajib, karena model dan tekstur jadi sudah ada di `situs/aset/`. Dibuat dengan Blender 5.2.

```bash
blender -b --python blender/cek.py                                    # render cek, simpan dunia.blend
blender -b --python blender/bake.py -- 64 1                           # sampel, skala tekstur (1 = penuh)
npm run mampat                                                        # dunia-mentah.glb ke situs/aset/dunia.glb
blender -b --python blender/detail.py -- kamboja,lentera,kolam 100 64 # gambar galeri
python blender/langit.py kamboja lentera kolam                        # pasang langit, butuh numpy dan Pillow
```

Hasil bake di `blender/bake/` berupa gambar mentah. Ubah ke WebP dengan nama yang sama dan taruh di `situs/aset/`.

## Font

Bricolage Grotesque dan Hanken Grotesk, keduanya berlisensi SIL Open Font License 1.1.

## Lisensi

Kode dan aset buatan sendiri memakai lisensi MIT (lihat `LICENSE`). Font tetap memakai lisensi aslinya (OFL 1.1).
