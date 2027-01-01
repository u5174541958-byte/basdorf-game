# Источники и лицензии

| Данные | Источник | Лицензия | Для чего |
|---|---|---|---|
| Рельеф DGM1, сетка 1 м | GeoBasis-DE/LGB | dl-de/by-2-0 | высота земли, дорог и всех объектов |
| Здания LoD2, плитки 33393–33395 / 5840–5842 | GeoBasis-DE/LGB | dl-de/by-2-0 | контуры, стены, крыши |
| Модель поверхности bDOM, 0,2 м, 2026 | GeoBasis-DE/LGB | dl-de/by-2-0 | проверка домов, форма и высота крыш, которые расходятся с LoD2, новые и снесённые дома, сараи, деревья, изгороди |
| Ортофото TrueDOP20, съёмка 01.05.2026 | GeoBasis-DE/LGB | dl-de/by-2-0 | виды покрытия, цвета крыш и земли, солнечные батареи, занятые места на парковках |
| Участки и использование земли ALKIS | GeoBasis-DE/LGB | dl-de/by-2-0 | границы дворов и дорог |
| Дороги, рельсы, адреса, организации, мелкие объекты | OpenStreetMap, выгрузка 24.12.2026 | ODbL 1.0 | оси дорог и путей, названия, номера домов |
| Асфальт, трава, плитка, штукатурка, черепица | Poly Haven | CC0 | материалы |
| Доски, кирпич, бетон, штукатурка | ambientCG | CC0 | материалы |
| Unity 2.1.0, земля и стены: Asphalt031, 025B, 021, PavingStones072, 081, 070, Gravel035, 022, Ground062S, 023, 068, Grass004, Plaster002, RoofingTiles012B, 013B, 015B, Concrete034, WoodSiding009 | [ambientCG](https://ambientcg.com) | CC0 | цвет, рельеф и шероховатость покрытий, стен и крыш |
| Unity 2.1.0, земля, стены и кора: concrete_pavers, concrete_pavers_02, brick_pavement_04, forrest_ground_01, concrete_floor_worn_001, red_brick_03, brick_wall_10, bitumen, box_profile_metal_sheet, wood_plank_wall, corrugated_iron_02, roof_slates_03, clay_roof_tiles_03, bark_willow_02, bark_brown_02, knotted_pine_bark, sakura_bark, pine_bark, trident_maple_bark | [Poly Haven](https://polyhaven.com) | CC0 | то же |
| Unity 2.1.0, листья и хвоя: LeafSet002, 004, 010, 014, 016, 019, 022, 023, 024, 026, 029, Foliage002, 003 | ambientCG | CC0 | листья вырезаны и собраны в ветки программой `tools/unity/plants` |
| Окна, двери, вывески, знаки, листва браузерной редакции | нарисованы для проекта | проект | атласы текстур |
| Поезд, шлагбаумы, машины, звуки | построены программами для проекта | проект | поезд не повторяет настоящую модель и раскраску перевозчика |
| Шрифт DejaVu Sans | DejaVu | свободная, `font-license.txt` | интерфейс и вывески |
| Шрифт Liberation Sans | Red Hat | SIL OFL 1.1 | буквы на двух вывесках |
| Шрифт Inter | The Inter Project Authors | SIL OFL 1.1, `Assets/Basdorf/Resources/Fonts/Inter-OFL.txt` | меню, карта и дисплей машины в Unity |
| Шрифт DINish | участники DINish | SIL OFL 1.1 | дорожные знаки и указатели |
| Кирпичная кладка `brick-cc0.jpg` | MartinThoma, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Red-brick-wall-texture-clean.jpg) | CC0 | стены кирпичных домов |
| Уличные снимки Mapillary | участники Mapillary | CC BY-SA 4.0 | только визуальный ориентир для фасадов, вывесок, заборов и знаков; снимков и их частей в проекте нет |
| Уличные снимки KartaView, 2018–2025 | участники KartaView | CC BY-SA 4.0 | только визуальный ориентир для бордюров, покрытия, фонарей и дорожек; снимков и их частей в проекте нет |
| Снимки Google Maps и Street View от пользователя | Google, Durch die Stadt GmbH | защищены | только визуальный ориентир |

Данные LGB и OpenStreetMap изменены: пересчитаны в координаты игры, упрощены и исправлены по съёмке 2026 года.

Из снимков пользователя не взято ни одного пикселя. Логотипы заменены обычным шрифтом, людей и номеров машин нет.

Привязка: ETRS89 / UTM 33, поворот 1,243° (сближение меридианов). Высота в игре = высота над уровнем моря (NHN) минус 62,0 м.

Подпись об источниках в игре: пауза → «Об игре».


**Лицензия не записана.** Модель Mercedes взята из пакета Unity, который дал автор игры (`browser-2.0.2/tools/import_mercedes.py`), фигуру игрока собирает `build_avatar.py`, но откуда картинка `avatar.png`, не указано. Перед публикацией игры это нужно выяснить.
