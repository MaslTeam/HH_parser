# План на сегодня — суббота

**Обновлено 18.12.2026:** API hh.ru закрыт для анонимных запросов — нужна регистрация приложения (проверка до 15 рабочих дней). Блок 3 заменён на открытый API «Работа России» (trudvsem).

**Цель дня:** два рабочих скрипта на GitHub, которые не стыдно показать. Не «поучиться», а произвести результат.

**Время:** ~4,5–5 часов. Если меньше — иди по блокам по порядку, сколько успеешь.

**Что должно быть в конце:**

- [ ] Репозиторий `parser` на GitHub (уже создан, 3 коммита — дожать)
- [ ] `scripts/vacancies.py` — открытый API «Работа России» → CSV
- [ ] `scripts/books.py` — парсинг сайта с пагинацией → CSV
- [ ] README с примерами запуска
- [ ] Запись в дневнике: что понял, что непонятно

---

## Блок 0. Проверка окружения (10 минут)

Уже сделано: проект `parser` создан, `.venv` стоит, `requests` установлен, Git работает.

Создай папку для данных, если её нет:

```powershell
cd $HOME\Desktop\parser
mkdir data -Force
```

---

## Блок 1. Git и GitHub (сделано)

Ты уже сделал: `first commit`, `Create README.md`, `structure`. Хорошо.

Правило на сегодня: после каждого рабочего скрипта — коммит.

```powershell
git add .
git commit -m "feat: vacancies api parser"
git push
```

**Если непонятно:** https://learngitbranching.js.org/?locale=ru_RU — уровни 1–2. Справочник: https://git-scm.com/book/ru/v2

---

## Блок 2. Окружение проекта (сделано)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install requests beautifulsoup4
pip freeze > requirements.txt
```

Структура проекта:

```
parser/
├── .venv/
├── data/
├── scripts/
│   ├── vacancies.py
│   └── books.py
├── .gitignore
├── README.md
└── requirements.txt
```

---

## Блок 3. Открытый API вакансий → CSV (70 минут)

> **Важно (проверено 18.12.2026).** `https://api.hh.ru/vacancies` анонимно отдаёт `403` с любым User-Agent. В документации у «Поиска по вакансиям» стоят бейджи `client` и `employer`, то есть нужна авторизация приложения: регистрация на https://dev.hh.ru, заявка рассматривается **до 15 рабочих дней**, и её могут отклонить. Для учебного проекта это тупик — поэтому берём другой источник.

**Открытые данные «Работа России»** — без ключа, без регистрации, легально.

Что прочитать (15 минут, не больше):

- https://trudvsem.ru/opendata/api — описание API
- https://opendata.trudvsem.ru/api/v1/vacancies?text=python&limit=1 — открой в браузере, посмотри ответ

Запрос:

```
GET https://opendata.trudvsem.ru/api/v1/vacancies?text=python&limit=20&offset=0
```

Параметры:

- `text` — поиск
- `limit` — сколько записей
- `offset` — сдвиг для пагинации (0, 20, 40, ...)

Где лежат данные: `results.vacancies[].vacancy` (ответ вложенный — не `items`!).

Поля:

- `job-name` — название вакансии
- `company.name` — компания
- `region.name` — регион
- `salary` — строка вида «от 100000»
- `salary_min`, `salary_max` — числа (могут быть `null`)
- `vac_url` — ссылка
- `creation-date` — дата

Рабочий скелет:

```python
import csv
import requests

URL = "https://opendata.trudvsem.ru/api/v1/vacancies"
HEADERS = {"User-Agent": "parser-learning/1.0"}

with open("data/vacancies.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["name", "company", "region", "salary_from", "salary_to", "url"])

    for offset in (0, 20, 40):
        r = requests.get(
            URL,
            params={"text": "python", "limit": 20, "offset": offset},
            headers=HEADERS,
            timeout=15,
        )
        r.raise_for_status()
        data = r.json()
        print("offset", offset, "всего найдено:", data["meta"]["total"])

        for item in data["results"]["vacancies"]:
            v = item["vacancy"]
            writer.writerow([
                v.get("job-name"),
                (v.get("company") or {}).get("name"),
                (v.get("region") or {}).get("name"),
                v.get("salary_min"),
                v.get("salary_max"),
                v.get("vac_url"),
            ])
```

Задача по шагам:

1. Запусти скелет, убедись, что `data/vacancies.csv` появился.
2. Проверь число строк: `Import-Csv data\vacancies.csv | Measure-Object` → должно быть 60.
3. Открой CSV в Excel — кириллица должна читаться без кракозябр.
4. Допиши вывод 5 вакансий в консоль (название + компания + зарплата).

**Готово, если:** 60 строк в CSV и всё читается.

**Если застрял:** traceback снизу вверх; `KeyError` → `.get()`; `403/400` → проверь `User-Agent`; пусто → проверь `text`.

**Если всё же нужен hh:** регистрируй приложение на https://dev.hh.ru, но это отдельная задача на 2–3 недели, не на сегодня. Не жди её — делай trudvsem.

---

## Блок 4. Парсинг HTML с пагинацией (70 минут)

Тренировочный сайт, созданный специально для обучения: https://books.toscrape.com

Задача (файл `scripts/books.py` сейчас пустой):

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

1. README: что делает, как запустить, пример вывода (5–10 строк). Сейчас там только `parser` — перепиши.
2. Коммит и пуш:

```powershell
git add .
git commit -m "feat: vacancies api + books parser"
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

- https://trudvsem.ru/opendata/api — открытые данные «Работа России» (без ключа)
- https://opendata.trudvsem.ru/api/v1/vacancies — сам API
- https://dev.hh.ru — hh (только с регистрацией приложения, до 15 рабочих дней)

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

- [x] Git установлен, репозиторий создан, первые коммиты есть
- [ ] venv + requirements.txt (проверь, что `requirements.txt` создан)
- [ ] `data/vacancies.csv` — 60 строк через открытый API
- [ ] `data/books.csv` — 60 книг
- [ ] README с примерами запуска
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
