# BASDORF 1.7 — четыре ориентира
27.12.2026. Старые здания и LoD2 не дублировались. Южная зона изменена только у запрошенного переезда Mühlenbecker Damm.

| Объект | Местоположение X/Z | Источник | Класс |
|---|---|---|---|
| Netto Marken-Discount, Bahnstraße 49 | -160.6 / 631 | [OSM building](https://www.openstreetmap.org/way/47514252), LGB LoD2 DEBBAL600000cmgm, [Netto](https://www.netto-online.de/filialen/) | A контур/кровля, B расположение, C фасад остается исходным |
| Парковка Netto | -145 / 696 | [OSM](https://www.openstreetmap.org/way/34297697), DOP20 | B схема, C разметка |
| Skatepark The Loop | -125 / 751 | [OSM](https://www.openstreetmap.org/way/68953139), DOP20, bDOM, [Gemeinde Wandlitz](https://www.wandlitz.de/) | B площадка/контуры, C профили и высоты фигур |
| Prenzlauer Straße | -117.223 / 806.609 | [OSM](https://www.openstreetmap.org/node/262443171), DOP20, KartaView photo IDs 235115947, 235115949, 242804521, 242804523, 373744470, 392840506 | B наличие, C модели оборудования |
| Mühlenbecker Damm | -200 / 481 | [OSM](https://www.openstreetmap.org/node/840621196), [OSM](https://www.openstreetmap.org/node/840621236), [OSM](https://www.openstreetmap.org/node/2641476255), [OSM](https://www.openstreetmap.org/node/2641476256), DOP20 | B наличие, C модели оборудования |

LGB: лицензия Datenlizenz Deutschland – Namensnennung 2.0, [атрибуция и файлы](QA/sources.json). OSM © OpenStreetMap contributors, ODbL 1.0. KartaView CC BY-SA 4.0, фотографии использованы как визуальные ссылки, не встроены. Официальные сайты — только проверка фактов. Снимки Google/Apple не использованы. Высоты фигур оценочны, профили не являются точным сканом; светофоры неактивны, шлагбаумы открыты, без механики взаимодействия с поездом; брендинг/вывеска Netto не копировались. Фасад требует фото с улицы. Не добавлены случайные предметы.

Геометрия браузера и Unity совпадает (landmarks.csv); используется исходный стриминг, материалы без новых текстур, отдельные коллизии фигур и стоек. Unity не запускался. Оборудование сдвинуто в пределах близлежащих обочин для исключения пересечения существующего игрового полотна. В браузере площадка получила отдельную маску асфальта, отмечены новые ориентиры на карте.
