# BASDORF Alpha 0.11.0, версия для браузера

Готовая игра, та же сборка, что открывается по ссылке в Claude. Файлы загружаются через `fetch`, поэтому двойной щелчок по `index.html` не сработает: нужен любой веб-сервер.

Запуск на компьютере, где установлен Python:

1. Открой эту папку в командной строке.
2. Выполни `python -m http.server 8000`.
3. Открой в браузере `http://localhost:8000`.

Исходники этой версии: `docs/web` и `docs/generator`.

## BASDORF 1.3
Use only index.html for the full streamed map; north.html is a compatibility redirect. For a single offline file with all assets embedded, run from the project root:
`python Northern/offline.py басдорф.html`.

## BASDORF 1.5 Environment
Detail-only browser update on the full unified 1.4 terrain. See `Northern/BASDORF_1_5.md` for changes, approximate prop placement and reproduction.
