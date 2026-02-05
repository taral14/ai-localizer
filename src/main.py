from container import container
import typer
import os
import json
from pathlib import Path
from services.tts_book import TTSBookService
from services.book_translator import BookTranslator
from services.video_translation_service import VideoTranslationService
from services.youtube_downloader import YouTubeDownloader
from services.cache_service import CacheService
from services.whisperx_service import WhisperXService

app = typer.Typer()

@app.command()
def greet(name: str):
    print(f"Hello, {name}!")

@app.command(name="tts-book")
def tts_book(book_name: str, replace: bool = typer.Option(False, "--replace", "-r")):
    print(f"Processing book: {book_name} with replace={replace}")
    service: TTSBookService = container.tts_book_service()
    service.process(book_name, replace)
    print(f"Book {book_name} processed successfully.")

@app.command(name="translate-book")
def translate_book(book_name: str):
    service: BookTranslator = container.book_translator()
    service.process(book_name)

@app.command(name="translate-video")
def translate_video(
    video_name: str,
    source_lang: str = typer.Option("en", "--source", "-s", help="Мова оригіналу (en, ru, uk і т.д.)"),
    target_lang: str = typer.Option("uk", "--target", "-t", help="Цільова мова"),
    keep_original: bool = typer.Option(False, "--keep-original", "-k", help="Зберегти оригінальне аудіо як фон"),
    no_cache: bool = typer.Option(False, "--no-cache", help="Не використовувати кеш")
):
    """Переклад відео: розпізнавання -> переклад -> озвучення українською"""
    print(f"🎬 Переклад відео: {video_name}")
    print(f"   Мова оригіналу: {source_lang}")
    print(f"   Цільова мова: {target_lang}")
    if not no_cache:
        print(f"   💾 Кешування: увімкнено")
    
    service: VideoTranslationService = container.video_translator()
    service.use_cache = not no_cache
    service.cache = CacheService() if not no_cache else None
    
    output_path = service.process(
        video_name,
        source_lang=source_lang,
        target_lang=target_lang,
        keep_original_audio=keep_original
    )
    
    print(f"✅ Відео успішно перекладено!")
    print(f"📁 Результат: {output_path}")

@app.command(name="video-subtitles")
def video_subtitles(
    video_name: str,
    source_lang: str = typer.Option("en", "--source", "-s", help="Мова оригіналу"),
    target_lang: str = typer.Option("uk", "--target", "-t", help="Цільова мова")
):
    """Створення перекладених субтитрів для відео"""
    print(f"📝 Створення субтитрів для: {video_name}")
    
    service: VideoTranslationService = container.video_translator()
    video_path, subtitles = service.process_with_subtitles(
        video_name,
        source_lang=source_lang,
        target_lang=target_lang
    )
    
    print(f"✅ Субтитри створено!")
    print(f"📄 Текст: {subtitles[:200]}...")

@app.command(name="download-youtube")
def download_youtube(url: str):
    """Завантажити відео з YouTube"""
    print(f"📺 Завантаження з YouTube: {url}")
    
    downloader: YouTubeDownloader = container.youtube_downloader()
    output_dir = downloader.download(url)
    
    print(f"✅ Відео завантажено в: {output_dir}")
    print(f"   📹 video.mp4")
    print(f"   🎵 voice.m4a")
    print(f"   📝 sub.txt (якщо є)")

@app.command(name="youtube-translate")
def youtube_translate(
    url: str,
    source_lang: str = typer.Option("en", "--source", "-s", help="Мова оригіналу"),
    target_lang: str = typer.Option("uk", "--target", "-t", help="Цільова мова"),
    keep_original: bool = typer.Option(False, "--keep-original", "-k", help="Зберегти оригінальне аудіо"),
    no_cache: bool = typer.Option(False, "--no-cache", help="Не використовувати кеш")
):
    """Завантажити з YouTube і одразу перекласти"""
    print("=" * 60)
    print(f"🎬 YouTube → Переклад")
    print("=" * 60)
    if not no_cache:
        print(f"💾 Кешування: увімкнено\n")
    
    # Крок 1: Завантажити з YouTube
    print(f"📺 Крок 1/2: Завантаження з YouTube...")
    downloader: YouTubeDownloader = container.youtube_downloader()
    downloader.use_cache = not no_cache
    downloader.cache = CacheService() if not no_cache else None
    output_dir = downloader.download(url)
    
    # Знайти завантажене відео
    video_path = Path(output_dir) / "video.mp4"
    
    if not video_path.exists():
        print(f"❌ Помилка: Відео не знайдено в {output_dir}")
        return
    
    # Скопіювати в input для обробки
    input_dir = Path("./input")
    input_dir.mkdir(exist_ok=True)
    
    video_name = f"youtube_{Path(output_dir).name}.mp4"
    import shutil
    shutil.copy(str(video_path), str(input_dir / video_name))
    
    print(f"✅ Відео завантажено: {video_name}")
    
    # Крок 2: Перекласти
    print(f"\n🎙️  Крок 2/2: Переклад відео...")
    service: VideoTranslationService = container.video_translator()
    service.use_cache = not no_cache
    service.cache = CacheService() if not no_cache else None
    result = service.process(
        video_name,
        source_lang=source_lang,
        target_lang=target_lang,
        keep_original_audio=keep_original
    )
    
    print("\n" + "=" * 60)
    print(f"✅ Готово!")
    print("=" * 60)
    print(f"📁 Оригінал з YouTube: {output_dir}")
    print(f"📁 Перекладене відео: {result}")

