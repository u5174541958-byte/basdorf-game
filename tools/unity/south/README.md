# Южный участок BASDORF

Обновляй только отдельный пакет z_south.bpk. Файлы part_*.bpk нужны импорту для стыка со старым рельефом.

## Исходные данные

Помести следующие файлы в папку Check/south-source внутри проекта.

- DGM1 GeoTIFF в архиве dgm_33394-5840.zip и CityGML LoD2 в архиве lod2-33394-5840.zip. [Рельеф LGB](https://data.geobasis-bb.de/geobasis/daten/dgm/tif/dgm_33394-5840.zip) · [Здания LGB](https://data.geobasis-bb.de/geobasis/daten/3d_gebaeude/lod2_gml/lod2_33394-5840.zip)
- Дорожная сеть OpenStreetMap в osm.json. [Запрос карты](https://api.openstreetmap.org/api/0.6/map.json?bbox=13.4277,52.6990,13.4456,52.7090)
- Участки ALKIS в parcels.gml. Тип cp:CadastralParcel, система EPSG:25833, охват 394025,5840200,394900,5841050. [Сервис LGB](https://inspire.brandenburg.de/services/cp_alkis_wfs)
- Ортофото south-aerial.png, DOP20 в EPSG:25833. Охват 394241.87168965,5840416.08492515,394856.27168965,5840876.88492515, размер 2048 × 1536. [Запрос снимка](https://isk.geobasis-bb.de/mapproxy/dop20c/service/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=bebb_dop20c&STYLES=&CRS=EPSG:25833&BBOX=394241.87168965,5840416.08492515,394856.27168965,5840876.88492515&WIDTH=2048&HEIGHT=1536&FORMAT=image/png)

## Построение

Нужны Node.js 20 или новее и tar. Из корня Unity-проекта:

    node tools/unity/south/build.cjs Check/south-source Assets/StreamingAssets/basdorf Check/south-source/z_south.bpk

Скопируй проверенный пакет в Assets/StreamingAssets/basdorf. Импортёр записывает список дворов и нерешённые случаи в Check/south-source/south-audit.json.

Высоты и контуры взяты из геоданных. Ширина улицы берётся из OpenStreetMap, если указана, иначе назначается по типу улицы. Одноэтажные частные дома отбираются по назначению, этажности или высоте стены и крыши. Для дворов используются границы ALKIS, выход к соседней улице и дорожка к наружной стене. Точное положение калиток, дверей и отдельных дворовых предметов требует сверки с фотографиями.

Проверка из Check/job.txt может проехать до Esso командой drive 194 -516 220.43 -936.28. Команда fuel проверяет блокировку заправки при работающем двигателе и заполнение бака после выключения.
