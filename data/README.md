# Тестовые данные

Образцы файлов для проверки извлечения метаинформации.

## Изображения и документы (`images/`, `docs/`)

Созданы скриптом `make_test_data.py` из корня проекта с заранее заданными метаданными
(автор, заголовок, даты, EXIF и т. д.). Пересоздать: `python make_test_data.py`.
`docs/document_encrypted.pdf` зашифрован паролем `skrepysh`: на нем проверяется,
что программа не падает на PDF, метаданные которого без пароля не читаются.

## Битые файлы (`broken/`)

Тоже созданы `make_test_data.py`: `broken.jpg`, `broken.docx`, `broken.pdf` содержат не то,
что обещает расширение, `no_extension` не имеет расширения. Летописец должен записать
для них общие поля и текст ошибки в поле `error`, а не останавливать программу.

## Видео (`video/`)

| Файл | Источник | Лицензия | В репозитории |
|---|---|---|---|
| `Big_Buck_Bunny_360_10s_1MB.mp4` | [test-videos.co.uk](https://test-videos.co.uk/vids/bigbuckbunny/mp4/h264/360/Big_Buck_Bunny_360_10s_1MB.mp4) | CC BY 3.0 | да |
| `Big_Buck_Bunny_360_10s_1MB.webm` | [test-videos.co.uk](https://test-videos.co.uk/vids/bigbuckbunny/webm/vp9/360/Big_Buck_Bunny_360_10s_1MB.webm) | CC BY 3.0 | да |
| `Big_Buck_Bunny_360_10s_1MB.mkv` | [test-videos.co.uk](https://test-videos.co.uk/vids/bigbuckbunny/mkv/360/Big_Buck_Bunny_360_10s_1MB.mkv) | CC BY 3.0 | да |
| `test1.mkv` | [ietf-wg-cellar/matroska-test-files](https://github.com/ietf-wg-cellar/matroska-test-files/blob/master/test_files/test1.mkv) | видеоряд Big Buck Bunny, CC BY 3.0 | нет (22 МБ) |
| `sample_640x360.mov` | [filesamples.com](https://filesamples.com/formats/mov) | не указана | нет |
| `sample_640x360.avi` | [filesamples.com](https://filesamples.com/formats/avi) | не указана | нет |

Файлы, которых нет в репозитории, нужно скачать по ссылкам и положить в `video/`.

**Big Buck Bunny** © 2008 Blender Foundation, www.bigbuckbunny.org,
лицензия [Creative Commons Attribution 3.0](https://creativecommons.org/licenses/by/3.0/).

### Особенность образцов

`Big_Buck_Bunny_360_10s_1MB.mkv` с test-videos.co.uk по содержимому не Matroska, а MP4:
файл начинается с `ftyp isom`, MediaInfo определяет контейнер как MPEG-4.
Он оставлен как пример файла, у которого расширение не совпадает с форматом.
Настоящий Matroska — `test1.mkv` (сигнатура `1A 45 DF A3`, есть звуковая дорожка, название и дата кодирования).
