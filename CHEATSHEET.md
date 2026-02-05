# 🎯 Шпаргалка - Переклад відео в WSL

## ⚡ Швидкий старт (3 кроки)

```bash
# 1. Налаштування (один раз)
chmod +x setup_wsl.sh && ./setup_wsl.sh

# 2. Покласти відео
cp /mnt/c/path/to/video.mp4 ./input/

# 3. Перекласти
./run_video_translation.sh video.mp4
```

## 📋 Базові команди

### Переклад відео

```bash
# Найпростіший варіант (англійська → українська)
./run_video_translation.sh video.mp4

# З вказанням мов
./run_video_translation.sh video.mp4 -s en -t uk

# Російська → Українська
./run_video_translation.sh video.mp4 -s ru -t uk

# Зберегти оригінальне аудіо як фон
./run_video_translation.sh video.mp4 -s en -t uk --keep-original
```

### Субтитри

```bash
# Тільки субтитри (без озвучення)
./run_video_translation.sh video.mp4 --subtitles -s en -t uk
```

### YouTube команди

```bash
# Завантажити з YouTube
python src/main.py download-youtube "https://youtube.com/watch?v=VIDEO_ID"

# Завантажити ТА одразу перекласти (🔥 найзручніше!)
python src/main.py youtube-translate "https://youtube.com/watch?v=VIDEO_ID" -s en -t uk

# Без кешу (якщо потрібно завантажити заново)
python src/main.py youtube-translate "URL" --no-cache
```

### Кеш команди

```bash
# Подивитися інформацію про кеш
python src/main.py cache-info

# Очистити весь кеш
python src/main.py cache-clear

# Очистити конкретний тип
python src/main.py cache-clear --type youtube
python src/main.py cache-clear --type recognition
python src/main.py cache-clear --type synthesis
python src/main.py cache-clear --type translation
```

### Інші команди проекту

```bash
# TTS книги
source venv/bin/activate
python src/main.py tts-book book_name

# Переклад книги
python src/main.py translate-book book_name
```

## 🛠️ Корисні команди

### Завантажити швидкі команди

```bash
# Один раз в сесії
source wsl_commands.sh

# Або додати в .bashrc (автоматично при запуску)
echo "source ~/PhpstormProjects/test/wsl_commands.sh" >> ~/.bashrc
```

### Після завантаження wsl_commands.sh

```bash
vt-help                              # Допомога
vt-translate video.mp4 -s en -t uk  # Швидкий переклад
vt-subtitles video.mp4 -s en -t uk  # Швидкі субтитри
vt-batch en uk                       # Обробити ВСІ відео в input/
vt-check                             # Перевірка налаштувань
vt-open                              # Відкрити output в Explorer
vt-clean                             # Очистити тимчасові файли
vt-list                              # Список результатів
```

## 📂 Робота з файлами

### Копіювати з Windows

```bash
# Одне відео
cp /mnt/c/Users/YourName/Videos/video.mp4 ./input/

# Всі відео
cp /mnt/c/Users/YourName/Videos/*.mp4 ./input/

# Через команду (якщо завантажено wsl_commands.sh)
vt-import /mnt/c/Users/YourName/Videos/video.mp4
```

### Відкрити результати

```bash
# В Windows Explorer
explorer.exe ./output

# Або через команду
vt-open

# Переглянути список
ls -lht output/*.mp4
vt-list
```

## 🔍 Діагностика

```bash
# Перевірка всього
python check_setup.py
# або
vt-check

# Окремі перевірки
ffmpeg -version                      # FFmpeg
python --version                     # Python
pip list | grep moviepy              # Пакети
which python                         # Шлях до Python
ls -la input/                        # Вхідні файли
ls -la output/                       # Результати
```

## 🎓 Підтримувані мови

### Часто використовувані коди

| Мова | Код |
|------|-----|
| Українська | `uk` |
| English | `en` |
| Русский | `ru` |
| Deutsch | `de` |
| Español | `es` |
| Français | `fr` |
| Polski | `pl` |
| Italiano | `it` |

### Приклади

