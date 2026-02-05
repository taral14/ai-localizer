source venv/bin/activate

python src/main.py tts-book biohimichni_osnovi_fkis

pip install --upgrade --force-reinstall --no-cache-dir -r requirements.txt

docker-compose run --rm synth --input ./input/test.txt --verbalize --replace --voice "Олег Лепенець"

docker build -f ./Dockerfile  -t bogdanpasichnyk/synthesize .

docker run --rm --gpus all \
  -v "$(pwd)/input":/usr/src/app/input \
  -v "$(pwd)/output":/usr/src/app/output \
  bogdanpasichnyk/synthesize \
  tts-book biohimichni_osnovi_fkis
