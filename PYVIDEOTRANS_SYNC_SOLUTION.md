# 🎯 Точне рішення синхронізації в pyvideotrans

**Дата**: 5 лютого 2026  
**Файл**: `videotrans/task/_rate.py` (864 рядки)

---

## ❓ Проблема: Як синхронізувати переклад з відео?

**Приклад:**
- Оригінал (англ): "Hello" - 2 секунди
- Переклад (укр): "Доброго дня" - 3 секунди ❌

**Проблема:** Губи не співпадають, час не співпадає!

---

## ✅ Рішення pyvideotrans: 3 стратегії

### **Стратегія 1: Тільки прискорення аудіо** (`voice_autorate`)

```python
# Файл: _rate.py, рядки 142-158
def _change_speed_rubberband(input_path, target_duration):
    """
    Використовує Rubber Band для прискорення аудіо БЕЗ ЗМІНИ ТОНУ!
    """
    y, sr = sf.read(input_path)  # Читаємо аудіо
    current_duration = int((len(y) / sr) * 1000)
    
    # Розраховуємо коефіцієнт прискорення
    time_stretch_rate = current_duration / target_duration
    
    # ПРИСКОРЮЄМО через pyrubberband
    y_stretched = pyrb.time_stretch(y, sr, time_stretch_rate)
    
    # Зберігаємо
    sf.write(input_path, y_stretched, sr)
```

**Приклад:**
- Оригінальна довжина субтитру: **2000 ms**
- Переклад довжина: **3000 ms**
- Коефіцієнт: 3000 / 2000 = **1.5x прискорення**
- Результат: Аудіо стискається до 2000 ms

**Обмеження:** 
- Максимум **1.3x** прискорення (інакше звучить неприродньо)
- Якщо треба більше → використовують Стратегію 3

---

### **Стратегія 2: Тільки сповільнення відео** (`video_autorate`)

```python
# Файл: _rate.py, рядки 88-141
def _cut_video_get_duration(i, task, novoice_mp4_original, preset, crf):
    """
    Вирізає фрагмент відео і СПОВІЛЬНЮЄ його через setpts
    """
    duration = task['end'] - task['start']
    
    cmd = ['-y', '-i', novoice_mp4_original,
           '-ss', task['start'],   # Початок фрагменту
           '-t', duration,          # Тривалість
           '-an',                   # Без аудіо
           '-c:v', 'libx264']
    
    # Якщо потрібно сповільнення (pts > 1)
    if task['pts'] > 1:
        # setpts=2*PTS означає сповільнення в 2 рази
        cmd.extend([
            '-vf', f'setpts={task["pts"]}*PTS',
            '-fps_mode', 'vfr'  # Variable frame rate
        ])
```

**Приклад:**
- Оригінальна довжина субтитру: **2000 ms**
- Переклад довжина: **3000 ms**
- PTS коефіцієнт: 3000 / 2000 = **1.5** (відео сповільнюється)
- Результат: Відео розтягується до 3000 ms

**Обмеження:**
- Максимум **10x** сповільнення (інакше відео стає незручним)

---

### **Стратегія 3: Прискорення аудіо + Сповільнення відео** (найкраще!)

```python
# Файл: _rate.py, рядки 510-545
def _calculate_adjustments_allrate(self):
    """
    Якщо переклад ДОВШИЙ за оригінал, ділимо проблему НАВПІЛ:
    - Аудіо прискорюємо на over_time/2
    - Відео сповільнюємо на over_time/2
    """
    for i, it in enumerate(self.queue_tts):
        dubb_duration = it['dubb_time']      # Час перекладу
        source_duration = it['source_duration']  # Час оригіналу
        
        if dubb_duration <= source_duration:
            # Переклад коротший - OK, нічого не робимо
            continue
        else:
            # Переклад довший!
            over_time = dubb_duration - source_duration
            video_extension = over_time / 2  # Ділимо навпіл!
            
            target_duration = int(source_duration + video_extension)
            pts = target_duration / source_duration
            
            # ВІДЕО: сповільнюємо
            self.video_for_clips.append({
                "start": it['start_time_source'],
                "end": it['start_time_source'] + source_duration,
                "target_time": target_duration,
                "pts": min(pts, 20)  # Максимум 20x
            })
            
            # АУДІО: прискорюємо
            self.audio_data.append({
                "filename": it['filename'],
                "dubb_time": it['dubb_time'],
                "target_time": target_duration
            })
```

**Приклад (найкращий випадок):**
- Оригінал: **2000 ms**
- Переклад: **3000 ms**
- Різниця: **1000 ms**

