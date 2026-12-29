import asyncio
import datetime as dt
import math
import os
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import edge_tts

W, H, FPS, DURATION = 720, 1280, 24, 20
OUT = Path("output")
FRAMES = Path("work/scenes")
OUT.mkdir(exist_ok=True)
FRAMES.mkdir(parents=True, exist_ok=True)

TOPICS = [
    ("Jangan Menunda", "Kebiasaan menunda membuat pekerjaan terasa semakin berat. Mulailah dari langkah kecil hari ini. Lima menit tindakan lebih baik daripada rencana besar yang tidak pernah dimulai.", ["Jangan menunda","Mulai dari hal kecil","Lakukan sekarang","Sedikit demi sedikit"]),
    ("Berani Mengakui Salah", "Setiap orang pernah melakukan kesalahan. Orang yang hebat bukan yang selalu benar, tetapi yang berani mengakui kesalahan, meminta maaf, dan memperbaiki tindakannya.", ["Semua bisa salah","Akui dengan jujur","Berani meminta maaf","Perbaiki tindakan"]),
    ("Manfaat Membaca", "Membaca menambah pengetahuan dan melatih cara berpikir. Tidak harus langsung satu buku. Luangkan sepuluh menit setiap hari untuk membaca sesuatu yang bermanfaat.", ["Membaca itu penting","Pengetahuan bertambah","Mulai sepuluh menit","Biasakan setiap hari"]),
    ("Jaga Kebersihan", "Lingkungan bersih membuat kita lebih nyaman dan sehat. Biasakan membuang sampah pada tempatnya, merapikan barang, dan menjaga kebersihan mulai dari rumah sendiri.", ["Lingkungan bersih","Hidup lebih nyaman","Buang sampah di tempatnya","Mulai dari rumah"]),
    ("Dengarkan Sebelum Menjawab", "Saat orang lain berbicara, dengarkan sampai selesai. Jangan terburu-buru memotong. Mendengarkan dengan baik membantu kita memahami masalah dan menghargai sesama.", ["Dengarkan dahulu","Jangan memotong","Pahami maksudnya","Hargai sesama"]),
    ("Hemat Air", "Air bersih sangat berharga. Matikan keran ketika tidak digunakan, gunakan air secukupnya, dan perbaiki kebocoran. Kebiasaan sederhana membantu menjaga persediaan air.", ["Air sangat berharga","Gunakan secukupnya","Matikan keran","Jaga persediaannya"]),
    ("Berterima Kasih", "Ucapan terima kasih terlihat sederhana, tetapi membuat orang merasa dihargai. Biasakan mengucapkannya ketika menerima bantuan, perhatian, atau kebaikan dari siapa pun.", ["Jangan lupa berterima kasih","Hargai kebaikan orang","Ucapkan dengan tulus","Sebarkan kebiasaan baik"]),
    ("Disiplin Waktu", "Waktu yang sudah berlalu tidak bisa diulang. Buat jadwal sederhana, dahulukan hal penting, dan usahakan datang tepat waktu. Disiplin dimulai dari kebiasaan kecil.", ["Waktu sangat berharga","Buat jadwal sederhana","Dahulukan yang penting","Biasakan tepat waktu"]),
    ("Jangan Mengejek", "Setiap orang memiliki kelebihan dan kekurangan. Jangan menjadikan kekurangan orang lain sebagai bahan ejekan. Kata-kata yang baik bisa menguatkan, sedangkan ejekan bisa melukai.", ["Setiap orang berbeda","Jangan mengejek","Pilih kata yang baik","Jaga perasaan sesama"]),
    ("Rajin Menabung", "Menabung mengajarkan kita mengatur uang. Sisihkan sedikit dari uang yang dimiliki sebelum membeli sesuatu. Jumlah kecil yang dikumpulkan rutin dapat menjadi bekal di kemudian hari.", ["Belajar mengatur uang","Sisihkan sedikit","Lakukan dengan rutin","Siapkan masa depan"]),
    ("Berani Bertanya", "Tidak memahami sesuatu bukanlah hal memalukan. Bertanyalah dengan sopan ketika bingung. Pertanyaan yang baik membantu kita belajar dan mencegah kesalahpahaman.", ["Tidak tahu itu wajar","Jangan malu bertanya","Bertanya dengan sopan","Terus belajar"]),
    ("Tolong-Menolong", "Membantu tidak harus dengan sesuatu yang besar. Menawarkan bantuan, berbagi ilmu, atau mendengarkan teman juga berarti. Kebaikan kecil dapat membuat hari seseorang lebih baik.", ["Bantu sesama","Tak harus besar","Berbagi dan mendengarkan","Mulai dari hal kecil"]),
]

def font(size, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, size)