```bash
# Англійська → Українська
./run_video_translation.sh video.mp4 -s en -t uk

# Російська → Українська
./run_video_translation.sh video.mp4 -s ru -t uk

# Німецька → Українська
./run_video_translation.sh video.mp4 -s de -t uk

# Іспанська → Українська
./run_video_translation.sh video.mp4 -s es -t uk
```

## ⚙️ Перше налаштування

### Якщо ще не налаштовано

```bash
# 1. Зробити скрипти виконуваними
chmod +x setup_wsl.sh run_video_translation.sh

# 2. Запустити автоматичне налаштування
./setup_wsl.sh

# 3. Перевірити що все працює
python check_setup.py
```

### Якщо щось не встановлено

```bash
# Python та основні інструменти
sudo apt update
sudo apt install -y python3 python3-pip python3-venv

# FFmpeg для відео
sudo apt install -y ffmpeg libsndfile1-dev

# Python пакети
source venv/bin/activate
pip install -r requirements.txt
```

## 🚨 Часті помилки

### "Permission denied"

```bash
chmod +x setup_wsl.sh run_video_translation.sh
```

### "ffmpeg not found"

```bash
sudo apt install ffmpeg
```

### "No module named..."

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### "File not found: input/video.mp4"

```bash
# Перевірити чи файл існує
ls -la input/

# Скопіювати якщо потрібно
cp /mnt/c/path/to/video.mp4 ./input/
```

### "Google API Error"

```bash
# Перевірити credentials
ls -la google-credentials.json

# Перевірити config
cat src/config.yml
```

## 📊 Пакетна обробка

### Всі відео в папці

```bash
# Через команду (найпростіше)
source wsl_commands.sh
vt-batch en uk

# Або вручну
source venv/bin/activate
for video in input/*.mp4; do
    python src/main.py translate-video "$(basename "$video")" -s en -t uk
done
```

### Створити скрипт для регулярної обробки

```bash
cat > process_videos.sh << 'EOF'
#!/bin/bash
source venv/bin/activate
for video in input/*.mp4; do
    filename=$(basename "$video")
    echo "🎬 Обробка: $filename"
    python src/main.py translate-video "$filename" -s en -t uk
done
EOF

chmod +x process_videos.sh
./process_videos.sh
```

## 💾 Скорочення для .bashrc

Додайте в `~/.bashrc` для швидкого доступу:

```bash
# Швидкий перехід до проекту
alias vt='cd ~/PhpstormProjects/test && source venv/bin/activate'

# Завантажити команди
alias vt-load='source ~/PhpstormProjects/test/wsl_commands.sh'

# Швидкий переклад
alias translate='~/PhpstormProjects/test/run_video_translation.sh'
```

Після додавання:

```bash
source ~/.bashrc

# Тепер можна швидко:
vt                              # Перейти в проект + активувати
translate video.mp4             # Швидкий переклад
vt-load                         # Завантажити всі команди
```

## 📚 Документація

| Файл | Опис |
|------|------|
| `README.md` | Загальний огляд проекту |
| `WSL_README.md` | Повна документація для WSL |
| `VIDEO_TRANSLATION_README.md` | Детально про переклад відео |
| `YOUTUBE_GUIDE.md` | 📺 Робота з YouTube |
| `CACHE_GUIDE.md` | 💾 Кешування |
| `QUICK_START.md` | Швидкий старт |
| `CHEATSHEET.md` | Ця шпаргалка |

## 🎬 Типові сценарії

### Сценарій 1: Перекласти одне відео

```bash
cp /mnt/c/path/to/video.mp4 ./input/
./run_video_translation.sh video.mp4
explorer.exe ./output
```

### Сценарій 2: Пакетна обробка з Windows

```bash
cp /mnt/c/Users/user/Downloads/*.mp4 ./input/
source wsl_commands.sh
vt-batch en uk
vt-open
```

### Сценарій 3: Тільки субтитри

```bash
./run_video_translation.sh video.mp4 --subtitles -s en -t uk
cat output/video_subtitles_uk.srt
```

### Сценарій 4: Переклад з фоновим оригіналом

```bash
./run_video_translation.sh lecture.mp4 -s en -t uk --keep-original
```

---

**💡 Порада:** Збережіть цей файл в закладки для швидкого доступу!

```bash
# Швидко відкрити шпаргалку
cat CHEATSHEET.md | less
```
