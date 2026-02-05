# 🐳 Мікросервісна архітектура для перекладу відео

**Дата**: 5 лютого 2026  
**Концепція**: Розділити компоненти на окремі Docker сервіси

---

## 🎯 Проблема

**Поточна архітектура (монолітна):**
```
┌─────────────────────────────────────┐
│      Python venv (15+ GB)           │
│  ┌──────────┬──────────┬─────────┐  │
│  │ WhisperX │Ukrainian │ MoviePy │  │
│  │  PyTorch │   TTS    │ FFmpeg  │  │
│  │ (10 GB)  │  (3 GB)  │ (2 GB)  │  │
│  └──────────┴──────────┴─────────┘  │
└─────────────────────────────────────┘
```

**Проблеми:**
- ❌ Конфлікти залежностей
- ❌ Важко встановити
- ❌ Не масштабується
- ❌ Важко оновлювати

---

## ✅ Рішення: Мікросервіси

**Нова архітектура:**
```
┌──────────────────┐      ┌─────────────────┐
│  Gateway API     │      │  Orchestrator   │
│  (FastAPI)       │──────│  (Python/DI)    │
│  Port: 8000      │      │  Координація    │
└──────────────────┘      └─────────────────┘
         │                         │
         │                         │
    ┌────┴────┬────────┬──────────┴──────┐
    │         │        │                  │
┌───▼──┐  ┌──▼───┐  ┌─▼────┐  ┌─────────▼──┐
│ ASR  │  │ TTS  │  │Trans │  │   Video    │
│      │  │      │  │lator │  │  Processing│
│Whisper│ │UKR-TTS│ │Google│  │  (FFmpeg)  │
│ 5GB  │  │ 3GB  │  │ 0.5GB│  │   1GB      │
└──────┘  └──────┘  └──────┘  └────────────┘
```

**Переваги:**
- ✅ Кожен сервіс ізольований
- ✅ Легко масштабувати
- ✅ Можна оновлювати окремо
- ✅ Не залежать один від одного

---

## 📦 Структура проекту

```
project/
├── docker-compose.yml           # Головний конфіг
├── .env                         # Секрети
│
├── gateway/                     # API Gateway
│   ├── Dockerfile
│   ├── main.py                  # FastAPI
│   └── requirements.txt
│
├── orchestrator/                # Координатор
│   ├── Dockerfile
│   ├── orchestrator.py
│   ├── container.py             # DI (ваш існуючий)
│   └── requirements.txt
│
├── services/
│   ├── asr/                     # WhisperX сервіс
│   │   ├── Dockerfile
│   │   ├── server.py            # FastAPI
│   │   ├── whisperx_service.py  # Ваш існуючий
│   │   └── requirements.txt
│   │
│   ├── tts/                     # Ukrainian TTS
│   │   ├── Dockerfile
│   │   ├── server.py
│   │   ├── ukrainian_tts.py     # Ваш існуючий
│   │   └── requirements.txt
│   │
│   ├── translator/              # Google Translator
│   │   ├── Dockerfile
│   │   ├── server.py
│   │   └── requirements.txt
│   │
│   └── video/                   # Video processing
│       ├── Dockerfile
│       ├── server.py
│       ├── sync_service.py      # Синхронізація
│       └── requirements.txt
│
├── shared/                      # Спільний код
│   ├── models.py                # Pydantic models
│   └── utils.py
│
└── volumes/                     # Дані
    ├── models/                  # ML моделі (кеш)
    ├── cache/                   # Кеш результатів
    └── output/                  # Вихідні файли
```

---

## 🐳 Docker Compose конфігурація

```yaml
version: '3.8'

services:
  # API Gateway
  gateway:
    build: ./gateway
    ports:
      - "8000:8000"
    environment:
      - ASR_SERVICE_URL=http://asr:8001
      - TTS_SERVICE_URL=http://tts:8002
      - TRANSLATOR_SERVICE_URL=http://translator:8003
      - VIDEO_SERVICE_URL=http://video:8004
    depends_on:
      - asr
      - tts
      - translator
      - video
    networks:
      - app-network

  # ASR Service (WhisperX)
  asr:
    build: 
      context: ./services/asr
      dockerfile: Dockerfile
    environment:
      - CUDA_VISIBLE_DEVICES=0
      - MODEL_NAME=large-v3
    volumes:
      - ./volumes/models/whisperx:/models
      - ./volumes/cache:/cache
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    networks:
      - app-network

  # TTS Service (Ukrainian TTS)
  tts:
    build: ./services/tts
    environment:
      - CUDA_VISIBLE_DEVICES=0
    volumes:
      - ./volumes/models/ukrainian_tts:/models
      - ./volumes/cache:/cache
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    networks:
      - app-network

  # Translator Service
  translator:
    build: ./services/translator
    environment:
      - GOOGLE_APPLICATION_CREDENTIALS=/secrets/google-credentials.json
    volumes:
      - ./google-credentials.json:/secrets/google-credentials.json:ro
    networks:
      - app-network

  # Video Processing Service
  video:
    build: ./services/video
    volumes:
      - ./input:/input
      - ./output:/output
      - ./volumes/cache:/cache
    networks:
      - app-network

  # Redis (для черг і кешування)
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    networks:
      - app-network

networks:
  app-network:
    driver: bridge

volumes:
  redis_data:
```