def draw_scene(index, title, caption, topic):
    im = Image.new("RGB", (W, H), (239, 247, 242))
    d = ImageDraw.Draw(im)
    palettes = [(31,112,94),(42,103,145),(133,91,157),(190,119,48)]
    c = palettes[index]
    d.rectangle((0,0,W,330), fill=c)
    d.text((48,55), "PENGETAHUAN SEDERHANA", font=font(25, True), fill="white")
    d.rounded_rectangle((38,145,682,275), radius=28, fill=(255,255,255))
    d.text((65,177), title, font=font(43, True), fill=(25,45,40))
    # Friendly 2D character
    cx, cy = 360 + (index-1)*18, 590
    d.ellipse((cx-100,cy-105,cx+100,cy+95), fill=(245,190,145), outline=(70,55,48), width=7)
    d.pieslice((cx-105,cy-125,cx+105,cy+80), 180, 360, fill=(55,43,35))
    d.ellipse((cx-42,cy-30,cx-22,cy-10), fill=(35,35,35))
    d.ellipse((cx+22,cy-30,cx+42,cy-10), fill=(35,35,35))
    d.arc((cx-35,cy+5,cx+35,cy+55), 10, 170, fill=(120,55,48), width=6)
    d.rounded_rectangle((cx-130,cy+90,cx+130,cy+360), radius=65, fill=(c[0],c[1],c[2]), outline=(50,55,55), width=6)
    d.line((cx-90,cy+175,cx-180,cy+255), fill=(245,190,145), width=30)
    d.line((cx+90,cy+175,cx+175,cy+235), fill=(245,190,145), width=30)
    # Caption card, intentionally large and high contrast
    d.rounded_rectangle((35,1000,685,1195), radius=32, fill=(255,255,255), outline=c, width=6)
    words = caption.split()
    lines, line = [], ""
    for word in words:
        test = (line + " " + word).strip()
        if d.textbbox((0,0), test, font=font(43, True))[2] > 575:
            lines.append(line); line = word
        else: line = test
    if line: lines.append(line)
    y = 1040 if len(lines) <= 2 else 1020
    for ln in lines[:3]:
        box = d.textbbox((0,0), ln, font=font(43, True))
        d.text(((W-(box[2]-box[0]))/2,y), ln, font=font(43, True), fill=(25,45,40))
        y += 58
    d.text((40,1220), "Belajar • Bertumbuh • Berbuat baik", font=font(20), fill=(75,90,85))
    im.save(FRAMES / f"scene{index+1}.jpg", quality=92)

def make_music(path):
    rate = 44100
    notes = [261.63,329.63,392.00,329.63]
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        data = bytearray()
        for n in range(rate * DURATION):
            t = n / rate
            freq = notes[int(t/2.5) % len(notes)]
            fade = min(1, t*2, (DURATION-t)*2)
            sample = int(1500 * fade * math.sin(2*math.pi*freq*t))
            data += int(sample).to_bytes(2, "little", signed=True)
        w.writeframes(data)

async def main():
    now = dt.datetime.now(dt.timezone.utc).astimezone(dt.timezone(dt.timedelta(hours=7)))
    slot = (int(os.getenv("VIDEO_SLOT", "1")) - 1) % 4
    topic_index = (now.timetuple().tm_yday + slot) % len(TOPICS)
    title, narration, captions = TOPICS[topic_index]
    voice = os.getenv("TTS_VOICE", "id-ID-ArdiNeural")
    await edge_tts.Communicate(narration, voice=voice, rate="+3%", volume="+0%").save("work/narration.mp3")
    for i, caption in enumerate(captions):
        draw_scene(i, title, caption, topic_index)
    with open("work/scenes.txt", "w") as f:
        for i in range(4):
            f.write(f"file '{FRAMES.resolve() / f'scene{i+1}.jpg'}'\n")
            f.write("duration 5\n")
        f.write(f"file '{(FRAMES / 'scene4.jpg').resolve()}'\n")
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i","work/scenes.txt","-r",str(FPS),"-s",f"{W}x{H}","-c:v","libx264","-pix_fmt","yuv420p","work/visual.mp4"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    make_music(Path("work/music.wav"))
    date = now.strftime("%Y%m%d")
    out = OUT / f"{date}-slot{slot+1}-{title.lower().replace(' ','-')}.mp4"
    subprocess.run(["ffmpeg","-y","-i","work/visual.mp4","-i","work/narration.mp3","-stream_loop","-1","-i","work/music.wav","-filter_complex","[1:a]volume=1.0,apad=pad_dur=20[v];[2:a]volume=0.18[m];[v][m]amix=inputs=2:duration=first:dropout_transition=2[a]","-map","0:v","-map","[a]","-t",str(DURATION),"-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",str(out)], check=True)
    print(f"Created: {out}")
    print(f"Topic: {title} | Voice: {voice} | Duration target: {DURATION}s")

if __name__ == "__main__":
    Path("work").mkdir(exist_ok=True)
    asyncio.run(main())
