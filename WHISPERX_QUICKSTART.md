# 🚀 WhisperX Quick Start

## 1️⃣ Тест (1 хвилина)

```bash
# Перевірити що все працює
python src/main.py test-whisperx
```

**Очікується:**
```
✅ WhisperX service initialized: device=cuda, model=large-v3
✅ WhisperX сервіс готовий до роботи!
```

---

## 2️⃣ Транскрибувати аудіо (2 хвилини)

```bash
# Базовий приклад
python src/main.py transcribe input/audio.mp3

# SRT субтитри
python src/main.py transcribe input/audio.mp3 --format srt --save output/subs.srt

# Простий текст
python src/main.py transcribe input/audio.mp3 --format text

# Вказати мову
python src/main.py transcribe input/audio.mp3 --lang uk
```

---

## 3️⃣ Використати в коді (5 хвилин)

```python
from container import container

# Отримати сервіс
whisperx = container.whisperx_service()

# Транскрибувати
segments = whisperx.transcribe("audio.mp3", language="en")

# Вивести результат
for segment in segments:
    print(f"[{segment['start']:.2f}s - {segment['end']:.2f}s]")
    print(f"  {segment['text']}")
    
    # Word-level timestamps
    for word in segment.get('words', []):
        print(f"    {word['word']}: {word['start']:.2f}s - {word['end']:.2f}s")
```

---

## 📊 Результат

```json
[
  {
    "start": 0.5,
    "end": 4.2,
    "text": "Hello, how are you today?",
    "words": [
      {"word": "Hello,", "start": 0.5, "end": 1.2, "score": 0.95},
      {"word": "how", "start": 1.3, "end": 1.5, "score": 0.98},
      {"word": "are", "start": 1.5, "end": 1.7, "score": 0.97},
      {"word": "you", "start": 1.7, "end": 2.0, "score": 0.99},
      {"word": "today?", "start": 2.1, "end": 2.8, "score": 0.96}
    ]
  }
]
```

**Ідеально для синхронізації відео!** ✅

---

## ⚙️ Налаштування

**Файл**: `src/config.yml`

```yaml
whisperx:
  model_name: "large-v3"  # tiny, small, base, medium, large-v3
  device: "cuda"          # cuda або cpu
  compute_type: "float16" # float16 (GPU) або int8 (CPU)
  batch_size: 16          # Менше якщо мало пам'яті
```

---

## 🆘 Проблеми?

### CUDA out of memory
```yaml
whisperx:
  batch_size: 8        # Менше батч
  model_name: "medium" # Менша модель
```

### Повільно на CPU
```yaml
whisperx:
  model_name: "tiny"   # Найшвидша модель
  batch_size: 4
```

---

## 📚 Детальна документація

Див. `WHISPERX_GUIDE.md` для повної інформації.

---

**Готово!** 🎉 WhisperX інтегровано в ваш проект через DI контейнер.
