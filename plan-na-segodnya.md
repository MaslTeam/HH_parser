# План на сегодня — суббота

**Цель дня:** два рабочих скрипта на GitHub, которые не стыдно показать. Не «поучиться», а произвести результат.

**Время:** ~4,5–5 часов. Если меньше — иди по блокам по порядку, сколько успеешь.

**Что должно быть в конце:**

- [ ] Репозиторий `parsers` на GitHub
- [ ] `scripts/hh_vacancies.py` — API hh.ru → CSV
- [ ] `scripts/books.py` — парсинг сайта с пагинацией → CSV
- [ ] README с примерами запуска
- [ ] Запись в дневнике: что понял, что непонятно

---

## Блок 0. Проверка окружения (10 минут)

Открой PowerShell (Win+X → Терминал) и выполни по одной:

```powershell
python --version      # нужно 3.10+
git --version         # если ошибка — поставь Git for Windows
code --version        # VS Code
```

Если `git` нет: https://git-scm.com/download/win → установи, перезапусти терминал.

Создай папку проекта:

```powershell
cd $HOME\Documents
mkdir parsers
cd parsers
```

---

## Блок 1. Git и GitHub (40 минут)

1. Зарегистрируйся на https://github.com (ник латиницей).
2. Создай пустой репозиторий `parsers` (без README, без .gitignore).
3. В терминале:

```powershell
git init
git config --global user.name "Твоё Имя"
git config --global user.email "твой@email"
```

4. Создай файл `.gitignore`:

```
.venv/
__pycache__/
data/*.csv
.env
```

5. Создай `README.md` с одной строкой: `# Parsers`
6. Первый коммит и пуш (GitHub после создания репо покажет точные команды):

```powershell
git add .
git commit -m "init: project skeleton"
git branch -M main
git remote add origin https://github.com/ТВОЙ_НИК/parsers.git
git push -u origin main
```

**Готово, если:** файлы видны на github.com.

**Если непонятно:** https://learngitbranching.js.org/?locale=ru_RU — уровни 1–2. Справочник: https://git-scm.com/book/ru/v2

---

