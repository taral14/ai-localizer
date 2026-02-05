from dependency_injector import containers, providers
import yaml
from services.google_translator import GoogleTranslator
from services.ukrainian_verbalizer import UkrainianVerbalizer
from services.ukrainian_tts import UkrainianTTS
from services.tts_book import TTSBookService
from services.book_translator import BookTranslator
from services.video_translation_service import VideoTranslationService
from services.youtube_downloader import YouTubeDownloader
from services.whisperx_service import WhisperXService

class AppContainer(containers.DeclarativeContainer):
    config = providers.Configuration()

    # Перекладач
    google_translator = providers.Factory(
        GoogleTranslator,
        project_id=config.google_translator.project_id,
        location=config.google_translator.location,
    )

    # TTS
    ukrainian_tts = providers.Factory(
        UkrainianTTS,
        prompt_audio=config.ukrainian_tts.prompt_audio,
    )

    # Транскрибування
    whisperx_service = providers.Singleton(
        WhisperXService,
        model_name=config.whisperx.model_name,
        device=config.whisperx.device,
        compute_type=config.whisperx.compute_type,
        batch_size=config.whisperx.batch_size,
    )

    # Інші сервіси
    verbalizer = providers.Singleton(UkrainianVerbalizer)

    tts_book_service = providers.Factory(
        TTSBookService,
        input_dir=config.shared.input_dir,
        output_dir=config.shared.output_dir,
        tts=ukrainian_tts,
        verbalizer=verbalizer
    )

    book_translator = providers.Factory(
        BookTranslator,
        input_dir=config.shared.input_dir,
        google_translator=google_translator,
    )

    video_translator = providers.Factory(
        VideoTranslationService,
        translator=google_translator,
        tts=ukrainian_tts,
        input_dir=config.shared.input_dir,
        output_dir=config.shared.output_dir,
    )

    youtube_downloader = providers.Factory(YouTubeDownloader)

with open("./src/config.yml", "r", encoding="utf-8") as f:
    yaml_config = yaml.safe_load(f)

container = AppContainer()
container.config.from_dict(yaml_config)