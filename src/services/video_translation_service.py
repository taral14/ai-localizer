import os
import pathlib
from typing import Optional
import speech_recognition as sr
from moviepy import VideoFileClip, AudioFileClip
from pydub import AudioSegment
from tqdm import tqdm
from services.google_translator import GoogleTranslator
from services.ukrainian_tts import UkrainianTTS
from services.cache_service import CacheService


class VideoTranslationService:
    """Сервіс для перекладу відео: розпізнавання -> переклад -> озвучення"""
    
    def __init__(
        self,
        translator: GoogleTranslator,
        tts: UkrainianTTS,
        input_dir: str = "./input",
        output_dir: str = "./output",
        use_cache: bool = True
    ):
        self.translator = translator
        self.tts = tts
        self.input_dir = pathlib.Path(input_dir)
        self.output_dir = pathlib.Path(output_dir)
        self.recognizer = sr.Recognizer()
        self.use_cache = use_cache
        self.cache = CacheService() if use_cache else None
        
        # Створюємо вихідну директорію якщо не існує
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def process(
        self,
        video_filename: str,
        source_lang: str = "en",
        target_lang: str = "uk",
        keep_original_audio: bool = False
    ) -> pathlib.Path:
        """
        Обробка відео: розпізнавання -> переклад -> озвучення
        
        Args:
            video_filename: назва файлу відео
            source_lang: мова оригіналу (за замовчуванням "en")
            target_lang: цільова мова (за замовчуванням "uk")
            keep_original_audio: зберегти оригінальне аудіо як фон
            
        Returns:
            Шлях до обробленого відео
        """
        print(f"🎬 Починаємо обробку відео: {video_filename}")
        
        # Шляхи до файлів
        video_path = self.input_dir / video_filename
        if not video_path.exists():
            raise FileNotFoundError(f"Відео не знайдено: {video_path}")
        
        video_name = video_path.stem
        temp_audio = self.output_dir / f"{video_name}_temp.wav"
        translated_text_file = self.output_dir / f"{video_name}_translated.txt"
        new_audio = self.output_dir / f"{video_name}_dubbed.wav"
        output_video = self.output_dir / f"{video_name}_translated.mp4"
        
        try:
            # Крок 1: Витягуємо аудіо з відео
            print("📹 Витягуємо аудіо з відео...")
            video_clip = VideoFileClip(str(video_path))
            video_clip.audio.write_audiofile(str(temp_audio), logger=None)
            video_duration = video_clip.duration
            
            # Крок 2: Розпізнаємо мовлення
            print(f"🎤 Розпізнаємо мовлення (мова: {source_lang})...")
            
            # Перевіряємо кеш розпізнавання
            if self.cache:
                recognized_text = self.cache.get_recognition_cache(temp_audio, source_lang)
            else:
                recognized_text = None
            
            if not recognized_text:
                recognized_text = self._recognize_audio(temp_audio, source_lang)
                # Зберігаємо в кеш
                if self.cache:
                    self.cache.save_recognition_cache(temp_audio, source_lang, recognized_text)
            
            print(f"✅ Розпізнано: {recognized_text[:100]}...")
            
            # Крок 3: Перекладаємо текст
            print(f"🌐 Перекладаємо на {target_lang}...")
            
            # Перевіряємо кеш перекладу
            if self.cache:
                translated_text = self.cache.get_translation_cache(
                    recognized_text, source_lang, target_lang
                )
            else:
                translated_text = None
            
            if not translated_text:
                translated_text = self.translator.translate(
                    recognized_text,
                    source_lang,
                    target_lang
                )
                # Зберігаємо в кеш
                if self.cache:
                    self.cache.save_translation_cache(
                        recognized_text, source_lang, target_lang, translated_text
                    )
            
            print(f"✅ Перекладено: {translated_text[:100]}...")
            
            # Зберігаємо перекладений текст
            translated_text_file.write_text(translated_text, encoding="utf-8")
            print(f"💾 Текст збережено: {translated_text_file}")
            
            # Крок 4: Синтезуємо мовлення
            print("🔊 Синтезуємо нове аудіо...")
            
            # Перевіряємо кеш синтезу
            cached_audio = None
            if self.cache:
                cached_audio = self.cache.get_synthesis_cache(translated_text, video_duration)
            
            if cached_audio:
                # Копіюємо з кешу
                import shutil
                shutil.copy(str(cached_audio), str(new_audio))
            else:
                # Синтезуємо
                self.tts.synthesize_to_file(
                    translated_text,
                    str(new_audio),
                    max_duration=video_duration
                )
                # Зберігаємо в кеш
                if self.cache:
                    self.cache.save_synthesis_cache(translated_text, new_audio, video_duration)
            
            # Крок 5: Об'єднуємо відео з новим аудіо
            print("🎞️ Об'єднуємо відео з новим аудіо...")
            new_audio_clip = AudioFileClip(str(new_audio))
            
            if keep_original_audio:
                # Знижуємо гучність оригінального аудіо
                original_audio = video_clip.audio.with_volume_scaled(0.2)
                final_audio = new_audio_clip.with_volume_scaled(1.0)
                # Можна змішати, але це складніше
                final_video = video_clip.with_audio(final_audio)
            else:
                final_video = video_clip.with_audio(new_audio_clip)
            
            # Зберігаємо результат
            final_video.write_videofile(
                str(output_video),
                codec='libx264',
                audio_codec='aac',
                logger=None
            )
            
            # Закриваємо всі кліпи
            video_clip.close()
            new_audio_clip.close()
            final_video.close()
            
            # Видаляємо тимчасові файли
            if temp_audio.exists():
                temp_audio.unlink()
            
            print(f"✅ Готово! Відео збережено: {output_video}")
            return output_video
            
        except Exception as e:
            print(f"❌ Помилка при обробці відео: {e}")
            raise
    
    def _recognize_audio(self, audio_path: pathlib.Path, language: str) -> str:
        """Розпізнавання мовлення з аудіо файлу за допомогою Google Speech Recognition"""
        
        # Конвертуємо аудіо в потрібний формат для розпізнавання
        audio = AudioSegment.from_file(str(audio_path))
        
        # Розбиваємо на частини якщо аудіо довге (максимум 60 секунд на частину)
        chunk_length_ms = 60000  # 60 секунд
        chunks = []
        
        for i in range(0, len(audio), chunk_length_ms):
            chunk = audio[i:i + chunk_length_ms]
            chunks.append(chunk)
        
        print(f"🎵 Розпізнаємо {len(chunks)} частин аудіо...")
        
        recognized_parts = []
        for i, chunk in enumerate(tqdm(chunks, desc="Розпізнавання", unit="частина")):
            # Експортуємо chunk у wav для розпізнавання
            temp_chunk_path = self.output_dir / f"temp_chunk_{i}.wav"
            chunk.export(str(temp_chunk_path), format="wav")
            
            try:
                with sr.AudioFile(str(temp_chunk_path)) as source:
                    audio_data = self.recognizer.record(source)
                    
                    # Використовуємо Google Speech Recognition
                    try:
                        text = self.recognizer.recognize_google(
                            audio_data,
                            language=language
                        )
                        recognized_parts.append(text)
                    except sr.UnknownValueError:
                        print(f"⚠️ Не вдалося розпізнати частину {i+1}")
                    except sr.RequestError as e:
                        print(f"❌ Помилка API Google Speech Recognition: {e}")
                        raise
            finally:
                # Видаляємо тимчасовий файл
                if temp_chunk_path.exists():
                    temp_chunk_path.unlink()
        
        return " ".join(recognized_parts)
    
    def process_with_subtitles(
        self,
        video_filename: str,
        source_lang: str = "en",
        target_lang: str = "uk"
    ) -> tuple[pathlib.Path, str]:
        """
        Альтернативний метод: створює субтитри замість дублювання
        
        Returns:
            Tuple з (шлях до відео, текст субтитрів)
        """
        print(f"📝 Створюємо субтитри для: {video_filename}")
        
        video_path = self.input_dir / video_filename
        if not video_path.exists():
            raise FileNotFoundError(f"Відео не знайдено: {video_path}")
        
        video_name = video_path.stem
        temp_audio = self.output_dir / f"{video_name}_temp.wav"
        subtitles_file = self.output_dir / f"{video_name}_subtitles_{target_lang}.srt"
        
        try:
            # Витягуємо аудіо
            video_clip = VideoFileClip(str(video_path))
            video_clip.audio.write_audiofile(str(temp_audio), logger=None)
            video_clip.close()
            
            # Розпізнаємо та перекладаємо
            recognized_text = self._recognize_audio(temp_audio, source_lang)
            translated_text = self.translator.translate(
                recognized_text,
                source_lang,
                target_lang
            )
            
            # Зберігаємо субтитри
            subtitles_file.write_text(translated_text, encoding="utf-8")
            
            # Видаляємо тимчасові файли
            if temp_audio.exists():
                temp_audio.unlink()
            
            print(f"✅ Субтитри створено: {subtitles_file}")
            return video_path, translated_text
            
        except Exception as e:
            print(f"❌ Помилка при створенні субтитрів: {e}")
            raise
