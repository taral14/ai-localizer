# 📺 Завантаження та переклад з YouTube

## 🚀 Швидкий старт

### Встановіть yt-dlp (якщо ще не встановлено)

```bash
source venv/bin/activate
pip install yt-dlp
```

## 📋 Доступні команди

### 1. Просто завантажити з YouTube

```bash
python src/main.py download-youtube "https://www.youtube.com/watch?v=VIDEO_ID"
```

Завантажить:
- 📹 `video.mp4` - повне відео
- 🎵 `voice.m4a` - тільки аудіо
- 📝 `sub.txt` - англійські субтитри (якщо є)

Результат в: `./output/Назва_відео/`

### 2. Завантажити ТА одразу перекласти (🔥 Найзручніше!)

```bash
# Базовий варіант (англійська → українська)
python src/main.py youtube-translate "https://www.youtube.com/watch?v=VIDEO_ID"

# З параметрами
python src/main.py youtube-translate "https://youtube.com/watch?v=VIDEO_ID" -s en -t uk

# Зберегти оригінальне аудіо
python src/main.py youtube-translate "https://youtube.com/watch?v=VIDEO_ID" -s en -t uk -k
```

## 🎯 Приклади використання

### Приклад 1: Завантажити англійську лекцію і перекласти

```bash
python src/main.py youtube-translate "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -s en -t uk
```

**Що відбудеться:**
1. ⬇️ Завантажить відео з YouTube
2. 🎤 Розпізнає англійське мовлення
3. 🌐 Перекладе на українську
4. 🎙️ Озвучить українською (UkrainianTTS)
5. 🎬 Створить фінальне відео

### Приклад 2: Тільки завантажити (без перекладу)

```bash
python src/main.py download-youtube "https://www.youtube.com/watch?v=VIDEO_ID"
```

Потім можна перекласти окремо:

```bash
# Відео збережеться як youtube_Назва_відео.mp4 в ./input/
python src/main.py translate-video youtube_Назва_відео.mp4 -s en -t uk
```

### Приклад 3: Російське відео → Українська

```bash
python src/main.py youtube-translate "https://youtube.com/watch?v=VIDEO_ID" -s ru -t uk
```

### Приклад 4: Плейлист (пакетна обробка)

```bash
# Спочатку завантажте всі відео з плейлиста вручну
yt-dlp -o "./input/%(title)s.%(ext)s" "PLAYLIST_URL"

# Потім обробіть всі
source venv/bin/activate
for video in input/*.mp4; do
    python src/main.py translate-video "$(basename "$video")" -s en -t uk
done
```

## 🔧 Додаткові можливості yt-dlp

### Завантажити тільки аудіо

```bash
yt-dlp -f bestaudio -x --audio-format mp3 "YOUTUBE_URL" -o "./input/%(title)s.%(ext)s"
```

### Завантажити з субтитрами

```bash
yt-dlp --write-sub --sub-lang en "YOUTUBE_URL" -o "./input/%(title)s.%(ext)s"
```

### Завантажити певну якість

```bash
# 720p
yt-dlp -f "bestvideo[height<=720]+bestaudio" "YOUTUBE_URL"

# Найкраща якість
yt-dlp -f "bestvideo+bestaudio" "YOUTUBE_URL"
```

### Показати доступні формати

```bash
yt-dlp -F "YOUTUBE_URL"
```

## 📂 Структура файлів

```
.
├── input/                          # Відео для обробки
│   └── youtube_Video_Name.mp4      # Завантажене з YouTube
│
├── output/
│   ├── Video_Name/                 # Оригінали з YouTube
│   │   ├── video.mp4
│   │   ├── voice.m4a
│   │   └── sub.txt
│   │
│   └── youtube_Video_Name_translated.mp4  # Перекладене
```

## 🎓 Повний робочий процес

### Варіант 1: Все в одній команді (швидко)

```bash
python src/main.py youtube-translate "YOUTUBE_URL" -s en -t uk
```

### Варіант 2: Покроково (більше контролю)

```bash
# Крок 1: Завантажити
python src/main.py download-youtube "YOUTUBE_URL"

# Крок 2: Перевірити що завантажилось
ls -la output/*/

# Крок 3: Перекласти
python src/main.py translate-video youtube_Video_Name.mp4 -s en -t uk
```

## 💡 Поради

### 1. Швидше завантажувати короткі відео

```bash
# Обмежити тривалість (наприклад, до 10 хвилин)
yt-dlp --match-filter "duration < 600" "YOUTUBE_URL"
```

### 2. Завантажити субтитри окремо для перекладу

```bash
yt-dlp --skip-download --write-auto-sub --sub-lang en "YOUTUBE_URL"
```

### 3. Пакетне завантаження з каналу

```bash
# Останні 5 відео з каналу
yt-dlp --playlist-end 5 "CHANNEL_URL"
```

### 4. Завантажити з певного часу

```bash
# З 1:30 до 5:00
yt-dlp --download-sections "*1:30-5:00" "YOUTUBE_URL"
```

## 🚨 Часті помилки

### "ERROR: Unable to download webpage"

```bash
# Оновіть yt-dlp
pip install --upgrade yt-dlp
```

### "HTTP Error 429: Too Many Requests"

YouTube блокує за багато запитів. Зачекайте або:

```bash
# Використайте проксі або VPN
yt-dlp --proxy "http://proxy:port" "YOUTUBE_URL"
```

### "Video unavailable"

Відео може бути заблоковане в вашому регіоні або видалене.

### Повільне завантаження

```bash
# Обмежте якість
yt-dlp -f "worstvideo+worstaudio" "YOUTUBE_URL"

# Або тільки аудіо (для перекладу достатньо)
yt-dlp -f bestaudio "YOUTUBE_URL"
```

## 🎯 Корисні команди

```bash
# Показати інформацію про відео без завантаження
yt-dlp --get-title --get-duration "YOUTUBE_URL"

# Список відео з плейлиста
yt-dlp --flat-playlist "PLAYLIST_URL"

# Завантажити мініатюру
yt-dlp --write-thumbnail --skip-download "YOUTUBE_URL"

# Показати всі субтитри
yt-dlp --list-subs "YOUTUBE_URL"
```

## 📚 Документація yt-dlp

Повна документація: https://github.com/yt-dlp/yt-dlp

```bash
# Вбудована довідка
yt-dlp --help

# Приклади
yt-dlp --help | grep -A 5 "EXAMPLES"
```

## 🔗 Підтримувані сайти

yt-dlp підтримує не тільки YouTube, але й:
- Vimeo
- Dailymotion
- Facebook
- Twitter/X
- Reddit
- та багато інших (1000+)

Повний список:
```bash
yt-dlp --list-extractors
```

## 🎬 Приклад: Від YouTube до перекладу

### Повний цикл за 1 команду:

```bash
# 1. Знайшли відео на YouTube
# 2. Скопіювали URL
# 3. Запустили:

python src/main.py youtube-translate "https://www.youtube.com/watch?v=VIDEO_ID" -s en -t uk

# 4. Чекаємо...
# 5. Отримуємо перекладене відео в ./output/
```

**Готово!** 🎉

---

## Підсумок команд

```bash
# Завантажити з YouTube
python src/main.py download-youtube "URL"

# Завантажити + перекласти
python src/main.py youtube-translate "URL" -s en -t uk

# Перекласти вже завантажене
python src/main.py translate-video video.mp4 -s en -t uk

# Тільки субтитри
python src/main.py video-subtitles video.mp4 -s en -t uk
```

**💡 Найзручніше:** Використовуйте `youtube-translate` для повного циклу!
