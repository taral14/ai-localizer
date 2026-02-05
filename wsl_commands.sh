#!/bin/bash
# Корисні команди для роботи з перекладом відео в WSL

# Активація середовища
alias vt-activate='source venv/bin/activate'

# Швидкий переклад
vt-translate() {
    source venv/bin/activate
    python src/main.py translate-video "$@"
}

# Швидкі субтитри
vt-subtitles() {
    source venv/bin/activate
    python src/main.py video-subtitles "$@"
}

# Перевірка статусу
vt-check() {
    source venv/bin/activate
    python check_setup.py
}

# Відкрити output в Explorer
vt-open() {
    explorer.exe ./output
}

# Очистити тимчасові файли
vt-clean() {
    rm -f output/*_temp.wav
    rm -f output/temp_chunk_*.wav
    echo "✅ Тимчасові файли видалено"
}

# Переглянути останні результати
vt-list() {
    ls -lht output/*.mp4 | head -10
}

# Копіювати відео з Windows
vt-import() {
    if [ -z "$1" ]; then
        echo "Використання: vt-import /mnt/c/path/to/video.mp4"
        return 1
    fi
    cp "$1" ./input/
    echo "✅ Відео скопійовано в ./input/"
}

# Пакетна обробка всіх відео в input/
vt-batch() {
    SOURCE_LANG=${1:-en}
    TARGET_LANG=${2:-uk}
    
    source venv/bin/activate
    
    echo "🎬 Пакетна обробка відео"
    echo "   Мова: $SOURCE_LANG → $TARGET_LANG"
    echo ""
    
    for video in input/*.mp4; do
        if [ -f "$video" ]; then
            filename=$(basename "$video")
            echo "▶️  Обробка: $filename"
            python src/main.py translate-video "$filename" -s "$SOURCE_LANG" -t "$TARGET_LANG"
            echo ""
        fi
    done
    
    echo "✅ Пакетна обробка завершена!"
}

# Показати допомогу
vt-help() {
    cat << 'EOF'
🎬 Команди для перекладу відео

Базові команди:
  vt-activate              Активувати віртуальне середовище
  vt-translate video.mp4   Перекласти відео
  vt-subtitles video.mp4   Створити субтитри
  vt-check                 Перевірити налаштування

Допоміжні команди:
  vt-open                  Відкрити папку output
  vt-clean                 Очистити тимчасові файли
  vt-list                  Показати останні результати
  vt-import path/video.mp4 Копіювати відео з Windows
  vt-batch [src] [tgt]     Обробити всі відео (за замовч: en→uk)
  vt-help                  Ця довідка

Приклади:
  vt-translate lecture.mp4 -s en -t uk
  vt-translate video.mp4 -s ru -t uk --keep-original
  vt-subtitles movie.mp4 --subtitles
  vt-batch en uk
  vt-import /mnt/c/Users/user/Videos/video.mp4

Для повної документації: cat WSL_README.md
EOF
}

echo "✅ Команди завантажено! Введіть 'vt-help' для довідки"
