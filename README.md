# Tekillik

Yapay zekâ tekilliği üzerine 2 dakika 55 saniyelik, Türkçe anlatımlı kısa filmin kaynak kodu. Bütün görüntüler kodla çiziliyor (ModernGL ve GLSL), müzik numpy ile sentezleniyor, anlatım yapay ses (edge-tts).

*Source code of a 3-minute Turkish short film about the AI singularity. Every image is drawn with shaders and the music is synthesized in Python.*

Film, I. J. Good'un 1965'teki ünlü cümlesinin çoğu zaman atlanan ikinci yarısı üzerine kurulu. Anlatımın tamamı [Tekillik.srt](Tekillik.srt) dosyasında.

## Dosyalar

| Dosya | Görevi |
|---|---|
| `film/metin.py` | Anlatım metni ve altyazılar |
| `film/seslendir.py`, `film/uzat.py` | Seslendirme ve kelime zamanları |
| `film/film.py` | Kamera, sahne akışı ve render |
| `film/sahne.glsl`, `film/parca.glsl` | Sahneler ve parçacıklar |
| `film/cizgi.py`, `film/yazi.py` | Çizgiler ve yazılar |
| `film/muzik.py`, `film/master.sh` | Müzik ve ses seviyesi |

## Çalıştırma

Gerekenler: Windows (yazı tipleri `C:/Windows/Fonts` altından okunur), Git Bash, Python 3, FFmpeg ve `numpy scipy pillow moderngl edge-tts`.

Komutlar `film/` klasöründe çalışır; önce orada `ses` ve `kare` klasörlerini aç. Adımların sırası ve kaynaklar [film/OKU.md](film/OKU.md) dosyasında. Orada geçen `AnimationEngine/.venv` yerine bu paketlerin kurulu olduğu herhangi bir Python ortamı kullanılabilir.

Video ve ses dosyaları depoda yok.
