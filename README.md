# Shooter 2D (Python + Pygame)

Game tembak-tembakan sederhana 2D menggunakan Pygame.

## Fitur
- Gerak pemain: panah atau WASD
- Tembak: Space / Ctrl
- Musuh spawn acak, bergerak turun, tabrak balik ke atas saat keluar layar
- Skor +10 tiap musuh hancur
- Nyawa 3; Game Over saat habis
- Menu awal dan tampilan Game Over

## Prasyarat
- Python 3.9+ (disarankan)
- Pip sudah tersedia di PATH

## Instalasi (Windows)
1. Buka Command Prompt di folder proyek ini.
2. Jalankan:
   ```bash
   pip install -r requirements.txt
   ```

Jika mengalami error `SDL`/display, pastikan driver grafis up-to-date dan coba jalankan CMD sebagai Administrator.

## Menjalankan
```bash
python main.py
```

## Kontrol
- WASD / Arrow: gerak
- Space / Ctrl: tembak
- Enter / Space (di menu): mulai
- Q / Esc (setelah game over): kembali ke menu

## Struktur
- `main.py`: kode game
- `requirements.txt`: dependensi Pygame

Selamat bermain!
