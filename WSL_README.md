# 🐧 Використання в WSL (Windows Subsystem for Linux)

## Швидкий старт

### 1. Перше налаштування

```bash
# Зробіть скрипти виконуваними
chmod +x setup_wsl.sh run_video_translation.sh

# Запустіть налаштування (один раз)
./setup_wsl.sh
```

Цей скрипт автоматично:
- ✅ Перевірить Python та FFmpeg
- ✅ Створить віртуальне середовище
- ✅ Встановить всі залежності
- ✅ Створить необхідні директорії
- ✅ Перевірить конфігурацію

### 2. Використання

#### Варіант А: Через зручний скрипт (рекомендовано)

```bash
# Базовий переклад (англійська → українська)
./run_video_translation.sh video.mp4

# З параметрами
./run_video_translation.sh video.mp4 -s en -t uk

# Зберегти оригінальне аудіо
./run_video_translation.sh video.mp4 -s en -t uk --keep-original

# Тільки субтитри
./run_video_translation.sh video.mp4 --subtitles -s en -t uk
```

#### Варіант Б: Ручний запуск

```bash
# Активувати віртуальне середовище
source venv/bin/activate

# Запустити команду
python src/main.py translate-video video.mp4 -s en -t uk

# Вийти з віртуального середовища
deactivate
```

## 📦 Встановлення залежностей

### Автоматично (рекомендовано)

```bash
./setup_wsl.sh
```

### Вручну

```bash
# 1. Оновити систему
sudo apt update

# 2. Встановити системні залежності
sudo apt install -y python3 python3-pip python3-venv ffmpeg libsndfile1-dev

# 3. Створити віртуальне середовище
python3 -m venv venv

# 4. Активувати середовище
source venv/bin/activate

# 5. Встановити Python пакети
pip install --upgrade pip
pip install -r requirements.txt
```

## 🔧 Налаштування

### Google Cloud Credentials

```bash
# Покладіть файл credentials в корінь проекту
cp /mnt/c/Users/YourName/Downloads/google-credentials.json ./

# Або створіть symbolic link
ln -s /mnt/c/path/to/google-credentials.json ./google-credentials.json
```

### Конфігурація (config.yml)

```yaml
shared:
  input_dir: "./input"
  output_dir: "./output"

google_translator:
  project_id: "your-project-id"
  location: "global"

ukrainian_tts:
  prompt_audio: "./voices/Марина Панас.wav"
```

## 📂 Робота з файлами

### Копіювання файлів з Windows

```bash
# Скопіювати відео з Windows
cp /mnt/c/Users/YourName/Videos/video.mp4 ./input/

# Або створити symbolic link
ln -s /mnt/c/Users/YourName/Videos ./windows_videos
```

### Відкрити результати в Windows

```bash
# Відкрити папку output в Windows Explorer
explorer.exe ./output

# Або відкрити конкретне відео
explorer.exe ./output/video_translated.mp4
```

## 🚀 Приклади команд

### Базові приклади

```bash
# Переклад англійського відео
./run_video_translation.sh lecture.mp4 -s en -t uk

# Переклад російського відео
./run_video_translation.sh russian_video.mp4 -s ru -t uk

# Створення субтитрів
./run_video_translation.sh movie.mp4 --subtitles -s en -t uk
```

### Пакетна обробка

```bash
#!/bin/bash
# batch_translate.sh - переклад кількох відео

source venv/bin/activate

for video in input/*.mp4; do
    filename=$(basename "$video")
    echo "Обробка: $filename"
    python src/main.py translate-video "$filename" -s en -t uk
done
```

Зробіть виконуваним та запустіть:
```bash
chmod +x batch_translate.sh
./batch_translate.sh
```

## 🔍 Діагностика

### Перевірка налаштувань

```bash
source venv/bin/activate
python check_setup.py
```

### Перевірка шляхів

```bash
# Поточна директорія
pwd

# Список файлів
ls -la input/
ls -la output/

# Перевірка Python середовища
which python
python --version
```

### Перевірка FFmpeg

```bash
ffmpeg -version
which ffmpeg
```

