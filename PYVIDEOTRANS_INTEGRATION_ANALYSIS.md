# 📊 Аналіз інтеграції pyvideotrans в проект

**Дата аналізу**: 5 лютого 2026  
**Завдання**: Оцінка складності впровадження pyvideotrans як сервісу в існуючий DI-based проект

---

## 🏗️ Архітектурний огляд

### Ваш проект (поточний)

```
Архітектура: DI (dependency-injector) + Typer CLI
├── src/
│   ├── container.py           # DI контейнер (55 рядків)
│   ├── config.yml             # Конфігурація
│   ├── services/              # Чисті сервіси (без GUI)
│   │   ├── video_translation_service.py
│   │   ├── youtube_downloader.py
│   │   ├── cache_service.py
│   │   └── ukrainian_tts.py
│   └── main.py                # CLI (Typer)

Принципи:
✅ Dependency Injection
✅ Модульність (кожен сервіс незалежний)
✅ Простота (мінімальні залежності)
✅ Конфігурація через YAML
```

### pyvideotrans

```
Архітектура: Монолітна + GUI (PySide6)
├── videotrans/
│   ├── configure/config.py    # Глобальна конфігурація (664 рядки)
│   │   └── Глобальні змінні, черги, стан
│   ├── task/                  # Задачі (не сервіси!)
│   │   ├── trans_create.py    # Головна задача (1591 рядок!)
│   │   ├── _base.py
│   │   ├── _dubbing.py
│   │   └── ...
│   ├── tts/                   # 29 TTS провайдерів
│   ├── recognition/           # 4 ASR модулів
│   ├── translator/            # 25 перекладачів
│   └── ui/                    # GUI (PySide6)

Принципи:
❌ Глобальний стан (config.py)
❌ Тісне зв'язування (GUI + логіка)
❌ Важко тестувати
❌ Складна конфігурація
✅ Багато функцій (синхронізація, дияризація)
```

---

## 📋 Порівняльна таблиця

| Аспект | Ваш проект | pyvideotrans | Складність інтеграції |
|--------|------------|--------------|----------------------|
| **Архітектура** | DI + чисті сервіси | Глобальний стан + задачі | 🔴 Висока |
| **Залежності** | ~15 пакетів | 259 пакетів | 🔴 Висока |
| **Python версія** | 3.12 | **Строго 3.10** | 🔴 Критична |
| **Конфігурація** | YAML (~9 рядків) | Глобальні змінні (~664 рядки) | 🟡 Середня |
| **Модульність** | Незалежні сервіси | Тісно зв'язані модулі | 🔴 Висока |
| **Тестування** | Легко (DI) | Складно (глобальний стан) | 🔴 Висока |
| **CLI** | Typer (простий) | argparse (складний, 480 рядків) | 🟢 Низька |
| **Кешування** | Ваш CacheService | Немає | 🟢 Низька |
| **TTS** | ukrainian_tts | 29 провайдерів (без ukrainian_tts) | 🟡 Середня |
| **Синхронізація** | ❌ Немає | ✅ Є (faster-whisper) | 🟢 Низька |

---

## 🎯 Варіанти інтеграції

### Варіант 1: Повна інтеграція (переписати pyvideotrans) ❌ НЕ РЕКОМЕНДОВАНО

**Що потрібно:**

1. **Видалити глобальний стан** (~2000 рядків коду)
   ```python
   # Було (pyvideotrans)
   from videotrans.configure import config
   config.current_status = 'ing'
   
   # Має бути (ваш стиль)
   class VideoTranslationService:
       def __init__(self, config: Config):
           self.config = config
   ```

2. **Переписати всі задачі як сервіси**
   - `TransCreate` (1591 рядок) → `VideoTranslationService`
   - `SpeechToText` → `SpeechRecognitionService`
   - `DubbingSrt` → `TTSService`
   - `TranslateSrt` → `TranslationService`

3. **Створити DI контейнер**
   ```python
   class PyvideotransContainer(containers.DeclarativeContainer):
       config = providers.Configuration()
       
       # 29 TTS провайдерів
       edge_tts = providers.Factory(EdgeTTS, ...)
       azure_tts = providers.Factory(AzureTTS, ...)
       # ... ще 27
       
       # 4 ASR модулі
       faster_whisper = providers.Factory(FasterWhisper, ...)
       openai_whisper = providers.Factory(OpenAIWhisper, ...)
       # ... ще 2
       
       # 25 перекладачів
       google_translator = providers.Factory(GoogleTranslator, ...)
       deepl_translator = providers.Factory(DeepLTranslator, ...)
       # ... ще 23
   ```

