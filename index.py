import os
from pydub import AudioSegment

# Вкажіть шлях до директорії, де знаходяться ваші wav файли
directory = './output/The-Singularity-is-Nearer.ukr'

# Перебір всіх файлів у директорії
for filename in os.listdir(directory):
    if filename.endswith('.wav'):
        # Повний шлях до файлу
        wav_path = os.path.join(directory, filename)
        
        # Визначення шляху для збереження mp3 файлу
        mp3_path = os.path.splitext(wav_path)[0] + '.mp3'
        
        # Завантаження wav файлу
        audio = AudioSegment.from_wav(wav_path)
        
        # Конвертація в mp3
        audio.export(mp3_path, format="mp3")
        
        print(f'{filename} успішно конвертовано в {mp3_path}')