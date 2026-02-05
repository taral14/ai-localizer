import os
import json
import hashlib
import pathlib
from typing import Optional, Any


class CacheService:
    """Сервіс для кешування проміжних результатів обробки"""
    
    def __init__(self, cache_dir: str = "./.cache"):
        self.cache_dir = pathlib.Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        
        # Створюємо підпапки для різних типів кешу
        self.youtube_cache = self.cache_dir / "youtube"
        self.recognition_cache = self.cache_dir / "recognition"
        self.synthesis_cache = self.cache_dir / "synthesis"
        self.translation_cache = self.cache_dir / "translation"
        
        for cache_path in [self.youtube_cache, self.recognition_cache, 
                          self.synthesis_cache, self.translation_cache]:
            cache_path.mkdir(exist_ok=True)
    
    @staticmethod
    def _hash_string(text: str) -> str:
        """Створити хеш від рядка"""
        return hashlib.md5(text.encode('utf-8')).hexdigest()
    
    @staticmethod
    def _hash_file(file_path: pathlib.Path) -> str:
        """Створити хеш від файлу"""
        hasher = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
    
    def get_youtube_cache_path(self, video_id: str) -> pathlib.Path:
        """Отримати шлях до кешу YouTube відео"""
        return self.youtube_cache / video_id
    
    def is_youtube_cached(self, video_id: str) -> bool:
        """Перевірити чи YouTube відео в кеші"""
        cache_path = self.get_youtube_cache_path(video_id)
        video_file = cache_path / "video.mp4"
        return video_file.exists()
    
    def save_youtube_cache(self, video_id: str, video_path: pathlib.Path, 
                          audio_path: Optional[pathlib.Path] = None,
                          metadata: Optional[dict] = None):
        """Зберегти YouTube відео в кеш"""
        cache_path = self.get_youtube_cache_path(video_id)
        cache_path.mkdir(exist_ok=True)
        
        # Копіюємо відео
        import shutil
        if video_path.exists():
            shutil.copy(str(video_path), str(cache_path / "video.mp4"))
        
        # Копіюємо аудіо якщо є
        if audio_path and audio_path.exists():
            shutil.copy(str(audio_path), str(cache_path / "audio.m4a"))
        
        # Зберігаємо метадані
        if metadata:
            with open(cache_path / "metadata.json", "w", encoding="utf-8") as f:
                json.dump(metadata, f, ensure_ascii=False, indent=2)
    
    def get_recognition_cache(self, audio_path: pathlib.Path, language: str) -> Optional[str]:
        """Отримати кешований результат розпізнавання"""
        if not audio_path.exists():
            return None
        
        file_hash = self._hash_file(audio_path)
        cache_key = f"{file_hash}_{language}"
        cache_file = self.recognition_cache / f"{cache_key}.txt"
        
        if cache_file.exists():
            print(f"✅ Знайдено кеш розпізнавання: {cache_file.name}")
            return cache_file.read_text(encoding="utf-8")
        
        return None
    
    def save_recognition_cache(self, audio_path: pathlib.Path, language: str, text: str):
        """Зберегти результат розпізнавання в кеш"""
        if not audio_path.exists():
            return
        
        file_hash = self._hash_file(audio_path)
        cache_key = f"{file_hash}_{language}"
        cache_file = self.recognition_cache / f"{cache_key}.txt"
        
        cache_file.write_text(text, encoding="utf-8")
        print(f"💾 Збережено в кеш розпізнавання: {cache_file.name}")
    
    def get_translation_cache(self, text: str, source_lang: str, target_lang: str) -> Optional[str]:
        """Отримати кешований переклад"""
        text_hash = self._hash_string(text)
        cache_key = f"{text_hash}_{source_lang}_{target_lang}"
        cache_file = self.translation_cache / f"{cache_key}.txt"
        
        if cache_file.exists():
            print(f"✅ Знайдено кеш перекладу: {cache_file.name}")
            return cache_file.read_text(encoding="utf-8")
        
        return None
    
    def save_translation_cache(self, text: str, source_lang: str, target_lang: str, 
                               translated_text: str):
        """Зберегти переклад в кеш"""
        text_hash = self._hash_string(text)
        cache_key = f"{text_hash}_{source_lang}_{target_lang}"
        cache_file = self.translation_cache / f"{cache_key}.txt"
        
        cache_file.write_text(translated_text, encoding="utf-8")
        print(f"💾 Збережено в кеш перекладу: {cache_file.name}")
    
    def get_synthesis_cache(self, text: str, max_duration: Optional[float] = None) -> Optional[pathlib.Path]:
        """Отримати кешоване аудіо синтезу"""
        text_hash = self._hash_string(text)
        duration_suffix = f"_{max_duration:.2f}" if max_duration else ""
        cache_key = f"{text_hash}{duration_suffix}"
        cache_file = self.synthesis_cache / f"{cache_key}.wav"
        
        if cache_file.exists():
            print(f"✅ Знайдено кеш синтезу: {cache_file.name}")
            return cache_file
        
        return None
    
    def save_synthesis_cache(self, text: str, audio_path: pathlib.Path, 
                            max_duration: Optional[float] = None):
        """Зберегти синтезоване аудіо в кеш"""
        if not audio_path.exists():
            return
        
        text_hash = self._hash_string(text)
        duration_suffix = f"_{max_duration:.2f}" if max_duration else ""
        cache_key = f"{text_hash}{duration_suffix}"
        cache_file = self.synthesis_cache / f"{cache_key}.wav"
        
        import shutil
        shutil.copy(str(audio_path), str(cache_file))
        print(f"💾 Збережено в кеш синтезу: {cache_file.name}")
    
    def clear_cache(self, cache_type: Optional[str] = None):
        """Очистити кеш"""
        if cache_type == "youtube":
            self._clear_directory(self.youtube_cache)
        elif cache_type == "recognition":
            self._clear_directory(self.recognition_cache)
        elif cache_type == "synthesis":
            self._clear_directory(self.synthesis_cache)
        elif cache_type == "translation":
            self._clear_directory(self.translation_cache)
        else:
            # Очистити весь кеш
            self._clear_directory(self.cache_dir)
        
        print(f"🗑️  Кеш очищено: {cache_type or 'всі'}")
    
    @staticmethod
    def _clear_directory(directory: pathlib.Path):
        """Очистити директорію"""
        import shutil
        if directory.exists():
            shutil.rmtree(directory)
            directory.mkdir(exist_ok=True)
    
    def get_cache_info(self) -> dict:
        """Отримати інформацію про кеш"""
        def get_dir_size(path: pathlib.Path) -> int:
            total = 0
            if path.exists():
                for item in path.rglob('*'):
                    if item.is_file():
                        total += item.stat().st_size
            return total
        
        def count_files(path: pathlib.Path) -> int:
            if path.exists():
                return len(list(path.rglob('*.*')))
            return 0
        
        return {
            "youtube": {
                "files": count_files(self.youtube_cache),
                "size_mb": get_dir_size(self.youtube_cache) / 1024 / 1024
            },
            "recognition": {
                "files": count_files(self.recognition_cache),
                "size_mb": get_dir_size(self.recognition_cache) / 1024 / 1024
            },
            "synthesis": {
                "files": count_files(self.synthesis_cache),
                "size_mb": get_dir_size(self.synthesis_cache) / 1024 / 1024
            },
            "translation": {
                "files": count_files(self.translation_cache),
                "size_mb": get_dir_size(self.translation_cache) / 1024 / 1024
            }
        }
