#!/bin/bash
# Скрипт для налаштування проекту в WSL

echo "=================================================="
echo "🐧 Налаштування проекту в WSL"
echo "=================================================="

# Кольори для виводу
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Крок 1: Перевірка Python
echo -e "\n${YELLOW}[1/5]${NC} Перевірка Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✓${NC} Python знайдено: $PYTHON_VERSION"
else
    echo -e "${RED}✗${NC} Python не знайдено"
    echo "Встановіть Python: sudo apt update && sudo apt install python3 python3-pip python3-venv"
    exit 1
fi

# Крок 2: Перевірка FFmpeg
echo -e "\n${YELLOW}[2/5]${NC} Перевірка FFmpeg..."
if command -v ffmpeg &> /dev/null; then
    FFMPEG_VERSION=$(ffmpeg -version | head -n 1)
    echo -e "${GREEN}✓${NC} FFmpeg знайдено"
else
    echo -e "${RED}✗${NC} FFmpeg не знайдено"
    echo -e "${YELLOW}?${NC} Встановити FFmpeg зараз? (y/n)"
    read -r response
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        sudo apt update
        sudo apt install -y ffmpeg libsndfile1-dev
        echo -e "${GREEN}✓${NC} FFmpeg встановлено"
    else
        echo -e "${YELLOW}!${NC} FFmpeg потрібен для роботи з відео"
        echo "Встановіть пізніше: sudo apt install ffmpeg libsndfile1-dev"
    fi
fi

# Крок 3: Створення віртуального середовища
echo -e "\n${YELLOW}[3/5]${NC} Налаштування віртуального середовища..."
if [ ! -d "venv" ]; then
    echo "Створюємо venv..."
    python3 -m venv venv
    echo -e "${GREEN}✓${NC} Віртуальне середовище створено"
else
    echo -e "${GREEN}✓${NC} Віртуальне середовище вже існує"
fi

# Крок 4: Активація та встановлення залежностей
echo -e "\n${YELLOW}[4/5]${NC} Встановлення залежностей..."
source venv/bin/activate

# Оновлюємо pip
pip install --upgrade pip

# Встановлюємо залежності
if [ -f "requirements.txt" ]; then
    echo "Встановлюємо пакети з requirements.txt..."
    pip install -r requirements.txt
    echo -e "${GREEN}✓${NC} Залежності встановлено"
else
    echo -e "${RED}✗${NC} requirements.txt не знайдено"
    exit 1
fi

# Крок 5: Створення необхідних директорій
echo -e "\n${YELLOW}[5/5]${NC} Створення директорій..."
mkdir -p input output voices
echo -e "${GREEN}✓${NC} Директорії створено"

# Перевірка налаштувань
echo -e "\n${YELLOW}[Перевірка]${NC} Запускаємо check_setup.py..."
python check_setup.py

echo ""
echo "=================================================="
echo -e "${GREEN}🎉 Налаштування завершено!${NC}"
echo "=================================================="
echo ""
echo "📝 Для роботи з проектом:"
echo "   1. Активуйте середовище: source venv/bin/activate"
echo "   2. Запустіть команду: python src/main.py translate-video video.mp4"
echo ""
echo "💡 Або використовуйте готові скрипти:"
echo "   ./run_video_translation.sh video.mp4"
echo ""