## Блок 2. Окружение проекта (20 минут)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install requests beautifulsoup4
pip freeze > requirements.txt
```

Если PowerShell ругается на Activate:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

и попробуй снова.

Структура проекта:

```
parsers/
├── .venv/
├── data/
├── scripts/
│   ├── hh_vacancies.py
│   └── books.py
├── .gitignore
├── README.md
└── requirements.txt
```

---

## Блок 3. hh.ru API → CSV (70 минут)

**Почему API, а не парсинг HTML:** hh отдаёт данные официально, легально и без каши из тегов. Идеальный первый проект.

Что прочитать (15 минут, не больше):

- https://github.com/hhru/api — оглавление и раздел «Общая информация»
- https://api.hh.ru/openapi/redoc — песочница, можно потыкать запросы руками

Запрос:

```
GET https://api.hh.ru/vacancies?text=python&area=1&per_page=20
```

Параметры:

- `text` — что ищем
- `area=1` — Москва (`2` — Санкт-Петербург)
- `per_page` — до 100
- `page` — номер страницы

Поля ответа, которые нужны:

- `items[].name` — название вакансии
- `items[].employer.name` — компания
- `items[].salary.from`, `.to`, `.currency` — зарплата (может быть `null`!)
- `items[].alternate_url` — ссылка
- `items[].published_at` — дата

**Важно:** hh требует заголовок `User-Agent`, иначе вернёт 400.

```python
headers = {"User-Agent": "parsers-learning/1.0 (твой@email)"}
```

Задача по шагам:

1. Сделай запрос, выведи `response.status_code` и `len(response.json()["items"])`.
2. Выведи названия первых 5 вакансий.
3. Сохрани в `data/vacancies.csv` с кодировкой `utf-8-sig` (чтобы Excel не выдавал кракозябры).
4. Сделай 2 страницы через `for page in range(2)`.

**Готово, если:** в CSV 40 строк и файл открывается в Excel нормально.

**Если застрял:** читай traceback снизу вверх.

- `KeyError` — такого поля нет, используй `.get()`;
- `400/403` — проверь `User-Agent`;
- `JSONDecodeError` — сервер вернул не JSON, посмотри `response.text`.

---

## Блок 4. Парсинг HTML с пагинацией (70 минут)

Тренировочный сайт, специально созданный для обучения: https://books.toscrape.com

Задача:

1. `requests.get("https://books.toscrape.com/catalogue/page-1.html")`
2. `BeautifulSoup(html, "html.parser")`
3. Найди карточки: `soup.select("article.product_pod")`
4. В каждой карточке:
   - название — `card.h3.a["title"]`
   - цена — `card.select_one(".price_color").text`
   - рейтинг — класс `star-rating` (например, `star-rating Three`)
   - наличие — `card.select_one(".instock.availability").text.strip()`
5. Собери 3 страницы в `data/books.csv`.
6. Добавь `time.sleep(1)` между страницами.

**Готово, если:** 60 книг в CSV, скрипт не падает.

**Документация:** https://www.crummy.com/software/BeautifulSoup/bs4/doc/ — раздела «Quick Start» достаточно.

**Правила, которые нельзя нарушать:**

- смотри `robots.txt` сайта;
- делай задержку между запросами;
- не парси персональные данные;
- не обходи капчу и защиты — это статья, а не проект.

---

## Блок 5. Упаковка (30 минут)

1. README: что делает, как запустить, пример вывода (5–10 строк).
2. Коммит и пуш:

```powershell
git add .
git commit -m "feat: hh api + books parser"
git push
```

3. Запиши демо 30–60 секунд: Win+G (Xbox Game Bar) или OBS.
4. Дневник: 3 пункта — что сделал, что понял, что непонятно.

**Готово, если:** ссылку на репозиторий не стыдно кинуть в чат.

---

## Где искать информацию (сохрани себе)

**Python**

- https://docs.python.org/3/ — официальная документация
- https://docs-python.ru/ — русская шпаргалка
- Stepik, курс «Поколение Python» — найди по названию, бесплатно

**Git**

- https://learngitbranching.js.org/?locale=ru_RU — интерактивный тренажёр
- https://git-scm.com/book/ru/v2 — книга

**Парсинг**

- https://requests.readthedocs.io/ — HTTP-запросы
- https://www.crummy.com/software/BeautifulSoup/bs4/doc/ — разбор HTML
- https://playwright.dev/python/ — сайты с JS (на понедельник)
- https://books.toscrape.com и https://quotes.toscrape.com — тренажёры

**API**

- https://github.com/hhru/api — hh
- https://api.hh.ru/openapi/redoc — песочница

**Таблицы**

- https://docs.gspread.org/ — Google Sheets из Python

**Боты и бэкенд (позже)**

- https://docs.aiogram.dev/ — Telegram-боты
- https://fastapi.tiangolo.com/ — API на Python
- https://go.dev/tour/ — Go, когда дойдём

**Работа**

- https://kwork.ru — заказы
- Telegram: ищи чаты «фриланс заказы python», «python чат»

**Как гуглить ошибки**

1. Копируй последнюю строку ошибки целиком, без своих личных данных.
2. Читай traceback снизу вверх: последняя строка — суть.
3. Один источник на тему, не 10 вкладок.
4. Спрашивай AI так: «вот код, вот ошибка, вот что я ожидал» — а не «сделай за меня».

---

## Если застрял

- **30 минут на баг** — максимум. Дальше: спроси, запиши вопрос в дневник и иди дальше.
- Не переписывай всё с нуля из-за одной ошибки.
- Не открывай новый курс, пока не закончил текущий блок.

---

## Итоговый чеклист дня

- [ ] Git установлен, аккаунт GitHub есть
- [ ] Репо `parsers` создан, первый пуш сделан
- [ ] venv + requirements.txt
- [ ] hh API → `data/vacancies.csv`
- [ ] books.toscrape → `data/books.csv`
- [ ] README
- [ ] Демо-видео
- [ ] Дневник

---

## Завтра (воскресенье, 2,5 часа)

- 1 час: разбери свой код — убери дубли, вынеси общее в функции.
- 30 минут: регистрация на Kwork + 5 откликов на мелкие заказы.
- 1 час: план на неделю + английский (10 технических слов).

---

## Дальше по неделе

- **Понедельник** — Playwright (сайты с JS)
- **Вторник** — надёжность парсера: try/except, ретраи, задержки
- **Среда** — Google Sheets через gspread
- **Четверг** — сборка проекта: argparse, конфиг, логи
- **Пятница** — профиль на Kwork + 3 кворка
- **Суббота** — демо-видео и полировка
- **Воскресенье** — 10 откликов + план недели 3

Каждый коммит — шаг к 20к.
