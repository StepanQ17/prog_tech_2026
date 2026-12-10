# Тестовые данные

Образцы файлов для проверки извлечения метаинформации. Все файлы скачаны из открытых источников.

## Изображения (`images/`)

| Файл | Источник | Лицензия, автор |
|---|---|---|
| `Cat_November_2010-1a.jpg` | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Cat_November_2010-1a.jpg) | CC BY-SA 3.0, Alvesgaspar |
| `Cooking_pot.jpg` | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Cooking_pot.jpg) | CC BY-SA 4.0, Dexs1991 |
| `The_Horse_in_Motion-anim.gif` | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:The_Horse_in_Motion-anim.gif) | общественное достояние, Eadweard Muybridge, анимация Nevit Dilmen |
| `Felis_silvestris_silvestris_small_gradual_decrease_of_quality.png` | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Felis_silvestris_silvestris_small_gradual_decrease_of_quality.png) | CC BY 3.0, Michael Gäbler, AzaToth |
| `Calico_cat_face.webp` | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Calico_cat_face.webp) | CC BY 4.0, Nahleghini |

## Документы (`docs/`)

| Файл | Источник | Лицензия |
|---|---|---|
| `raccoon_ru_wikipedia.html` | статья [«Енот-полоскун»](https://ru.wikipedia.org/wiki/Енот-полоскун), русская Википедия | CC BY-SA 4.0, авторы Википедии |
| `raccoon_ru_wikipedia.pdf` | та же статья, PDF из [REST API Википедии](https://ru.wikipedia.org/api/rest_v1/page/pdf/Енот-полоскун) | CC BY-SA 4.0, авторы Википедии |
| `peter_rabbit.txt` | [Project Gutenberg #14838](https://www.gutenberg.org/ebooks/14838), Beatrix Potter | общественное достояние |
| `food_prices_cpi_2024_2027.xlsx` | [USDA ERS, Food Price Outlook](https://www.ers.usda.gov/data-products/food-price-outlook) | общественное достояние (правительство США) |
| `testWORD_various.docx`, `testPPT_various.pptx`, `testRTFWord2010CzechCharacters.rtf`, `testTXT_win-1252.txt`, `testPDF_no_extract_no_accessibility_owner_user.pdf` | тестовые файлы [Apache Tika](https://github.com/apache/tika) | Apache License 2.0 |

`testPDF_no_extract_no_accessibility_owner_user.pdf` зашифрован: на нем проверяется,
что программа не падает на PDF, метаданные которого без пароля не читаются.

## Битые файлы (`broken/`)

`testWORD_truncated.docx` из тестовых файлов [Apache Tika](https://github.com/apache/tika) (Apache License 2.0),
обрезанный docx. Летописец должен записать для него общие поля и текст ошибки в поле `error`,
а не останавливать программу.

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