4. **Видалити GUI залежності**
   - Видалити PySide6 (86 MB)
   - Видалити всі `_signal()` виклики
   - Видалити UI модулі

**Складність**: 🔴🔴🔴🔴🔴 (5/5)  
**Час**: ~2-4 тижні повного рефакторингу  
**Ризик**: Дуже високий (можна зламати функціонал)

---

### Варіант 2: Обгортка навколо pyvideotrans ⚠️ МОЖЛИВО

**Ідея**: Створити сервіс-адаптер, який викликає pyvideotrans через subprocess або API

```python
# src/services/pyvideotrans_service.py
import subprocess
from pathlib import Path
from typing import Optional

class PyVideoTransService:
    """Обгортка навколо pyvideotrans CLI"""
    
    def __init__(self, pyvideotrans_path: str = "../pyvideotrans"):
        self.pyvideotrans_path = Path(pyvideotrans_path)
        self.cli_path = self.pyvideotrans_path / "cli.py"
    
    def translate_video(
        self,
        video_path: str,
        source_lang: str = "en",
        target_lang: str = "uk",
        tts_type: str = "edgeTTS"  # Не ukrainian_tts!
    ) -> Path:
        """Переклад відео через pyvideotrans"""
        
        cmd = [
            "uv", "run",  # або python3.10
            str(self.cli_path),
            "--task", "vtv",
            "--name", f'"{video_path}"',
            "--source_language_code", source_lang,
            "--target_language_code", target_lang,
            "--tts_type", self._get_tts_id(tts_type),
            "--recogn_type", "0",  # faster-whisper
            "--model_name", "large-v3"
        ]
        
        # Запуск через subprocess
        result = subprocess.run(
            cmd,
            cwd=self.pyvideotrans_path,
            capture_output=True,
            text=True,
            timeout=3600  # 1 година
        )
        
        if result.returncode != 0:
            raise RuntimeError(f"pyvideotrans failed: {result.stderr}")
        
        # Шукаємо вихідний файл
        output_path = self._find_output_file(video_path)
        return output_path
    
    def _get_tts_id(self, tts_type: str) -> str:
        """Мапінг назв TTS на ID"""
        mapping = {
            "edgeTTS": "0",
            "azure": "17",
            "openai": "14",
            # ukrainian_tts не підтримується!
        }
        return mapping.get(tts_type, "0")
```

**Інтеграція в DI:**

```python
# src/container.py
from services.pyvideotrans_service import PyVideoTransService

class AppContainer(containers.DeclarativeContainer):
    # ... існуючі сервіси
    
    pyvideotrans = providers.Factory(
        PyVideoTransService,
        pyvideotrans_path=config.pyvideotrans.path
    )
```

**Проблеми**:

1. ❌ **Python 3.10 vs 3.12**
   - Вам потрібен окремий venv з Python 3.10
   - Або використовувати `uv` для ізоляції

2. ❌ **Немає ukrainian_tts**
   - Тільки Edge-TTS, Azure, OpenAI тощо
   - Можна додати ukrainian_tts в pyvideotrans (див. Варіант 3)

3. ⚠️ **Важко дебажити**
   - Помилки через subprocess
   - Важко передати прогрес

4. ⚠️ **259 залежностей**
   - Величезний розмір (~500+ MB)
   - Конфлікти версій

**Складність**: 🟡🟡🟡 (3/5)  
**Час**: ~4-8 годин  
**Ризик**: Середній

---

### Варіант 3: Додати ukrainian_tts в pyvideotrans ⭐ РЕКОМЕНДОВАНО

**Ідея**: Створити адаптер для ukrainian_tts як новий TTS провайдер в pyvideotrans