### Логи помилок

```bash
# Запуск з детальними логами
python src/main.py translate-video video.mp4 -s en -t uk 2>&1 | tee translation.log

# Переглянути останні 50 рядків логу
tail -50 translation.log
```

## ⚡ Оптимізація для WSL

### GPU прискорення (якщо є NVIDIA GPU)

WSL2 підтримує CUDA. Для прискорення TTS:

```bash
# Перевірка підтримки CUDA
nvidia-smi

# Встановлення CUDA-версії PyTorch
source venv/bin/activate
pip uninstall torch torchaudio
pip install torch==2.2.0 torchaudio==2.2.0 --index-url https://download.pytorch.org/whl/cu118
```

### Збільшення швидкості роботи

```bash
# Використання /tmp для тимчасових файлів (швидше)
export TMPDIR=/tmp

# Запуск з вищим пріоритетом
nice -n -10 ./run_video_translation.sh video.mp4
```

## 🐛 Вирішення проблем

### Помилка: "Permission denied"

```bash
chmod +x setup_wsl.sh run_video_translation.sh
```

### Помилка: "python3: command not found"

```bash
sudo apt update
sudo apt install python3 python3-pip
```

### Помилка: "ffmpeg: not found"

```bash
sudo apt update
sudo apt install ffmpeg libsndfile1-dev
```

### Помилка: "No module named 'moviepy'"

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Помилка з правами доступу до файлів Windows

```bash
# Змініть права доступу
chmod 644 ./input/*.mp4

# Або скопіюйте файли в WSL filesystem (швидше)
cp /mnt/c/path/to/video.mp4 ./input/
```

### Повільна робота з файлами Windows

WSL працює швидше з файлами в Linux filesystem:

```bash
# Перемістіть проект в home директорію WSL
cd ~
cp -r /mnt/c/Users/pasec/PhpstormProjects/test ./video-translator
cd video-translator
```

## 📊 Продуктивність

### Типовий час обробки (на прикладі)

| Тривалість відео | Час обробки | Примітка |
|-----------------|-------------|----------|
| 1 хвилина       | 2-3 хв      | CPU only |
| 5 хвилин        | 8-12 хв     | CPU only |
| 1 хвилина       | 1-2 хв      | з GPU    |
| 5 хвилин        | 4-6 хв      | з GPU    |

Фактори що впливають:
- Якість аудіо (чіткість мовлення)
- Швидкість інтернету (Google API)
- Наявність GPU для TTS
- Розташування файлів (Linux vs Windows FS)

## 💡 Поради

1. **Для кращої продуктивності** - тримайте проект та файли в Linux filesystem (`~/`), а не в `/mnt/c/`

2. **Для великих файлів** - використовуйте `screen` або `tmux` щоб процес продовжувався після закриття терміналу:
   ```bash
   screen -S video-translation
   ./run_video_translation.sh big_video.mp4
   # Ctrl+A, потім D для відключення
   # screen -r video-translation для повернення
   ```

3. **Пакетна обробка** - створіть список відео та обробляйте їх автоматично
   ```bash
   ls input/*.mp4 | while read video; do
       ./run_video_translation.sh $(basename "$video")
   done
   ```

4. **Моніторинг ресурсів**:
   ```bash
   # В іншому терміналі
   watch -n 1 'ps aux | grep python'
   htop
   ```

## 🔗 Корисні команди

```bash
# Швидкий доступ до проекту
echo "alias vt='cd ~/PhpstormProjects/test && source venv/bin/activate'" >> ~/.bashrc
source ~/.bashrc

# Тепер можна швидко активувати:
vt

# Переглянути допомогу
python src/main.py --help

# Перевірити статус обробки
ls -lht output/ | head

# Очистити тимчасові файли
rm output/*_temp.wav output/temp_chunk_*.wav
```

## 📚 Додаткові ресурси

- Основна документація: `VIDEO_TRANSLATION_README.md`
- Швидкий старт: `QUICK_START.md`
- Приклад коду: `example_video_translation.py`
- Перевірка: `check_setup.py`

---

**Готово до роботи в WSL! 🎉**
