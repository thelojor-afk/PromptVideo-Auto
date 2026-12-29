# PromptVideo-Auto

Generator video edukasi vertikal otomatis berbasis Python, Edge TTS, Pillow, dan FFmpeg.

## Fitur
- Target durasi 20 detik, resolusi 720x1280, 24 FPS.
- Narasi bahasa Indonesia (default: id-ID-ArdiNeural).
- Teks besar dengan kontras tinggi.
- Empat scene ilustrasi 2D sederhana.
- Musik latar sintetis buatan skrip.
- Hasil MP4 tersedia sebagai GitHub Actions Artifact selama 1 hari.

## Jadwal
Workflow dijadwalkan pukul 06.00, 12.00, 16.00, dan 19.00 WIB.
GitHub Actions memakai UTC; jadwal dapat sedikit terlambat.

## Menjalankan manual
Buka tab **Actions** → **PromptVideo Auto** → **Run workflow**.
Pilih slot 1 sampai 4. Setelah selesai, unduh artifact bernama `promptvideo-...`.

## Catatan
- Ini generator awal untuk uji kualitas, bukan sistem auto-publish.
- Edge TTS memerlukan koneksi internet saat proses render.
- Durasi audio/narasi dan hasil render perlu diuji melalui run pertama.
