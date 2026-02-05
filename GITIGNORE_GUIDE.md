# 📝 Git Ignore Guide

## Що НЕ комітиться в Git

### 🔐 Секрети
- `google-credentials.json`
- `.env` файли
- `*.key`, `*.pem`

### 🎥 Медіа файли (великі!)
- Відео: `*.mp4`, `*.avi`, `*.mov`, etc.
- Аудіо: `*.mp3`, `*.wav`, `*.m4a`, etc.
- **Винятки**: Голоси у `voices/` зберігаються

### 🤖 ML моделі (дуже великі!)
- `*.pth`, `*.pt`, `*.onnx`, `*.safetensors`
- `models/` директорія
- **Винятки**: Критичні ONNX моделі можна розкоментувати

### 📦 Output/Input
- `output/` - всі перекладені відео/аудіо
- `input/` - великі медіа файли
- **Винятки**: Текстові файли (`*.txt`, `*.md`) зберігаються

### 🗂️ Кеш і тимчасові файли
- `.cache/` - кеш розпізнавання, перекладу, синтезу
- `temp_*.wav`, `*_dubbed.wav` - тимчасові аудіо
- `*.log` - логи

### 🐳 Docker
- `docker-compose.override.yml`
- `.docker/` директорія

### 💻 IDE
- `.vscode/`, `.idea/`
- `*.swp`, `*.swo`

### 📁 Сторонні проекти
- `pyvideotrans/` - завантажений проект для аналізу

---

## ✅ Що ЗБЕРІГАЄТЬСЯ в Git

### Код
- `src/**/*.py` - весь Python код
- `*.py` - скрипти

### Конфігурація
- `src/config.yml`
- `requirements.txt`
- `docker-compose.yml`

### Документація
- `*.md` - всі Markdown файли
- `README*` - інструкції

### Скрипти
- `*.sh`, `*.bat`, `*.ps1`

### Голоси (приклади)
- `voices/**/*.wav` - семпли голосів

### Структура
- `.gitkeep` - зберігає порожні директорії

---

## 🔍 Перевірити що буде закомічено

```bash
# Подивитися які файли будуть додані
git status

# Подивитися всі файли які git бачить
git ls-files

# Перевірити чи ігнориться файл
git check-ignore -v filename.mp4
```

---

## 🧹 Очистити вже закомічені файли

Якщо ви випадково закомітили великі файли:

```bash
# Видалити з git але залишити локально
git rm --cached output/*.mp4
git rm --cached .cache/ -r

# Закомітити видалення
git commit -m "Remove large files from git"
```

---

## 📊 Розмір репозиторію

### Без .gitignore (❌):
```
Repository: ~15-20 GB
- Output files: 10 GB
- Models: 5 GB
- Cache: 3 GB
- Code: 50 MB
```

### З .gitignore (✅):
```
Repository: ~50-100 MB
- Code: 30 MB
- Docs: 10 MB
- Voice samples: 10 MB
- Config: 1 MB
```

**Економія: 99.5%!** 🎉

---

## 💡 Поради

### 1. Перевірте перед комітом
```bash
git add .
git status  # Перевірте список файлів!
```

### 2. Якщо потрібно додати виняток
Відредагуйте `.gitignore`, додайте `!` перед шляхом:
```gitignore
# Ігнорувати всі mp3
*.mp3

# Але дозволити один конкретний
!voices/example.mp3
```

### 3. Git LFS для великих файлів
Якщо ПОТРІБНО зберігати великі файли (моделі):
```bash
git lfs install
git lfs track "*.onnx"
git add .gitattributes
```

---

## 🔗 Корисні команди

```bash
# Перевірити розмір репо
du -sh .git

# Знайти великі файли
find . -type f -size +100M

# Видалити всі ігноровані файли (ОБЕРЕЖНО!)
git clean -Xdf

# Оновити .gitignore і застосувати
git rm -r --cached .
git add .
git commit -m "Update .gitignore"
```

---

## 🎯 Чеклист перед комітом

- [ ] Немає `google-credentials.json`
- [ ] Немає `.env` файлів
- [ ] Немає `*.mp4`, `*.mp3` у output/
- [ ] Немає `*.pth`, `*.onnx` моделей
- [ ] Немає `__pycache__/` директорій
- [ ] Немає `.cache/` директорії
- [ ] `git status` показує тільки код/конфіги

**Якщо все ✅ - можна комітити!**

---

**Автор**: AI Assistant  
**Дата**: 5 лютого 2026
