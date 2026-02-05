#!/bin/bash
# Скрипт для швидкого запуску перекладу відео в WSL

# Кольори
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Перевірка аргументів
if [ $# -eq 0 ]; then
    echo -e "${RED}❌ Помилка:${NC} Вкажіть назву відео файлу"
    echo ""
    echo "Використання:"
    echo "  ./run_video_translation.sh video.mp4 [опції]"
    echo ""
    echo "Приклади:"
    echo "  ./run_video_translation.sh video.mp4"
    echo "  ./run_video_translation.sh video.mp4 -s en -t uk"
    echo "  ./run_video_translation.sh video.mp4 --source ru --target uk --keep-original"
    echo ""
    echo "Опції:"
    echo "  -s, --source LANG      Мова оригіналу (за замовчуванням: en)"
    echo "  -t, --target LANG      Цільова мова (за замовчуванням: uk)"
    echo "  -k, --keep-original    Зберегти оригінальне аудіо"
    echo "  --subtitles            Створити тільки субтитри"
    exit 1
fi

VIDEO_FILE="$1"
shift  # Видаляємо перший аргумент, залишаємо опції

# Перевірка віртуального середовища
if [ ! -d "venv" ]; then
    echo -e "${RED}❌ Помилка:${NC} Віртуальне середовище не знайдено"
    echo "Запустіть спочатку: ./setup_wsl.sh"
    exit 1
fi

# Активація віртуального середовища
echo -e "${BLUE}🔄 Активація віртуального середовища...${NC}"
source venv/bin/activate

# Перевірка наявності файлу
if [ ! -f "input/$VIDEO_FILE" ]; then
    echo -e "${YELLOW}⚠️  Попередження:${NC} Файл input/$VIDEO_FILE не знайдено"
    echo "   Переконайтеся що відео знаходиться в папці ./input/"
fi

# Перевірка режиму роботи
SUBTITLES_ONLY=false
for arg in "$@"; do
    if [ "$arg" == "--subtitles" ]; then
        SUBTITLES_ONLY=true
        break
    fi
done

# Запуск відповідної команди
echo ""
echo "=================================================="
echo -e "${GREEN}🎬 Запуск перекладу відео${NC}"
echo "=================================================="
echo ""

if [ "$SUBTITLES_ONLY" = true ]; then
    # Видаляємо --subtitles з аргументів
    ARGS=()
    for arg in "$@"; do
        if [ "$arg" != "--subtitles" ]; then
            ARGS+=("$arg")
        fi
    done
    
    echo -e "${BLUE}📝 Режим: Створення субтитрів${NC}"
    python src/main.py video-subtitles "$VIDEO_FILE" "${ARGS[@]}"
else
    echo -e "${BLUE}🎙️  Режим: Повний переклад з озвученням${NC}"
    python src/main.py translate-video "$VIDEO_FILE" "$@"
fi

EXIT_CODE=$?

echo ""
if [ $EXIT_CODE -eq 0 ]; then
    echo "=================================================="
    echo -e "${GREEN}✅ Успіх!${NC}"
    echo "=================================================="
    echo ""
    echo "📁 Результати збережено в ./output/"
else
    echo "=================================================="
    echo -e "${RED}❌ Помилка під час обробки${NC}"
    echo "=================================================="
fi

exit $EXIT_CODE