**Рішення:**
- Відео розтягуємо на **500 ms** (2000 → 2500 ms, PTS=1.25x)
- Аудіо стискаємо на **500 ms** (3000 → 2500 ms, rate=1.2x)
- **Результат: 2500 ms** (обидва співпадають!)

---

## 🔧 Технічні деталі

### 1️⃣ **Бібліотеки для прискорення аудіо**

```python
# Основна: pyrubberband (найкраща якість)
import pyrubberband as pyrb
y_stretched = pyrb.time_stretch(y, sr, time_stretch_rate)

# Резервна: FFmpeg atempo (якщо pyrubberband не встановлено)
cmd = ['-i', 'input.wav', '-filter:a', f'atempo={rate}', 'output.wav']
```

**Чому pyrubberband?**
- ✅ Не змінює тон голосу (pitch)
- ✅ Висока якість
- ✅ Може прискорювати/сповільнювати без артефактів

---

### 2️⃣ **Сповільнення відео через FFmpeg**

```bash
ffmpeg -i input.mp4 \
  -vf "setpts=1.5*PTS" \  # 1.5x сповільнення
  -fps_mode vfr \         # Variable frame rate
  output.mp4
```

**Як працює `setpts`:**
- `setpts=1.0*PTS` → нормальна швидкість
- `setpts=2.0*PTS` → 2x сповільнення (кожен кадр повторюється 2 рази)
- `setpts=0.5*PTS` → 2x прискорення

---

### 3️⃣ **Алгоритм обробки (крок за кроком)**

```python
# Файл: _rate.py, метод run()

def run(self):
    # Крок 1: Підготовка даних
    self._prepare_data()
    #   - Завантажує всі субтитри
    #   - Перевіряє тривалість кожного аудіо
    #   - Розраховує оригінальну тривалість субтитрів
    
    # Крок 2: Розрахунок коригувань
    self._calculate_adjustments()
    #   - Для кожного субтитру порівнює:
    #     * dubb_time (тривалість перекладу)
    #     * source_duration (оригінальна тривалість)
    #   - Якщо dubb_time > source_duration:
    #     * Розраховує pts для відео
    #     * Розраховує rate для аудіо
    
    # Крок 3: Виконання прискорення аудіо
    if self.audio_data:
        self._execute_audio_speedup_rubberband()
        #   - Для кожного аудіофайлу:
        #     * Читає через soundfile
        #     * Прискорює через pyrubberband
        #     * Зберігає назад
    
    # Крок 4: Склеювання аудіо
    self._concat_audio()
    #   - З'єднує всі аудіофрагменти
    #   - Додає тишу між субтитрами (якщо потрібно)
    
    # Крок 5: Виконання сповільнення відео
    if self.video_for_clips:
        self._video_speeddown()
        #   - Вирізає фрагменти відео
        #   - Сповільнює через setpts
        #   - З'єднує всі фрагменти
```

---

## 📊 Конкретний приклад (реальні дані)

### Вхідні дані:

```json
{
  "subtitles": [
    {
      "line": 1,
      "start_time": 0,
      "end_time": 2000,
      "text": "Hello",
      "filename": "dubb-0.wav",
      "dubb_time": 3000  // Переклад довший!
    },
    {
      "line": 2,
      "start_time": 2000,
      "end_time": 5000,
      "text": "How are you?",
      "filename": "dubb-1.wav",
      "dubb_time": 2500  // Переклад коротший - OK
    }
  ]
}
```

### Обробка (Стратегія 3):

**Субтитр 1:**
- Оригінал: 2000 ms
- Переклад: 3000 ms
- Різниця: +1000 ms ❌

**Рішення:**
```python
over_time = 3000 - 2000 = 1000
video_extension = 1000 / 2 = 500

# Аудіо стискаємо:
target_duration = 2000 + 500 = 2500 ms
audio_rate = 3000 / 2500 = 1.2x прискорення

# Відео розтягуємо:
video_pts = 2500 / 2000 = 1.25x сповільнення
```

**Субтитр 2:**
- Оригінал: 3000 ms
- Переклад: 2500 ms
- Різниця: -500 ms ✅ (коротший - OK, нічого не робимо)

---

## 🎬 Результат

### Було:
```
[Video]  ===Hello=== ===How are you?===
[Audio]  ====Привіт==== ==Як справи?==
         ^^ НЕ СПІВПАДАЄ ^^
```

### Стало:
```
[Video]  ====Hello==== ===How are you?===  (Hello розтягнуто)
[Audio]  ====Привіт=== ==Як справи?==     (Привіт стиснуто)
         ^^^ СПІВПАДАЄ ^^^
```

---

## 📦 Залежності