---

## 🔧 Приклад ASR сервісу

### `services/asr/Dockerfile`

```dockerfile
FROM nvidia/cuda:12.1.0-base-ubuntu22.04

# Встановити Python
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3-pip \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Встановити залежності
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Копіювати код
COPY . .

# Відкрити порт
EXPOSE 8001

# Запустити
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8001"]
```

### `services/asr/requirements.txt`

```txt
fastapi
uvicorn[standard]
whisperx
torch
torchaudio
pydantic
```

### `services/asr/server.py`

```python
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import whisperx
import torch
from pathlib import Path
import os

app = FastAPI(title="ASR Service")

# Глобальна модель (завантажується один раз)
device = "cuda" if torch.cuda.is_available() else "cpu"
model = None
align_model = None

@app.on_event("startup")
async def load_model():
    global model
    model_name = os.getenv("MODEL_NAME", "large-v3")
    print(f"Loading WhisperX model: {model_name}...")
    model = whisperx.load_model(model_name, device, compute_type="float16")
    print("Model loaded!")

class TranscriptionRequest(BaseModel):
    language: Optional[str] = None
    word_timestamps: bool = True

class TranscriptionResponse(BaseModel):
    segments: List[dict]
    language: str

@app.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe(
    file: UploadFile = File(...),
    language: Optional[str] = None,
    word_timestamps: bool = True
):
    """Транскрибувати аудіо"""
    try:
        # Зберегти тимчасово
        temp_path = f"/tmp/{file.filename}"
        with open(temp_path, "wb") as f:
            f.write(await file.read())
        
        # Транскрибувати
        audio = whisperx.load_audio(temp_path)
        result = model.transcribe(audio, batch_size=16, language=language)
        
        detected_language = result.get("language", language or "en")
        segments = result["segments"]
        
        # Word-level alignment
        if word_timestamps:
            global align_model
            if align_model is None:
                align_model, metadata = whisperx.load_align_model(
                    language_code=detected_language,
                    device=device
                )
            
            result = whisperx.align(
                segments,
                align_model,
                metadata,
                audio,
                device
            )
            segments = result["segments"]
        
        # Видалити тимчасовий файл
        Path(temp_path).unlink()
        
        return TranscriptionResponse(
            segments=segments,
            language=detected_language
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "model_loaded": model is not None,
        "device": device
    }
```

---

## 🚀 Використання

### 1. Запустити всі сервіси:

```bash
docker-compose up -d
```

### 2. Використати через API:

```python
import requests

# Транскрибувати аудіо
with open("audio.mp3", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/transcribe",
        files={"file": f},
        data={"language": "en"}
    )

segments = response.json()["segments"]

# Перекласти
response = requests.post(
    "http://localhost:8000/api/translate",
    json={
        "text": "Hello world",
        "target_language": "uk"
    }
)

# Синтезувати TTS
response = requests.post(
    "http://localhost:8000/api/tts",
    json={"text": "Привіт світ"}
)
```

### 3. Або через CLI (orchestrator):

```bash
# Оркестратор внутрішньо викликає мікросервіси
docker-compose exec orchestrator python src/main.py translate-video video.mp4
```

---

## 📊 Порівняння підходів

| Аспект | Монолітна | Мікросервіси |
|--------|-----------|--------------|
| **Розмір** | 15 GB (все разом) | 2-5 GB (по сервісу) |
| **Встановлення** | Складне | `docker-compose up` |
| **Конфлікти** | ❌ Багато | ✅ Ізольовано |
| **Масштабування** | ❌ Важко | ✅ Легко (k8s) |
| **Оновлення** | ❌ Все одразу | ✅ По сервісу |
| **GPU** | ❌ Конкуренція | ✅ Розподіл |
| **Розробка** | ✅ Простіше | ⚠️ Складніше |

---

## 🎯 Рекомендація

### Варіант 1: Гібридний (РЕКОМЕНДУЮ для початку) ⭐

**Ідея:** Тільки важкі сервіси в Docker, решта локально

```yaml
version: '3.8'

services:
  # Тільки WhisperX в Docker (найважчий)
  whisperx:
    image: whisperx-service
    ports:
      - "8001:8001"
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]

  # Ukrainian TTS в Docker
  ukrainian-tts:
    image: ukrainian-tts-service
    ports:
      - "8002:8002"
```

**Локально (ваш проект):**
- Оркестратор (Python)
- Translator (легкий)
- Video processing (легкий)

**Переваги:**
- ✅ Ізоляція важких залежностей
- ✅ Простота розробки
- ✅ Швидкий старт

---

### Варіант 2: Повні мікросервіси

Все в Docker як показано вище.

**Коли використовувати:**
- Production середовище
- Кілька розробників
- Потрібне масштабування

---

## 🛠️ Наступні кроки

**Хочете щоб я:**

1. ✅ **Створив Docker конфігурацію** для WhisperX + Ukrainian TTS (гібридний підхід)?
2. ✅ **Створив FastAPI обгортки** для сервісів?
3. ✅ **Оновив ваш проект** щоб працювати з Docker сервісами через HTTP?

**Або продовжимо з монолітним підходом** якщо вам так зручніше для розробки?

---

**Автор**: AI Assistant  
**Дата**: 5 лютого 2026