```python
# pyvideotrans/videotrans/tts/_ukrainiantts.py
from dataclasses import dataclass
from pathlib import Path
from videotrans.tts._base import BaseTTS
from videotrans.configure import config

@dataclass
class UkrainianTTS(BaseTTS):
    """Ukrainian TTS adapter for pyvideotrans"""
    
    def __post_init__(self):
        super().__post_init__()
        # Імпортуємо ukrainian_tts
        try:
            from ukrainian_tts.tts import TTS
            self.model = TTS(device='cuda')
        except Exception as e:
            config.logger.error(f"Failed to load ukrainian_tts: {e}")
            raise
    
    def _exec(self) -> None:
        """Основний метод синтезу"""
        self._local_mul_thread(self._item_task, self.queue_tts)
    
    def _item_task(self, item, index):
        """Синтез одного сегмента"""
        try:
            # Дані з item
            text = item['text']
            filename = item['filename']
            
            # Синтез через ukrainian_tts
            with open(filename + ".wav", "wb") as f:
                _, audio = self.model.tts(
                    text,
                    voice='random',  # або з конфігу
                    voice_speaker=None,
                    causal_decoder_seed=None
                )
                # Зберігаємо audio
                import soundfile as sf
                sf.write(filename + ".wav", audio, self.model.sample_rate)
            
            # Оновлюємо прогрес
            self._signal(text=f"[{self.has_done}/{self.len}] Ukrainian TTS")
            
        except Exception as e:
            self.error = str(e)
            config.logger.error(f"Ukrainian TTS failed: {e}")
```

**Реєстрація в pyvideotrans:**

```python
# pyvideotrans/videotrans/tts/__init__.py

from videotrans.tts._ukrainiantts import UkrainianTTS

# Додаємо новий ID
UKRAINIAN_TTS = 31  # Наступний після GOOGLECLOUD_TTS

_ID_NAME_DICT = {
    # ... існуючі
    GOOGLECLOUD_TTS: "Google Cloud TTS",
    UKRAINIAN_TTS: "Ukrainian TTS (Local)",  # НОВИЙ
}

# Додаємо в функцію run()
def run(*, queue_tts=None, language=None, uuid=None, play=False, is_test=False, tts_type=0) -> None:
    # ... існуючі
    elif tts_type == UKRAINIAN_TTS:
        UkrainianTTS(**kwargs).run()
```

**Використання:**

```bash
cd pyvideotrans
uv run cli.py --task vtv \
  --name "../input/video.mp4" \
  --source_language_code en \
  --target_language_code uk \
  --tts_type 31  # Ukrainian TTS
```

**Переваги:**

1. ✅ Синхронізація з таймінгами (faster-whisper)
2. ✅ ukrainian_tts локально
3. ✅ Всі функції pyvideotrans (дияризація, субтитри)
4. ✅ Не треба переписувати архітектуру

**Недоліки:**

1. ⚠️ Форк проекту (важко оновлювати)
2. ⚠️ Python 3.10 (окремий venv)
3. ⚠️ 259 залежностей
4. ⚠️ Не використовує ваш DI

**Складність**: 🟡🟡 (2/5)  
**Час**: ~2-4 години  
**Ризик**: Низький

---

### Варіант 4: Запозичити ТІЛЬКИ синхронізацію з pyvideotrans ⭐⭐ НАЙКРАЩЕ

**Ідея**: Взяти з pyvideotrans тільки логіку синхронізації і додати в ваш `VideoTranslationService`

**Що запозичити:**

1. **faster-whisper з таймінгами** (замість speech_recognition)
2. **Посегментний переклад**
3. **Посегментний синтез + розтягування**
4. **Склеювання аудіосегментів**

**Приклад:**

