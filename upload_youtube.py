import json
import os
import sys
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def main():
    raw = os.environ.get("YOUTUBE_OAUTH_JSON")
    if not raw:
        raise RuntimeError("GitHub Secret YOUTUBE_OAUTH_JSON belum tersedia.")

    config = json.loads(raw)
    required = ("client_id", "client_secret", "refresh_token")
    missing = [key for key in required if not config.get(key)]
    if missing:
        raise RuntimeError("JSON OAuth kurang field: " + ", ".join(missing))

    credentials = Credentials(
        token=None,
        refresh_token=config["refresh_token"],
        token_uri=config.get("token_uri", "https://oauth2.googleapis.com/token"),
        client_id=config["client_id"],
        client_secret=config["client_secret"],
        scopes=SCOPES,
    )

    video_files = sorted(Path("output").glob("*.mp4"))
    if not video_files:
        raise FileNotFoundError("Tidak ada video MP4 di folder output.")

    video = video_files[-1]
    title = "Video Edukasi Singkat | " + video.stem.replace("-", " ")
    body = {
        "snippet": {
            "title": title[:100],
            "description": "Video edukasi singkat berbahasa Indonesia. #Shorts #Edukasi",
            "tags": ["Shorts", "Edukasi", "Pengetahuan", "Indonesia"],
            "categoryId": "27",
        },
        "status": {
            "privacyStatus": "private",
            "selfDeclaredMadeForKids": False,
        },
    }

    youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=MediaFileUpload(str(video), chunksize=-1, resumable=True),
    )
    response = request.execute()
    print("Upload berhasil. Video ID:", response.get("id"))
    print("Status: private (uji coba).")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("YouTube upload gagal:", str(exc), file=sys.stderr)
        sys.exit(1)
