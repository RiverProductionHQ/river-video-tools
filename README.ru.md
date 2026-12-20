# River Video Tools

[English](README.md) · [Скачать ZIP](https://github.com/RiverProductionHQ/river-video-tools/archive/refs/heads/main.zip)

Подготовь вертикальный, квадратный или широкий ролик. Можно оставить кадр целиком с мягким фоном или чёрными полями, а можно обрезать по центру. На выходе MP4 с H.264 и звуком AAC, если он есть в исходнике.

![Чёрные поля, обрезка по центру и размытие](modes.jpg)

*Слева направо — pad, crop и blur. Пример сделан на ролике из [Flow Lite](https://github.com/RiverProductionHQ/river-flow-lite).*

## Попробовать

Понадобятся Python 3.10+ и FFmpeg 7.1+ с ffprobe, libx264 и AAC в PATH. Дополнительные пакеты Python не нужны. Используй проверенное локальное видео SDR.

```sh
python video.py input.webm
python video.py input.webm vertical.mp4 --shape portrait --mode blur
python video.py input.webm teaser.mp4 --shape square --mode crop --start 1 --duration 3 --mute
python video.py input.webm wide.mp4 --shape landscape --mode pad --edge 720
```

Первая команда показывает кодеки, размер кадра и доступную длительность в JSON. Чтобы сохранить результат, укажи имя нового MP4.

| Параметр | Значения |
|---|---|
| `--shape` | portrait для вертикали, square для квадрата, landscape для широкого кадра |
| `--edge` | Короткая сторона в пикселях — 360, 720 или 1080 |
| `--mode` | blur размывает фон, crop обрезает по центру, pad добавляет поля |
| `--start` и `--duration` | Начало и длительность в секундах, можно дробных |
| `--mute` | Убрать звук. Без этого параметра сохранится первая звуковая дорожка, если она есть |

После обрезки проверь лица и надписи. Дополнительные дорожки, главы и отдельные субтитры не переносятся. Добавить титры к готовому монтажу можно в [AutoSubs](https://github.com/RiverProductionHQ/river-autosubs). Программа отказывается перезаписывать файлы.

Команда `python -m unittest` проверяет конвертацию на синтетическом ролике со звуком.

---

Нашёл ошибку? [Открой задачу](https://github.com/RiverProductionHQ/river-video-tools/issues) с версией программы и коротким примером на вымышленных данных. Не прикладывай ключи, личную переписку или клиентские файлы.

[River Production](https://github.com/RiverProductionHQ) · [River Publisher](https://riverproduction.ru/produkty/river-publisher/) · [Лицензия MIT](LICENSE)
