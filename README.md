# evakuator10.kz — эвакуатор в Костанае

Структура как у evakuator09.kz. Vercel собирает сайт сам: `python3 src/build.py` → `dist/`.

- `src/data.py` — все тексты и настройки: телефон, режим работы (`WORK_24`), ID тегов Google.
- `src/build.py` — генератор страниц.
- `src/render_brand.py` — иконки и картинки превью (нужен Playwright), запускать локально после смены заголовков.
- `api/chat.js` — ИИ-помощник; без `ANTHROPIC_API_KEY` чат отвечает по встроенной базе.

Домен: `A @ 216.198.79.1`, `CNAME www 2a7c29bcd4569912.vercel-dns-017.com`. Основной адрес — с www.
