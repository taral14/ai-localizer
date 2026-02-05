# 🎬 AI Video Localizer

> AI-powered video translation and dubbing toolkit with Ukrainian TTS support and audio-video synchronization

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![WhisperX](https://img.shields.io/badge/ASR-WhisperX-orange.svg)](https://github.com/m-bain/whisperX)
[![Ukrainian TTS](https://img.shields.io/badge/TTS-Ukrainian-yellow.svg)](https://github.com/patriotyk/ukrainian-tts)

Професійний інструмент для перекладу відео з автоматичною озвучкою українською мовою та синхронізацією аудіо з відео.

## ✨ Features

- 🎤 **WhisperX Integration** - Word-level timestamps for precise synchronization
- 🗣️ **Ukrainian TTS** - Natural voice synthesis with multiple voice options
- 🎬 **Video Translation** - Full pipeline: transcription → translation → dubbing
- ⚡ **Audio-Video Sync** - Smart synchronization inspired by pyvideotrans
- 📹 **YouTube Support** - Direct video download and translation
- 💾 **Multi-level Caching** - Fast re-runs with intelligent caching
- 🏗️ **DI Architecture** - Clean, modular, testable code with Dependency Injection
- 🐳 **Docker Ready** - Microservices architecture support

---

## 🚀 Quick Start (WSL)

### Перше налаштування (один раз)

```bash
# 1. Зробіть скрипти виконуваними
chmod +x setup_wsl.sh run_video_translation.sh

# 2. Запустіть автоматичне налаштування
./setup_wsl.sh

# 3. Завантажте корисні команди (опціонально)
source wsl_commands.sh
echo "source ~/PhpstormProjects/test/wsl_commands.sh" >> ~/.bashrc
```

### Використання

```bash
# Активувати середовище
source venv/bin/activate

# Переклад відео
python src/main.py translate-video video.mp4 -s en -t uk

# Або через зручний скрипт
./run_video_translation.sh video.mp4 -s en -t uk
```

## 📋 Доступні функції

### 1. 🎬 Переклад відео (НОВЕ!)

Повний цикл перекладу відео з розпізнаванням, перекладом та озвученням:

```bash
# Повний переклад
python src/main.py translate-video video.mp4 --source en --target uk

# Тільки субтитри
python src/main.py video-subtitles video.mp4 --source en --target uk

# З збереженням оригінального аудіо
python src/main.py translate-video video.mp4 -s en -t uk --keep-original
```

**Технології:**
- Google Speech Recognition (розпізнавання)
- Google Cloud Translation (переклад)
- UkrainianTTS / StyleTTS2 (озвучення)

### 2. 📚 TTS для книг

```bash
python src/main.py tts-book book_name --replace
```

### 3. 🌐 Переклад книг

```bash
python src/main.py translate-book book_name
```

## 📂 Структура проекту

```
.
├── input/              # Вхідні файли (відео, текст)
├── output/             # Результати обробки
├── voices/             # Аудіо для клонування голосу
├── src/
│   ├── main.py         # CLI команди
│   ├── container.py    # DI контейнер
│   ├── config.yml      # Конфігурація
│   ├── services/       # Бізнес-логіка
│   │   ├── video_translation_service.py  # Переклад відео
│   │   ├── ukrainian_tts.py              # TTS
│   │   ├── google_translator.py          # Переклад
│   │   └── ...
│   └── commands/       # Команди
├── setup_wsl.sh                    # Автоматичне налаштування
├── run_video_translation.sh        # Швидкий запуск перекладу
├── wsl_commands.sh                 # Корисні команди
├── requirements.txt                # Python залежності
└── google-credentials.json         # Google Cloud credentials
```

## 🔧 Встановлення

### Автоматично (WSL/Linux)

```bash
./setup_wsl.sh
```

### Вручну

```bash
# 1. Системні залежності
sudo apt update
sudo apt install -y python3 python3-pip python3-venv ffmpeg libsndfile1-dev

# 2. Віртуальне середовище
python3 -m venv venv
source venv/bin/activate

# 3. Python пакети
pip install --upgrade pip
pip install -r requirements.txt
```

## ⚙️ Конфігурація

### config.yml

```yaml
shared:
  input_dir: "./input"
  output_dir: "./output"

google_translator:
  project_id: "your-google-cloud-project-id"
  location: "global"

ukrainian_tts:
  prompt_audio: "./voices/Марина Панас.wav"
```

### Google Cloud Credentials

1. Створіть проект в Google Cloud Console
2. Увімкніть APIs:
   - Cloud Translation API
   - Speech-to-Text API
3. Створіть Service Account та завантажте `google-credentials.json`
4. Покладіть файл в корінь проекту

## 📖 Документація

- **WSL_README.md** - Повна документація для WSL
- **VIDEO_TRANSLATION_README.md** - Детально про переклад відео
- **QUICK_START.md** - Швидкий старт
- **README.txt** - Старі нотатки (Docker команди)

## 💡 Корисні команди WSL

Після завантаження `wsl_commands.sh`:

```bash
vt-help          # Показати всі команди
vt-translate     # Швидкий переклад
vt-subtitles     # Швидкі субтитри
vt-check         # Перевірка налаштувань
vt-batch         # Пакетна обробка
vt-open          # Відкрити результати
vt-clean         # Очистити тимчасові файли
```

## 🎯 Приклади використання

### Переклад англійської лекції

```bash
# Покласти відео в input/
cp /mnt/c/Users/user/Videos/lecture.mp4 ./input/

# Перекласти
./run_video_translation.sh lecture.mp4 -s en -t uk

# Результат в output/lecture_translated.mp4
```

### Переклад кількох відео

```bash
# Покласти всі відео в input/
cp /mnt/c/Users/user/Videos/*.mp4 ./input/

# Запустити пакетну обробку
source wsl_commands.sh
vt-batch en uk
```

### Створення субтитрів

```bash
./run_video_translation.sh movie.mp4 --subtitles -s en -t uk
```

## 🔍 Діагностика

```bash
# Перевірити налаштування
python check_setup.py

# Або через команду
source wsl_commands.sh
vt-check

# Перевірити FFmpeg
ffmpeg -version

# Перевірити Python пакети
pip list | grep -E "moviepy|pydub|speech"
```

## 🐛 Вирішення проблем

### "Permission denied: setup_wsl.sh"

```bash
chmod +x setup_wsl.sh run_video_translation.sh
```

### "ffmpeg not found"

```bash
sudo apt install ffmpeg libsndfile1-dev
```

### "No module named 'moviepy'"

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Повільна робота з файлами

Перемістіть проект в Linux filesystem:

```bash
cd ~
cp -r /mnt/c/Users/pasec/PhpstormProjects/test ./video-translator
cd video-translator
```

## 🚀 Технології

- **Python 3.10+** - основна мова
- **PyTorch** - для TTS моделей
- **StyleTTS2** - синтез української мови
- **MoviePy** - обробка відео
- **Google Cloud APIs** - розпізнавання та переклад
- **FFmpeg** - кодування аудіо/відео
- **dependency-injector** - DI контейнер
- **typer** - CLI інтерфейс

## 📝 Ліцензія

[Вкажіть вашу ліцензію]

## 👥 Автор

[Ваше ім'я]

---

**Готово до роботи! 🎉**

Для початку роботи:
```bash
./setup_wsl.sh && ./run_video_translation.sh your_video.mp4
```
