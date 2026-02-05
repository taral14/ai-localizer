"""
Скрипт для перевірки правильності налаштування перекладу відео
"""
import sys

def check_imports():
    """Перевірка наявності всіх необхідних бібліотек"""
    print("🔍 Перевірка імпортів...")
    
    required_packages = [
        ("moviepy", "moviepy.editor"),
        ("pydub", "pydub"),
        ("speech_recognition", "speech_recognition"),
        ("google.cloud.translate", "google.cloud.translate_v3"),
        ("torch", "torch"),
        ("soundfile", "soundfile"),
        ("yt-dlp", "yt_dlp"),
    ]
    
    missing = []
    for name, import_path in required_packages:
        try:
            __import__(import_path)
            print(f"  ✅ {name}")
        except ImportError:
            print(f"  ❌ {name} - не встановлено")
            missing.append(name)
    
    if missing:
        print(f"\n⚠️ Відсутні пакети: {', '.join(missing)}")
        print("📦 Встановіть їх командою: pip install -r requirements.txt")
        return False
    
    print("\n✅ Всі необхідні пакети встановлено!")
    return True

def check_ffmpeg():
    """Перевірка наявності FFmpeg"""
    print("\n🔍 Перевірка FFmpeg...")
    
    import shutil
    if shutil.which("ffmpeg"):
        print("  ✅ FFmpeg знайдено в системі")
        return True
    else:
        print("  ❌ FFmpeg не знайдено")
        print("  💡 Завантажте з https://ffmpeg.org/download.html")
        print("  💡 Або покладіть ffmpeg.exe в корінь проекту")
        return False

def check_directories():
    """Перевірка наявності необхідних директорій"""
    print("\n🔍 Перевірка директорій...")
    
    import pathlib
    dirs = ["./input", "./output", "./voices"]
    
    for dir_path in dirs:
        p = pathlib.Path(dir_path)
        if p.exists():
            print(f"  ✅ {dir_path}")
        else:
            print(f"  ⚠️ {dir_path} - не існує, створюємо...")
            p.mkdir(parents=True, exist_ok=True)
            print(f"  ✅ {dir_path} створено")
    
    return True

def check_config():
    """Перевірка конфігураційних файлів"""
    print("\n🔍 Перевірка конфігурації...")
    
    import pathlib
    config_file = pathlib.Path("./src/config.yml")
    
    if config_file.exists():
        print(f"  ✅ config.yml знайдено")
        
        # Перевірка Google credentials
        creds = pathlib.Path("./google-credentials.json")
        if creds.exists():
            print(f"  ✅ google-credentials.json знайдено")
        else:
            print(f"  ⚠️ google-credentials.json не знайдено")
            print(f"  💡 Потрібно для Google Translation API")
        
        return True
    else:
        print(f"  ❌ config.yml не знайдено")
        return False

def check_services():
    """Перевірка можливості імпорту сервісів"""
    print("\n🔍 Перевірка сервісів...")
    
    try:
        from src.services.video_translation_service import VideoTranslationService
        print("  ✅ VideoTranslationService")
        
        from src.services.google_translator import GoogleTranslator
        print("  ✅ GoogleTranslator")
        
        from src.services.ukrainian_tts import UkrainianTTS
        print("  ✅ UkrainianTTS")
        
        from src.container import container
        print("  ✅ DI Container")
        
        return True
    except Exception as e:
        print(f"  ❌ Помилка імпорту: {e}")
        return False

def main():
    print("=" * 60)
    print("🎬 Перевірка налаштування перекладу відео")
    print("=" * 60)
    
    results = []
    results.append(("Імпорти", check_imports()))
    results.append(("FFmpeg", check_ffmpeg()))
    results.append(("Директорії", check_directories()))
    results.append(("Конфігурація", check_config()))
    results.append(("Сервіси", check_services()))
    
    print("\n" + "=" * 60)
    print("📊 Підсумок перевірки:")
    print("=" * 60)
    
    all_ok = True
    for name, result in results:
        status = "✅" if result else "❌"
        print(f"  {status} {name}")
        all_ok = all_ok and result
    
    print("=" * 60)
    
    if all_ok:
        print("🎉 Все готово до використання!")
        print("\n📖 Приклади використання:")
        print("  1. python src/main.py translate-video example.mp4 -s en -t uk")
        print("  2. python src/main.py video-subtitles example.mp4 -s en -t uk")
        print("  3. python example_video_translation.py")
        print("\n📚 Детальна документація: VIDEO_TRANSLATION_README.md")
    else:
        print("⚠️ Деякі компоненти відсутні. Виправте помилки вище.")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
