# Підсумковий аудит безпеки (11.12.2026)

## Виконання вимог
| Вимога | Статус | Доказ |
|---|---|---|
| AUTH-1 | виконано | `/account` без сесії перенаправляє на `/login`; тест test_login_with_hash |
| AUTH-2 | виконано | 5 невдалих спроб за 10 хв -> 429; тест test_login_rate_limit (PR #12) |
| STOR-1 | виконано | хеш scrypt із сіллю; тест test_passwords_are_hashed (PR #8) |
| INP-1 | виконано | параметризований запит; тест test_books_sqli_does_not_leak_passwords (PR #6) |
| OUT-1 | виконано | шаблон feedback.html; тест test_feedback_escapes_html (PR #7) |
| LOG-1 | виконано | журнал `audit`: login ok / failed / blocked без пароля (PR #8, #12) |
| CONF-1 | виконано | без SECRET_KEY застосунок не стартує (PR #8) |
| CONF-2 | виконано | заголовки безпеки, cookie HttpOnly/SameSite, debug вимкнено (PR #9) |
| CI-1 | виконано | SAST на push/PR, DAST на main |
| CI-2 | виконано | Issues #1-#5, #11 закрито через PR #6-#10, #12 |

## Закриті вразливості
R1 #1/PR #6, R2 #2/PR #7, R3-R4 #3/PR #8, R5 #4/PR #9, R7 #5/PR #10, R6 #11/PR #12.

## Ролі
- Owner - затверджує вимоги, реєстр ризиків і приймає залишковий ризик.
- Security Champion - модель загроз, тріаж знахідок SAST/DAST, створення Issues, рев'ю PR з міткою security.
- Dev - виправлення в гілках fix/*, регресійні тести безпеки.
- QA - перевіряє виправлення на тестовому стенді, повторний DAST.
- DevOps - воркфлоу CI, секрети (GitHub Secrets), образ Docker.

## Рекомендації (backlog)
1. HTTPS на зворотному проксі і `COOKIE_SECURE=1`, заголовок HSTS.
2. Секрет `SECRET_KEY` у GitHub Secrets і менеджері секретів на сервері.
3. Dependabot і сканування образу Trivy в CI, CodeQL як другий SAST-рушій.
4. Повний (active) скан ZAP на тестовому стенді раз на спринт.
5. Лічильник спроб входу в Redis при запуску кількох процесів.
6. Перегляд моделі загроз після кожної нової функції.