```python
# src/services/video_translation_service.py (оновлений)
import os
from pathlib import Path
from typing import List, Dict
from faster_whisper import WhisperModel  # НОВЕ
import librosa  # НОВЕ: для розтягування
import soundfile as sf
from pydub import AudioSegment
from services.google_translator import GoogleTranslator
from services.ukrainian_tts import UkrainianTTS
from services.cache_service import CacheService


class VideoTranslationService:
    """Сервіс для перекладу відео з синхронізацією"""
    
    def __init__(
        self,
        translator: GoogleTranslator,
        tts: UkrainianTTS,
        input_dir: str = "./input",
        output_dir: str = "./output",
        use_cache: bool = True,
        whisper_model: str = "large-v3"  # НОВЕ
    ):
        self.translator = translator
        self.tts = tts
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.use_cache = use_cache
        self.cache = CacheService() if use_cache else None
        
        # НОВЕ: faster-whisper замість speech_recognition
        self.whisper = WhisperModel(
            whisper_model,
            device="cuda",
            compute_type="float16"
        )
        
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def process_with_sync(
        self,
        video_filename: str,
        source_lang: str = "en",
        target_lang: str = "uk"
    ) -> Path:
        """
        Обробка відео з синхронізацією аудіо
        """
        print(f"🎬 Починаємо обробку з синхронізацією: {video_filename}")
        
        video_path = self.input_dir / video_filename
        video_name = video_path.stem
        temp_audio = self.output_dir / f"{video_name}_temp.wav"
        output_video = self.output_dir / f"{video_name}_synced.mp4"
        
        # 1. Витягуємо аудіо
        from moviepy import VideoFileClip
        video_clip = VideoFileClip(str(video_path))
        video_clip.audio.write_audiofile(str(temp_audio), logger=None)
        
        # 2. НОВЕ: Розпізнаємо з таймінгами
        print("🎤 Розпізнаємо мовлення з таймінгами...")
        segments = self._recognize_with_timestamps(temp_audio, source_lang)
        
        # Приклад segments:
        # [
        #   {'start': 0.0, 'end': 5.23, 'text': 'Welcome back'},
        #   {'start': 5.5, 'end': 10.12, 'text': "I'm so excited"},
        #   ...
        # ]
        
        # 3. Перекладаємо кожен сегмент
        print("🌐 Перекладаємо сегменти...")
        translated_segments = self._translate_segments(segments, source_lang, target_lang)
        
        # 4. Синтезуємо кожен сегмент з ukrainian_tts
        print("🔊 Синтезуємо аудіо сегментів...")
        audio_segments = self._synthesize_segments(translated_segments)
        
        # 5. НОВЕ: Розтягуємо/стискаємо під оригінальний тайминг
        print("⏱️ Синхронізуємо тайминги...")
        synced_segments = self._sync_segments(audio_segments, segments)
        
        # 6. Склеюємо всі сегменти
        print("🔗 Склеюємо аудіо...")
        final_audio = self._merge_segments(synced_segments, video_clip.duration)
        
        # 7. Об'єднуємо з відео
        print("🎥 Об'єднуємо з відео...")
        final_audio_path = self.output_dir / f"{video_name}_synced_audio.wav"
        final_audio.export(str(final_audio_path), format="wav")
        
        audio_clip = AudioFileClip(str(final_audio_path))
        final_video = video_clip.with_audio(audio_clip)
        final_video.write_videofile(str(output_video), logger=None)
        
        # Cleanup
        video_clip.close()
        audio_clip.close()
        temp_audio.unlink()
        final_audio_path.unlink()
        
        return output_video
    
    def _recognize_with_timestamps(
        self,
        audio_path: Path,
        language: str
    ) -> List[Dict]:
        """Розпізнавання з таймінгами через faster-whisper"""
        segments, info = self.whisper.transcribe(
            str(audio_path),
            language=language,
            beam_size=5,
            vad_filter=True,  # Видалення тиші
            word_timestamps=False  # Можна True для більшої точності
        )
        
        result = []
        for segment in segments:
            result.append({
                'start': segment.start,
                'end': segment.end,
                'text': segment.text.strip(),
                'duration': segment.end - segment.start
            })
        
        print(f"  ✓ Розпізнано {len(result)} сегментів")
        return result
    
    def _translate_segments(
        self,
        segments: List[Dict],
        source_lang: str,
        target_lang: str
    ) -> List[Dict]:
        """Переклад кожного сегмента"""
        translated = []
        
        for i, seg in enumerate(segments):
            # Кешування
            if self.cache:
                trans_text = self.cache.get_translation_cache(
                    seg['text'], source_lang, target_lang
                )
            else:
                trans_text = None
            
            if not trans_text:
                trans_text = self.translator.translate(
                    seg['text'],
                    target_language=target_lang
                )
                if self.cache:
                    self.cache.save_translation_cache(
                        seg['text'], source_lang, target_lang, trans_text
                    )
            
            translated.append({
                **seg,
                'translated_text': trans_text
            })
            
            print(f"  [{i+1}/{len(segments)}] {seg['text'][:30]}... → {trans_text[:30]}...")
        
        return translated
    
    def _synthesize_segments(self, segments: List[Dict]) -> List[Dict]:
        """Синтез кожного сегмента через ukrainian_tts"""
        audio_segments = []
        
        for i, seg in enumerate(segments):
            print(f"  [{i+1}/{len(segments)}] Синтезуємо: {seg['translated_text'][:40]}...")
            
            # Синтез через ukrainian_tts
            _, audio_data = self.tts.synthesize(seg['translated_text'])
            
            # Зберігаємо тимчасово
            temp_file = self.output_dir / f"segment_{i:04d}.wav"
            sf.write(str(temp_file), audio_data, self.tts.sample_rate)
            
            audio_segments.append({
                **seg,
                'audio_file': temp_file,
                'synthesized_duration': len(audio_data) / self.tts.sample_rate
            })
        
        return audio_segments
    
    def _sync_segments(
        self,
        audio_segments: List[Dict],
        original_segments: List[Dict]
    ) -> List[Dict]:
        """Розтягування/стиснення аудіо під оригінальний тайминг"""
        synced = []
        
        for i, (audio_seg, orig_seg) in enumerate(zip(audio_segments, original_segments)):
            orig_duration = orig_seg['duration']
            synth_duration = audio_seg['synthesized_duration']
            
            # Коефіцієнт розтягування
            stretch_factor = synth_duration / orig_duration
            
            if abs(stretch_factor - 1.0) > 0.1:  # Якщо різниця > 10%
                print(f"  ⏱️ Сегмент {i+1}: розтягуємо x{stretch_factor:.2f}")
                
                # Розтягуємо через librosa
                audio, sr = librosa.load(str(audio_seg['audio_file']), sr=None)
                audio_stretched = librosa.effects.time_stretch(audio, rate=stretch_factor)
                
                # Зберігаємо
                synced_file = self.output_dir / f"synced_{i:04d}.wav"
                sf.write(str(synced_file), audio_stretched, sr)
            else:
                synced_file = audio_seg['audio_file']
            
            synced.append({
                **audio_seg,
                'synced_file': synced_file,
                'start': orig_seg['start'],
                'end': orig_seg['end']
            })
        
        return synced
    
    def _merge_segments(
        self,
        segments: List[Dict],
        total_duration: float
    ) -> AudioSegment:
        """Склеювання всіх сегментів з паузами"""
        # Створюємо порожнє аудіо (тиша)
        final_audio = AudioSegment.silent(duration=int(total_duration * 1000))
        
        for seg in segments:
            # Завантажуємо сегмент
            audio = AudioSegment.from_wav(str(seg['synced_file']))
            
            # Вставляємо на правильну позицію
            start_ms = int(seg['start'] * 1000)
            final_audio = final_audio.overlay(audio, position=start_ms)
            
            # Видаляємо тимчасовий файл
            seg['synced_file'].unlink()
            if 'audio_file' in seg and seg['audio_file'] != seg['synced_file']:
                seg['audio_file'].unlink()
        
        return final_audio
```

