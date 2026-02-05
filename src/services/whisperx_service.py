"""
WhisperX сервіс для транскрибування з точними таймінгами
"""
import whisperx
import torch
from pathlib import Path
from typing import List, Dict, Optional
import gc


class WhisperXService:
    """Сервіс для транскрибування аудіо через WhisperX з word-level timestamps"""
    
    def __init__(
        self,
        model_name: str = "large-v3",
        device: Optional[str] = None,
        compute_type: str = "float16",
        batch_size: int = 16
    ):
        """
        Ініціалізація WhisperX сервісу
        
        Args:
            model_name: Назва моделі Whisper (tiny, small, base, medium, large-v3)
            device: Пристрій (cuda/cpu), автоматично визначається якщо None
            compute_type: Тип обчислень (float16, int8)
            batch_size: Розмір батча для обробки
        """
        self.model_name = model_name
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.compute_type = compute_type if self.device == "cuda" else "int8"
        self.batch_size = batch_size
        
        # Модель завантажується лінива (при першому використанні)
        self._model = None
        self._align_model = None
        self._align_metadata = None
        
        print(f"✅ WhisperX service initialized: device={self.device}, model={self.model_name}")
    
    def _load_model(self):
        """Ліниве завантаження моделі"""
        if self._model is None:
            print(f"📥 Loading WhisperX model: {self.model_name}...")
            self._model = whisperx.load_model(
                self.model_name,
                self.device,
                compute_type=self.compute_type
            )
            print("✅ Model loaded")
    
    def _load_align_model(self, language_code: str):
        """
        Завантаження моделі вирівнювання для word-level timestamps
        
        Args:
            language_code: Код мови (en, uk, ru, тощо)
        """
        if self._align_model is None or self._align_metadata.get("language") != language_code:
            print(f"📥 Loading alignment model for language: {language_code}...")
            self._align_model, self._align_metadata = whisperx.load_align_model(
                language_code=language_code,
                device=self.device
            )
            print("✅ Alignment model loaded")
    
    def transcribe(
        self,
        audio_path: str,
        language: Optional[str] = None,
        return_word_timestamps: bool = True
    ) -> List[Dict]:
        """
        Транскрибувати аудіо з таймінгами
        
        Args:
            audio_path: Шлях до аудіофайлу
            language: Код мови (en, uk, ru). Якщо None - автовизначення
            return_word_timestamps: Повертати word-level timestamps
        
        Returns:
            Список сегментів з таймінгами:
            [
                {
                    'start': 0.5,
                    'end': 4.2,
                    'text': 'Hello world',
                    'words': [  # якщо return_word_timestamps=True
                        {'word': 'Hello', 'start': 0.5, 'end': 1.2, 'score': 0.95},
                        {'word': 'world', 'start': 1.3, 'end': 2.0, 'score': 0.98}
                    ]
                },
                ...
            ]
        """
        audio_path = str(Path(audio_path).resolve())
        
        # Завантажити модель якщо потрібно
        self._load_model()
        
        print(f"🎤 Transcribing: {Path(audio_path).name}")
        
        # Завантажити аудіо
        audio = whisperx.load_audio(audio_path)
        
        # Транскрибувати
        result = self._model.transcribe(
            audio,
            batch_size=self.batch_size,
            language=language
        )
        
        detected_language = result.get("language", language or "en")
        segments = result["segments"]
        
        print(f"✅ Transcribed {len(segments)} segments (language: {detected_language})")
        
        # Якщо потрібні word-level timestamps
        if return_word_timestamps:
            print("🔄 Aligning for word-level timestamps...")
            self._load_align_model(detected_language)
            
            result = whisperx.align(
                segments,
                self._align_model,
                self._align_metadata,
                audio,
                self.device,
                return_char_alignments=False
            )
            
            segments = result["segments"]
            print(f"✅ Aligned with word-level timestamps")
        
        return segments
    
    def transcribe_with_diarization(
        self,
        audio_path: str,
        language: Optional[str] = None,
        hf_token: Optional[str] = None,
        min_speakers: Optional[int] = None,
        max_speakers: Optional[int] = None
    ) -> List[Dict]:
        """
        Транскрибувати з розпізнаванням спікерів (diarization)
        
        Args:
            audio_path: Шлях до аудіофайлу
            language: Код мови
            hf_token: Hugging Face токен для diarization моделі
            min_speakers: Мінімальна кількість спікерів
            max_speakers: Максимальна кількість спікерів
        
        Returns:
            Сегменти з інформацією про спікерів
        """
        # Спочатку транскрибувати
        segments = self.transcribe(audio_path, language, return_word_timestamps=True)
        
        if not hf_token:
            print("⚠️ No HF token provided, skipping diarization")
            return segments
        
        print("👥 Performing speaker diarization...")
        
        # Завантажити аудіо
        audio = whisperx.load_audio(audio_path)
        
        # Diarization
        diarize_model = whisperx.DiarizationPipeline(
            use_auth_token=hf_token,
            device=self.device
        )
        
        diarize_segments = diarize_model(
            audio,
            min_speakers=min_speakers,
            max_speakers=max_speakers
        )
        
        # Призначити спікерів до слів
        result = whisperx.assign_word_speakers(diarize_segments, segments)
        
        print(f"✅ Diarization complete")
        
        return result["segments"]
    
    def get_full_text(self, segments: List[Dict]) -> str:
        """
        Отримати повний текст з сегментів
        
        Args:
            segments: Список сегментів від transcribe()
        
        Returns:
            Повний текст транскрипції
        """
        return " ".join(segment["text"].strip() for segment in segments)
    
    def cleanup(self):
        """Звільнити пам'ять від моделей"""
        print("🧹 Cleaning up models...")
        
        if self._model is not None:
            del self._model
            self._model = None
        
        if self._align_model is not None:
            del self._align_model
            self._align_model = None
            self._align_metadata = None
        
        # Очистити CUDA кеш якщо використовується GPU
        if self.device == "cuda":
            torch.cuda.empty_cache()
        
        gc.collect()
        print("✅ Cleanup complete")
    
    def __del__(self):
        """Автоматичне очищення при видаленні об'єкта"""
        try:
            self.cleanup()
        except:
            pass