```bash
# Для прискорення аудіо (найкраща якість)
pip install pyrubberband
pip install soundfile

# Системна бібліотека
# Windows: https://breakfastquay.com/files/releases/rubberband-4.0.0-gpl-executable-windows.zip
# macOS: brew install rubberband
# Linux: sudo apt install rubberband-cli libsndfile1-dev
```

---

## 🔑 Ключові параметри

```python
# Файл: _rate.py, рядки 198-201

# Максимальне прискорення аудіо (за замовчуванням 100x, але рекомендується 1.3-1.5x)
self.max_audio_speed_rate = 100  

# Максимальне сповільнення відео (за замовчуванням 10x)
self.max_video_pts_rate = 10

# Оптимальний діапазон для прискорення без видимих артефактів
self.BESTER_AUDIO_RATE = 1.25  # рядок 164
```

---

## 🎯 Чому це працює добре?

1. ✅ **pyrubberband** зберігає тон голосу (не стає пискливим)
2. ✅ **setpts** сповільнює відео плавно (variable frame rate)
3. ✅ **Діле навпіл** - ані відео, ані аудіо не змінюються занадто сильно
4. ✅ **Обробка по сегментах** - кожен субтитр обробляється окремо

---

## 🚀 Як це інтегрувати у ваш проект?

### Мінімальна реалізація:

```python
# src/services/video_sync_service.py
import soundfile as sf
import pyrubberband as pyrb
from pydub import AudioSegment

class VideoSyncService:
    """Синхронізація аудіо з відео (на основі pyvideotrans)"""
    
    def sync_audio_segment(
        self,
        audio_file: str,
        original_duration: int,  # ms
        max_rate: float = 1.3
    ) -> str:
        """
        Прискорює аудіо до потрібної тривалості
        
        Args:
            audio_file: Шлях до аудіофайлу
            original_duration: Оригінальна тривалість субтитру (ms)
            max_rate: Максимальне прискорення (1.3 = 30%)
        
        Returns:
            Шлях до обробленого файлу
        """
        # Читаємо аудіо
        y, sr = sf.read(audio_file)
        current_duration = int((len(y) / sr) * 1000)
        
        # Якщо аудіо коротше - OK
        if current_duration <= original_duration:
            return audio_file
        
        # Розраховуємо коефіцієнт
        rate = current_duration / original_duration
        
        # Якщо занадто швидко - обмежуємо
        if rate > max_rate:
            target_duration = int(current_duration / max_rate)
        else:
            target_duration = original_duration
        
        # Прискорюємо
        time_stretch_rate = current_duration / target_duration
        y_stretched = pyrb.time_stretch(y, sr, time_stretch_rate)
        
        # Зберігаємо
        sf.write(audio_file, y_stretched, sr)
        
        return audio_file
    
    def slow_video_segment(
        self,
        video_file: str,
        start_ms: int,
        end_ms: int,
        pts: float
    ) -> str:
        """
        Вирізає і сповільнює фрагмент відео
        
        Args:
            video_file: Шлях до відео
            start_ms: Початок (ms)
            end_ms: Кінець (ms)
            pts: Коефіцієнт сповільнення (1.5 = 50% повільніше)
        
        Returns:
            Шлях до обробленого фрагменту
        """
        import subprocess
        from pathlib import Path
        
        output = f"segment_{start_ms}_{end_ms}.mp4"
        duration_s = (end_ms - start_ms) / 1000.0
        start_s = start_ms / 1000.0
        
        cmd = [
            'ffmpeg', '-y',
            '-i', video_file,
            '-ss', str(start_s),
            '-t', str(duration_s),
            '-an',  # Без аудіо
            '-vf', f'setpts={pts}*PTS',
            '-fps_mode', 'vfr',
            output
        ]
        
        subprocess.run(cmd, check=True)
        return output
```

---

## 📝 Висновок

**pyvideotrans вирішує проблему синхронізації через:**

1. **pyrubberband** - прискорення аудіо БЕЗ зміни тону
2. **FFmpeg setpts** - сповільнення відео через variable frame rate
3. **Гібридна стратегія** - ділить різницю навпіл між аудіо і відео
4. **Посегментна обробка** - кожен субтитр обробляється окремо

**Ключові файли:**
- `videotrans/task/_rate.py` (864 рядки) - основна логіка
- `videotrans/task/trans_create.py` - інтеграція в pipeline

**Мінімальні залежності для вашого проекту:**
```bash
pip install pyrubberband soundfile
# + системна бібліотека rubberband
```

---

**Автор аналізу**: AI Assistant  
**Дата**: 5 лютого 2026  
**Джерело**: pyvideotrans/videotrans/task/_rate.py
