import os
import re
import yt_dlp
from services.cache_service import CacheService

class YouTubeDownloader:
    def __init__(self, use_cache: bool = True):
        self.base_output_dir = './output'
        self.use_cache = use_cache
        self.cache = CacheService() if use_cache else None

    def _extract_video_info(self, url: str):
        options = {'quiet': True}
        with yt_dlp.YoutubeDL(options) as ydl:
            return ydl.extract_info(url, download=False)

    @staticmethod
    def _sanitize_filename(name: str) -> str:
        return "".join(c for c in name if c.isalnum() or c in " _-").rstrip()

    def _run_ydl(self, options: dict, url: str):
        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])

    @staticmethod
    def _extract_video_id(url: str) -> str:
        """Витягнути ID відео з YouTube URL"""
        patterns = [
            r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
            r'(?:embed\/)([0-9A-Za-z_-]{11})',
            r'^([0-9A-Za-z_-]{11})$'
        ]
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None

    def download(self, url: str) -> str:
        video_id = self._extract_video_id(url)
        
        # Перевіряємо кеш
        if self.cache and video_id and self.cache.is_youtube_cached(video_id):
            print(f"✅ Знайдено в кеші: {video_id}")
            cache_path = self.cache.get_youtube_cache_path(video_id)
            
            # Копіюємо з кешу в output
            video_info = self._extract_video_info(url)
            title = self._sanitize_filename(video_info['title'])
            output_dir = os.path.join(self.base_output_dir, title)
            os.makedirs(output_dir, exist_ok=True)
            
            import shutil
            if (cache_path / "video.mp4").exists():
                shutil.copy(str(cache_path / "video.mp4"), 
                          os.path.join(output_dir, "video.mp4"))
            if (cache_path / "audio.m4a").exists():
                shutil.copy(str(cache_path / "audio.m4a"),
                          os.path.join(output_dir, "voice.m4a"))
            
            print(f"✅ Скопійовано з кешу: {output_dir}")
            return output_dir
        
        # Завантажуємо як зазвичай
        video_info = self._extract_video_info(url)
        title = self._sanitize_filename(video_info['title'])
        output_dir = os.path.join(self.base_output_dir, title)
        os.makedirs(output_dir, exist_ok=True)

        self._download_video(url, output_dir)
        self._download_english_auto_subtitles(url, output_dir)
        self._download_audio_only(url, output_dir)

        # Зберігаємо в кеш
        if self.cache and video_id:
            import pathlib
            video_path = pathlib.Path(output_dir) / "video.mp4"
            audio_path = pathlib.Path(output_dir) / "voice.m4a"
            self.cache.save_youtube_cache(
                video_id, 
                video_path,
                audio_path if audio_path.exists() else None,
                {"title": title, "url": url}
            )

        print(f"✅ Завантажено: {output_dir}")
        return output_dir

    def _download_video(self, url: str, output_dir: str):
        options = {
            'format': 'bestvideo+bestaudio/best',
            'merge_output_format': 'mp4',
            'outtmpl': os.path.join(output_dir, 'video.%(ext)s'),
        }
        self._run_ydl(options, url)

    def _download_english_auto_subtitles(self, url: str, output_dir: str):
        options = {
            'writeautomaticsub': True,
            'subtitleslangs': ['en'],
            'skip_download': True,
            'subtitlesformat': 'text',
            'outtmpl': os.path.join(output_dir, 'sub.%(ext)s'),
        }
        self._run_ydl(options, url)

    def _download_audio_only(self, url: str, output_dir: str):
        options = {
            'format': 'bestaudio',
            'outtmpl': os.path.join(output_dir, 'voice.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'm4a',
            }],
            'quiet': True,
        }
        self._run_ydl(options, url)