@app.command(name="cache-info")
def cache_info():
    """Показати інформацію про кеш"""
    cache = CacheService()
    info = cache.get_cache_info()
    
    print("=" * 60)
    print("📊 Інформація про кеш")
    print("=" * 60)
    
    total_size = 0
    total_files = 0
    
    for cache_type, data in info.items():
        files = data['files']
        size_mb = data['size_mb']
        total_files += files
        total_size += size_mb
        
        print(f"\n📁 {cache_type.capitalize()}:")
        print(f"   Файлів: {files}")
        print(f"   Розмір: {size_mb:.2f} MB")
    
    print("\n" + "=" * 60)
    print(f"Всього файлів: {total_files}")
    print(f"Загальний розмір: {total_size:.2f} MB")
    print("=" * 60)

@app.command(name="cache-clear")
def cache_clear(
    cache_type: str = typer.Option(None, "--type", "-t", 
                                   help="Тип кешу: youtube, recognition, synthesis, translation")
):
    """Очистити кеш"""
    cache = CacheService()
    
    if cache_type and cache_type not in ["youtube", "recognition", "synthesis", "translation"]:
        print(f"❌ Невідомий тип кешу: {cache_type}")
        print("Доступні: youtube, recognition, synthesis, translation")
        return
    
    # Показуємо інформацію перед очищенням
    info = cache.get_cache_info()
    if cache_type:
        print(f"🗑️  Очищення кешу: {cache_type}")
        print(f"   Файлів: {info[cache_type]['files']}")
        print(f"   Розмір: {info[cache_type]['size_mb']:.2f} MB")
    else:
        total_files = sum(d['files'] for d in info.values())
        total_size = sum(d['size_mb'] for d in info.values())
        print(f"🗑️  Очищення всього кешу")
        print(f"   Файлів: {total_files}")
        print(f"   Розмір: {total_size:.2f} MB")
    
    # Підтвердження
    confirm = typer.confirm("Ви впевнені?")
    if not confirm:
        print("❌ Скасовано")
        return
    
    cache.clear_cache(cache_type)
    print("✅ Кеш очищено!")

@app.command(name="transcribe")
def transcribe_audio(
    audio_file: str,
    language: str = typer.Option(None, "--lang", "-l", help="Код мови (en, uk, ru). Автовизначення якщо не вказано"),
    output_format: str = typer.Option("json", "--format", "-f", help="Формат виводу: json, text, srt"),
    word_timestamps: bool = typer.Option(True, "--words", "-w", help="Включити word-level timestamps"),
    save_to: str = typer.Option(None, "--save", "-s", help="Зберегти результат у файл")
):
    """
    Транскрибувати аудіо через WhisperX з таймінгами
    
    Приклади:
        python src/main.py transcribe audio.mp3
        python src/main.py transcribe audio.mp3 --lang en --format srt
        python src/main.py transcribe audio.mp3 --save transcription.json
    """
    print(f"🎤 Транскрибування: {audio_file}")
    
    # Перевірити що файл існує
    if not Path(audio_file).exists():
        print(f"❌ Файл не знайдено: {audio_file}")
        return
    
    # Отримати сервіс з DI
    whisperx: WhisperXService = container.whisperx_service()
    
    # Транскрибувати
    segments = whisperx.transcribe(
        audio_file,
        language=language,
        return_word_timestamps=word_timestamps
    )
    
    # Форматувати вивід
    if output_format == "text":
        # Простий текст
        text = whisperx.get_full_text(segments)
        output = text
        print("\n" + "=" * 60)
        print(text)
        print("=" * 60)
    
    elif output_format == "srt":
        # SRT субтитри
        srt_lines = []
        for i, segment in enumerate(segments, 1):
            start = segment['start']
            end = segment['end']
            text = segment['text'].strip()
            
            # Форматувати час для SRT
            def format_timestamp(seconds):
                hours = int(seconds // 3600)
                minutes = int((seconds % 3600) // 60)
                secs = int(seconds % 60)
                millis = int((seconds % 1) * 1000)
                return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
            
            srt_lines.append(f"{i}")
            srt_lines.append(f"{format_timestamp(start)} --> {format_timestamp(end)}")
            srt_lines.append(text)
            srt_lines.append("")
        
        output = "\n".join(srt_lines)
        print("\n" + output)
    
    else:  # json
        # JSON з усіма деталями
        output = json.dumps(segments, indent=2, ensure_ascii=False)
        print("\n" + output)
    
    # Зберегти у файл якщо потрібно
    if save_to:
        save_path = Path(save_to)
        save_path.write_text(output, encoding='utf-8')
        print(f"\n✅ Збережено у: {save_to}")
    
    print(f"\n📊 Статистика:")
    print(f"   Сегментів: {len(segments)}")
    if segments:
        total_duration = segments[-1]['end'] - segments[0]['start']
        print(f"   Тривалість: {total_duration:.2f} сек")
        if word_timestamps and 'words' in segments[0]:
            total_words = sum(len(seg.get('words', [])) for seg in segments)
            print(f"   Слів: {total_words}")

@app.command(name="test-whisperx")
def test_whisperx():
    """
    Тест WhisperX сервісу (швидка перевірка)
    """
    print("🧪 Тестування WhisperX сервісу...")
    
    # Отримати сервіс
    whisperx: WhisperXService = container.whisperx_service()
    
    print(f"   Модель: {whisperx.model_name}")
    print(f"   Пристрій: {whisperx.device}")
    print(f"   Compute type: {whisperx.compute_type}")
    print(f"   Batch size: {whisperx.batch_size}")
    
    print("\n✅ WhisperX сервіс готовий до роботи!")
    print("\nДля транскрибування використовуйте:")
    print("   python src/main.py transcribe audio.mp3")

if __name__ == "__main__":
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "./google-credentials.json"
    app()