**Оновлення requirements.txt:**

```txt
# ... існуючі

# НОВІ для синхронізації
faster-whisper>=1.2.1
librosa>=0.11.0
soundfile>=0.13.1
```

**Оновлення CLI:**

```python
# src/main.py
@app.command()
def youtube_translate_synced(
    url: str,
    source_lang: str = "en",
    target_lang: str = "uk"
):
    """Переклад YouTube відео з синхронізацією"""
    downloader = container.youtube_downloader()
    video_translator = container.video_translator()
    
    # Завантажуємо
    video_file = downloader.download(url)
    
    # Перекладаємо з синхронізацією
    output = video_translator.process_with_sync(
        video_file.name,
        source_lang=source_lang,
        target_lang=target_lang
    )
    
    print(f"✅ Готово! {output}")
```

**Переваги:**

1. ✅ Синхронізація аудіо з відео
2. ✅ Використовуєте ukrainian_tts
3. ✅ Ваша DI архітектура
4. ✅ Мінімальні нові залежності (~3 пакети)
5. ✅ Python 3.12 (ваша версія)
6. ✅ Легко тестувати і підтримувати

**Недоліки:**

1. ⚠️ Немає GUI (але вам не потрібен)
2. ⚠️ Немає деяких фіч pyvideotrans (дияризація, voice cloning)
3. ⚠️ Треба написати логіку (~200-300 рядків)

**Складність**: 🟢🟢 (2/5)  
**Час**: ~4-6 годин  
**Ризик**: Низький

---

## 📊 Підсумкова порівняльна таблиця

| Варіант | Складність | Час | ukrainian_tts | Синхронізація | Ваш DI | Python 3.12 | Рекомендація |
|---------|------------|-----|---------------|---------------|--------|-------------|--------------|
| **1. Повна інтеграція** | 🔴🔴🔴🔴🔴 | 2-4 тижні | ✅ | ✅ | ✅ | ✅ | ❌ Не варто |
| **2. Обгортка (subprocess)** | 🟡🟡🟡 | 4-8 годин | ❌ | ✅ | ⚠️ | ❌ | ⚠️ Можливо |
| **3. Додати ukrainian_tts** | 🟡🟡 | 2-4 години | ✅ | ✅ | ❌ | ❌ | ✅ Добре |
| **4. Запозичити логіку** | 🟢🟢 | 4-6 годин | ✅ | ✅ | ✅ | ✅ | ⭐⭐ НАЙКРАЩЕ |

