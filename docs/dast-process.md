# DAST: процес тестування

1. Воркфлоу `.github/workflows/dast.yml` на кожен push у main запускає застосунок (waitress, 127.0.0.1:5000)
   і OWASP ZAP baseline (`zaproxy/action-baseline`, пасивне сканування з альфа-правилами `-a`).
2. HTML-, JSON- і Markdown-звіти зберігаються як артефакт `zap-report`, копії - у `reports/zap/`.
3. Локально: `make up`, далі `make zap` (образ ghcr.io/zaproxy/zaproxy:stable, звіт у `reports/zap/`).
4. Знахідки Medium і вище оформлюються як Issue за процедурою SAST; Low - за рішенням Security Champion.

## Результати
| Рівень | До виправлень (run 48683356506) | Після PR #6-#10 (run 48685173317) | Підсумок (run 48686312106) |
|---|---|---|---|
| High | 0 | 0 | 0 |
| Medium | 3 (CSP, anti-clickjacking, anti-CSRF) | 1 (anti-CSRF) | 0 |
| Low | 6 (COEP, COOP, CORP, Permissions-Policy, версія Server, X-Content-Type-Options) | 1 (версія Server) | 0 |
| Informational | 7 | 7 | 9 |

Залишок Medium/Low після першої хвилі виправлень оформлено як Issue #11 і закрито PR #12
(CSRF-токен, запуск через waitress замість dev-сервера Werkzeug). Перший запуск DAST після PR #12 завершився
помилкою: ZAP не зміг підключитися до застосунку, бо waitress 3.0.2 не підтримує параметр `--app-dir`;
виправлено PR #13. Informational-знахідки (Sec-Fetch-*, кешування статичних сторінок, Base64 у cookie сесії)
стосуються заголовків запиту браузера або є очікуваною поведінкою і прийняті як залишковий ризик.
