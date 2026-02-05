"""
Приклад використання сервісу перекладу відео
"""
import os
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "./google-credentials.json"

from src.container import container
from src.services.video_translation_service import VideoTranslationService

def main():
    print("=" * 60)
    print("🎬 Приклад перекладу відео")
    print("=" * 60)
    
    # Отримуємо сервіс через DI контейнер
    service: VideoTranslationService = container.video_translator()
    
    # Приклад 1: Переклад англійського відео на українську
    print("\n📹 Приклад 1: Повний переклад відео")
    print("-" * 60)
    
    try:
        output = service.process(
            video_filename="example.mp4",  # Покладіть ваше відео в ./input/
            source_lang="en",              # Англійська
            target_lang="uk",              # Українська
            keep_original_audio=False      # Замінити аудіо повністю
        )
        print(f"✅ Успіх! Результат: {output}")
    except FileNotFoundError as e:
        print(f"⚠️ {e}")
        print("💡 Порада: Покладіть відео 'example.mp4' в папку './input/'")
    except Exception as e:
        print(f"❌ Помилка: {e}")
    
    # Приклад 2: Створення субтитрів
    print("\n📝 Приклад 2: Створення субтитрів")
    print("-" * 60)
    
    try:
        video_path, subtitles = service.process_with_subtitles(
            video_filename="example.mp4",
            source_lang="en",
            target_lang="uk"
        )
        print(f"✅ Субтитри створено!")
        print(f"📄 Перші 200 символів: {subtitles[:200]}...")
    except FileNotFoundError as e:
        print(f"⚠️ {e}")
    except Exception as e:
        print(f"❌ Помилка: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 Приклад завершено!")
    print("=" * 60)

if __name__ == "__main__":
    main()
