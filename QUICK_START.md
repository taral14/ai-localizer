# 🚀 Швидкий старт - Переклад відео

## 1. Встановлення

```bash
# Встановіть залежності
pip install -r requirements.txt

# Перевірте налаштування
python check_setup.py
```

## 2. Базове використання

### Переклад відео з англійської на українську:
```bash
python src/main.py translate-video video.mp4 -s en -t uk
```

### Створення субтитрів:
```bash
python src/main.py video-subtitles video.mp4 -s en -t uk
```

## 3. Структура проекту

```
📁 test/
├── 📁 input/              ← Покладіть відео сюди
├── 📁 output/             ← Результати з'являться тут
├── 📁 voices/             ← Аудіо для TTS
├── 📁 src/
│   ├── main.py            ← CLI команди
│   ├── container.py       ← DI контейнер (ОНОВЛЕНО)
│   ├── config.yml         ← Конфігурація
│   └── 📁 services/
│       └── video_translation_service.py  ← НОВИЙ сервіс
├── google-credentials.json
└── requirements.txt       ← ОНОВЛЕНО
```

## 4. Всі доступні команди

### Переглянути допомогу:
```bash
python src/main.py --help
```

### Переклад відео:
```bash
# Базовий переклад
python src/main.py translate-video example.mp4

# З параметрами
python src/main.py translate-video example.mp4 --source en --target uk

# Зберегти оригінальне аудіо як фон
python src/main.py translate-video example.mp4 -s en -t uk --keep-original
```

### Створення субтитрів:
```bash
python src/main.py video-subtitles example.mp4 --source en --target uk
```

### Інші команди (вже були):
```bash
# TTS для книги
python src/main.py tts-book "назва_книги"

# Переклад книги
python src/main.py translate-book "назва_книги"
```

## 5. Приклад через код

```python
import os
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "./google-credentials.json"

from src.container import container

# Отримати сервіс через DI
service = container.video_translator()

# Перекласти відео
output = service.process(
    video_filename="video.mp4",
    source_lang="en",
    target_lang="uk"
)

print(f"Результат: {output}")
```

Або запустіть готовий приклад:
```bash
python example_video_translation.py
```

## 6. Підтримувані мови

### Розпізнавання (Google Speech Recognition):
- `en` - English
- `uk` - Українська  
- `ru` - Русский
- `de` - Deutsch
- `es` - Español
- `fr` - Français
- `it` - Italiano
- `pl` - Polski
- та інші...

### Переклад (Google Translate):
- Всі мови Google Translate (100+)

### TTS (Озвучення):
- **Українська** через UkrainianTTS (StyleTTS2)

## 7. Вирішення проблем

### Помилка: "No module named 'moviepy'"
```bash
pip install moviepy pydub SpeechRecognition
```

### Помилка: "FFmpeg not found"
- Windows: Завантажте з https://ffmpeg.org і додайте до PATH
- Або покладіть `ffmpeg.exe` в корінь проекту

### Помилка: "Google API credentials"
- Переконайтесь що `google-credentials.json` існує
- Перевірте що Translation API увімкнено в Google Cloud Console

### Відео обробляється довго
- Це нормально для довгих відео (розпізнавання + TTS займають час)
- Використовуйте GPU для прискорення TTS

## 8. Швидка перевірка

```bash
# Перевірити що все налаштовано
python check_setup.py

# Якщо все ✅ - можна починати!
python src/main.py translate-video your_video.mp4
```

## 📚 Детальна документація

Дивіться **VIDEO_TRANSLATION_README.md** для повної інформації.

---

**Створено з ❤️ для перекладу відео українською**
