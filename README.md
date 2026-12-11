# Secure SDLC: бібліотечний каталог (Flask)

Навчальний проєкт до практичної роботи «Інтеграція безпеки в SDLC». Модель розробки - DevSecOps:
вимоги безпеки і модель загроз на старті, SAST на кожен push і pull request, DAST (OWASP ZAP) на гілці main,
виправлення через Issue і Pull Request.

Застосунок: пошук книг (`/books`), відгук (`/feedback`), вхід читача (`/login`), кабінет з виданими книгами (`/account`), SQLite.
Початкова версія містить навмисні вразливості (див. `docs/risk-register.csv`).

## Запуск
```
python -m venv .venv
.venv\Scripts\activate          # Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/db.py
flask --app src/app.py run
```
Або в Docker: `docker compose up -d --build`, далі http://127.0.0.1:5000.

## Структура
- `src/` - код застосунку
- `docs/` - вимоги безпеки, модель загроз, реєстр ризиків, процеси SAST і DAST, підсумковий аудит
- `.github/workflows/` - `sast.yml` (Bandit, Semgrep, pip-audit, SARIF у Code scanning), `dast.yml` (ZAP baseline)
- `reports/` - локальні звіти сканерів
- `tests/` - регресійні тести безпеки