---

## 🎯 Рекомендація

### **Варіант 4: Запозичити логіку синхронізації** ⭐⭐

**Чому:**

1. ✅ Зберігає вашу DI архітектуру
2. ✅ Використовує ukrainian_tts
3. ✅ Працює на Python 3.12
4. ✅ Мінімальні нові залежності
5. ✅ Повний контроль над кодом
6. ✅ Легко тестувати
7. ✅ Можна покращувати поступово

**Що робити:**

### Крок 1: Додати нові залежності (5 хв)

```bash
pip install faster-whisper librosa soundfile
```

### Крок 2: Створити новий метод `process_with_sync()` (2-3 години)

Додати в `VideoTranslationService` методи:
- `_recognize_with_timestamps()` - розпізнавання з таймінгами
- `_translate_segments()` - посегментний переклад
- `_synthesize_segments()` - посегментний синтез
- `_sync_segments()` - розтягування аудіо
- `_merge_segments()` - склеювання

### Крок 3: Додати CLI команду (30 хв)

```python
@app.command()
def youtube_translate_synced(url: str, ...):
    ...
```

### Крок 4: Тестування (1-2 години)

```bash
python src/main.py youtube-translate-synced "https://youtube.com/watch?v=..."
```

---

## 🚀 План впровадження (Варіант 4)

### Етап 1: Прототип (4-6 годин)

1. ✅ Додати faster-whisper
2. ✅ Реалізувати `_recognize_with_timestamps()`
3. ✅ Реалізувати `_translate_segments()`
4. ✅ Реалізувати `_synthesize_segments()`
5. ✅ Базове тестування

### Етап 2: Синхронізація (2-3 години)

1. ✅ Додати librosa
2. ✅ Реалізувати `_sync_segments()` (розтягування)
3. ✅ Реалізувати `_merge_segments()` (склеювання)
4. ✅ Тестування на короткому відео

### Етап 3: Оптимізація (2-4 години)

1. ✅ Інтеграція з кешуванням
2. ✅ Прогрес-бари (tqdm)
3. ✅ Обробка помилок
4. ✅ Тестування на довгих відео

### Етап 4: Документація (1 година)

1. ✅ Оновити README
2. ✅ Додати приклади
3. ✅ Написати тести

**Загальний час**: ~10-14 годин роботи

---

## ⚠️ Критичні моменти

### 1. Python версія

**pyvideotrans**: Строго Python 3.10  
**Ваш проект**: Python 3.12

**Рішення для Варіанту 3**:
```bash
# Створити окремий venv з Python 3.10
pyenv install 3.10.13
pyenv virtualenv 3.10.13 pyvideotrans-env
pyenv activate pyvideotrans-env
cd pyvideotrans
uv sync
```

**Рішення для Варіанту 4**:
Не потрібно! faster-whisper працює на Python 3.12

### 2. Залежності

**pyvideotrans**: 259 пакетів (~500 MB)  
**Варіант 4**: +3 пакети (~50 MB)

### 3. Архітектура

**pyvideotrans**: Монолітна, глобальний стан  
**Ваш проект**: DI, модульна

**Варіант 4 зберігає вашу архітектуру!**

---

## 📝 Висновок

### НЕ рекомендую:
- ❌ Варіант 1 (переписувати pyvideotrans) - занадто складно
- ⚠️ Варіант 2 (subprocess обгортка) - не зручно дебажити

### Рекомендую:
- ✅ **Варіант 4** (запозичити логіку) - найкраще співвідношення результат/зусилля
- ✅ Або Варіант 3 (додати ukrainian_tts) - якщо хочете всі фічі pyvideotrans

### Якщо обираєте Варіант 4:
Я можу допомогти реалізувати:
1. Методи синхронізації
2. Інтеграцію в ваш DI
3. CLI команди
4. Тести

**Готовий продовжити?** 🚀

---

**Автор**: AI Assistant  
**Проект**: c:\Users\pasec\PhpstormProjects\test  
**Дата**: 5 лютого 2026
