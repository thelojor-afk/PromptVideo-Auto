# Persiapan API Publikasi Otomatis

Status: uploader YouTube terhubung ke workflow. Upload awal diatur sebagai Private untuk pengujian; keberhasilan tetap menunggu workflow dijalankan dengan GitHub Secret yang valid.

## Prinsip keamanan
- Jangan pernah menaruh API key, client secret, access token, refresh token, atau file OAuth JSON di source code.
- Simpan credential di GitHub repository Settings > Secrets and variables > Actions.
- Token hanya boleh diberikan oleh pemilik akun melalui OAuth resmi platform.
- Aktifkan publikasi hanya setelah uji privat/draft dan persetujuan pemilik akun.
- Jangan menampilkan token di log Actions.

## 1. YouTube Shorts (prioritas pertama)
Gunakan YouTube Data API v3 videos.insert dengan OAuth 2.0 dan scope https://www.googleapis.com/auth/youtube.upload.
Buat project di Google Cloud Console, aktifkan YouTube Data API v3, buat OAuth Client ID, lalu lakukan OAuth consent dengan akun/channel yang akan digunakan. Upload video memakai resumable upload.
GitHub Actions Secret tunggal:
- `YOUTUBE_OAUTH_JSON` berisi JSON dengan field `client_id`, `client_secret`, `refresh_token`, dan opsional `token_uri`.
Workflow membaca secret ini dan menjalankan `upload_youtube.py`. Upload pertama disetel `private` agar tidak langsung terbit ke publik. API key saja tidak cukup untuk mengunggah video; OAuth diperlukan.
Dokumentasi: https://developers.google.com/youtube/v3/docs/videos/insert
Panduan upload: https://developers.google.com/youtube/v3/guides/uploading_a_video
OAuth: https://developers.google.com/youtube/v3/guides/authentication

## 2. Facebook Pages Reels
Gunakan Meta Graph API untuk Page Reels. Pemilik Page perlu membuat Meta Developer App, menambahkan akses yang sesuai, dan memberikan izin yang dibutuhkan. Umumnya alur Page memerlukan Page access token dan izin seperti pages_show_list, pages_read_engagement, dan pages_manage_posts; kebutuhan akhir bergantung pada konfigurasi aplikasi dan endpoint.
Secrets: META_PAGE_ID, META_PAGE_ACCESS_TOKEN, META_GRAPH_API_VERSION.
Dokumentasi: https://developers.facebook.com/docs/graph-api/

## 3. Instagram Reels
Gunakan Instagram Platform Content Publishing. Akun target harus Professional (Business atau Creator) dan terhubung ke Facebook Page untuk alur Facebook Login. Media harus dapat diakses dari URL publik saat proses publish. Perlu App dan izin publishing yang sesuai.
Secrets: INSTAGRAM_USER_ID, INSTAGRAM_ACCESS_TOKEN, META_GRAPH_API_VERSION.
Dokumentasi: https://developers.facebook.com/docs/instagram-platform/instagram-api-with-facebook-login/content-publishing/

## 4. TikTok
Gunakan TikTok Content Posting API. Buat aplikasi di TikTok for Developers dan tambahkan Content Posting API. Direct Post memerlukan video.publish, izin pengguna melalui OAuth, dan persyaratan audit. Sebelum audit, Direct Post dibatasi ke private/self-only. Alternatif awal adalah Upload as Draft (video.upload) agar pemilik akun menyelesaikan posting dari aplikasi TikTok.
Secrets: TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET, TIKTOK_ACCESS_TOKEN, TIKTOK_OPEN_ID.
Dokumentasi: https://developers.tiktok.com/docs/en/content-posting-api-overview
Panduan Direct Post: https://developers.tiktok.com/docs/en/content-posting-api-get-started
Pedoman: https://developers.tiktok.com/docs/en/content-sharing-guidelines

## Menambahkan GitHub Secrets
Masuk ke repository > Settings > Secrets and variables > Actions > New repository secret. Jangan kirim token atau secret ke chat. Jangan commit file .env, token JSON, atau credentials.

## Rencana aktivasi
1. Selesaikan render dan periksa hasil video.
2. Hubungkan YouTube melalui OAuth dan uji upload sebagai private/unlisted.
3. Tambahkan Meta Page dan Instagram setelah Page/akun Professional serta izin siap.
4. Tambahkan TikTok setelah aplikasi disetujui; mulai dari draft jika Direct Post belum lolos audit.
5. Aktifkan jadwal publikasi hanya setelah pemilik akun mengonfirmasi metadata, privasi, dan akun tujuan.