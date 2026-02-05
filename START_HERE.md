# 🎬 ПОЧНІТЬ ТУТD

## Ласкаво просимо до Video Translation Project!

Цей проект дозволяє **перекладати відео** з однієї мови на іншу з автоматичним озвученням українською.

---

## ⚡ Швидкий старт (WSL)

### Крок 1: Налаштування (5 хвилин)

```bash
# Зробіть скрипт виконуваним та запустіть
chmod +x setup_wsl.sh
./setup_wsl.sh
```

Цей скрипт автоматично:
- ✅ Перевірить Python, FFmpeg
- ✅ Створить віртуальне середовище
- ✅ Встановить всі залежності
- ✅ Створить необхідні папки

### Крок 2: Покладіть відео

```bash
# Скопіюйте відео з Windows
cp /mnt/c/Users/ВашІм'я/Videos/video.mp4 ./input/
```

### Крок 3: Перекладіть!

```bash
# Запустіть переклад (англійська → українська)
./run_video_translation.sh video.mp4
```

**Готово!** Результат буде в папці `./output/`

---

## 📖 Що далі?

### Відкрийте результат

```bash
# Відкрити папку output у Windows Explorer
explorer.exe ./output
```

### Спробуйте інші режими

```bash
# Тільки субтитри (швидше)
./run_video_translation.sh video.mp4 --subtitles

# Переклад з російської
./run_video_translation.sh video.mp4 -s ru -t uk

# Зберегти оригінальне аудіо як фон
./run_video_translation.sh video.mp4 --keep-original
```

### Пакетна обробка

```bash
# Обробити ВСІ відео в папці input/
source wsl_commands.sh
vt-batch en uk
```

---

## 📚 Документація

| Файл | Коли читати |
|------|-------------|
| **CHEATSHEET.md** | ⭐ Швидка довідка команд (почніть звідси!) |
| **WSL_README.md** | Повна документація для WSL |
| **VIDEO_TRANSLATION_README.md** | Детальна інформація про переклад відео |
| **QUICK_START.md** | Альтернативний швидкий старт |
| **README.md** | Загальний огляд проекту |

**Рекомендуємо:** Відкрийте `CHEATSHEET.md` для швидкого доступу до команд!

```bash
cat CHEATSHEET.md
```

---

## 🛠️ Корисні команди

### Завантажити швидкі команди

```bash
# Завантажити в поточній сесії
source wsl_commands.sh

# Додати в .bashrc (автоматично при кожному запуску WSL)
echo "source ~/PhpstormProjects/test/wsl_commands.sh" >> ~/.bashrc
```

### Після завантаження wsl_commands.sh:

```bash
vt-help          # Показати всі доступні команди
vt-translate     # Швидкий переклад
vt-check         # Перевірити налаштування
vt-open          # Відкрити results
vt-batch         # Пакетна обробка
```

---

## 🎯 Приклади

### Приклад 1: Англійська лекція → Українська

```bash
# 1. Копіюємо відео
cp /mnt/c/Users/user/Downloads/lecture.mp4 ./input/

# 2. Перекладаємо
./run_video_translation.sh lecture.mp4 -s en -t uk

# 3. Відкриваємо результат
explorer.exe ./output/lecture_translated.mp4
```

### Приклад 2: Російське відео → Українська

```bash
./run_video_translation.sh russian_video.mp4 -s ru -t uk
```

### Приклад 3: Тільки субтитри

```bash
./run_video_translation.sh movie.mp4 --subtitles -s en -t uk
```

### Приклад 4: Обробка кількох відео

```bash
# Копіюємо всі відео
cp /mnt/c/Users/user/Videos/*.mp4 ./input/

# Завантажуємо команди
source wsl_commands.sh

# Запускаємо пакетну обробку
vt-batch en uk
```

---

## 🔍 Перевірка роботи

```bash
# Перевірити що все налаштовано правильно
python check_setup.py

# Або через команду (якщо завантажено wsl_commands.sh)
vt-check
```

Ви повинні побачити ✅ для всіх компонентів.

---

## ⚙️ Конфігурація

### Google Cloud (обов'язково!)

Для роботи потрібен файл `google-credentials.json`:

1. Створіть проект в [Google Cloud Console](https://console.cloud.google.com/)
2. Увімкніть APIs:
   - Cloud Translation API
   - Speech-to-Text API
3. Створіть Service Account та завантажте JSON ключ
4. Покладіть файл як `./google-credentials.json`

### Налаштування голосу TTS

За замовчуванням використовується голос з `./voices/Марина Панас.wav`

Ви можете змінити це в `src/config.yml`:

```yaml
ukrainian_tts:
  prompt_audio: "./voices/ВашГолос.wav"
```

---

## 🚨 Вирішення проблем

### "Permission denied: setup_wsl.sh"

```bash
chmod +x setup_wsl.sh run_video_translation.sh
```

### "ffmpeg not found"

```bash
sudo apt update
sudo apt install ffmpeg libsndfile1-dev
```

### "No module named 'moviepy'"

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### "File not found: input/video.mp4"

Переконайтеся що відео знаходиться в папці `./input/`:

```bash
ls -la input/
```

### Повільна робота

WSL працює швидше з файлами в Linux filesystem. Перемістіть проект:

```bash
cd ~
cp -r /mnt/c/Users/pasec/PhpstormProjects/test ./video-translator
cd video-translator
```

---

## 💡 Поради для початківців

1. **Починайте з коротких відео** (1-2 хвилини) для тесту
2. **Використовуйте `--subtitles`** якщо потрібен тільки текст
3. **Перевіряйте `check_setup.py`** якщо щось не працює
4. **Завантажте `wsl_commands.sh`** для зручності
5. **Читайте `CHEATSHEET.md`** - там все найголовніше

---

## 📞 Підтримка

Якщо щось не працює:

1. Запустіть діагностику:
   ```bash
   python check_setup.py
   ```

2. Перевірте логи помилок

3. Прочитайте відповідний розділ документації:
   - `WSL_README.md` - для питань про WSL
   - `VIDEO_TRANSLATION_README.md` - для питань про переклад
   - `CHEATSHEET.md` - швидка довідка

---

## 🎉 Готово!

Тепер ви готові перекладати відео!

**Перший запуск:**

```bash
./run_video_translation.sh video.mp4
```

**Наступні кроки:**
- Прочитайте `CHEATSHEET.md` для швидкого доступу до команд
- Налаштуйте `wsl_commands.sh` для зручності
- Експериментуйте з різними режимами!

---

**Щасливого перекладу! 🎬🇺🇦**
