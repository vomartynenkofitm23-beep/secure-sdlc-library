# SAST: процес керування знахідками

1. Воркфлоу `.github/workflows/sast.yml` запускається на кожен push, pull request і вручну.
2. Кроки: регресійні тести безпеки (pytest), Bandit, Semgrep (набори p/python і p/flask), pip-audit.
3. SARIF Bandit і Semgrep завантажуються у вкладку Security -> Code scanning; текстові звіти зберігаються як артефакт `sast-reports`.
4. Тріаж: знахідка перевіряється вручну (true/false positive). Підтверджена знахідка оформлюється як Issue
   з міткою `security`, назвою `[SECURITY] <проблема> (<ризик>)`, джерелом, CWE, вимогою і терміном.
5. Терміни: Critical/High - 3 робочі дні, Medium - 14 днів, Low - у плановому релізі.
6. Виправлення - окрема гілка `fix/...` і Pull Request з `Closes #N`; злиття лише після зелених перевірок SAST.
   Кожне виправлення супроводжується регресійним тестом у `tests/test_security.py`.
7. Закриття підтверджує повторний запуск SAST на main (алерт Code scanning переходить у стан fixed).

## Результати
| Інструмент | До виправлень (run 48683356337) | Після (main) |
|---|---|---|
| Bandit | 3: B201 High, B608 Medium, B104 Medium | 0 |
| Semgrep (151 правило) | 6: tainted-sql-string, 3 правила XSS, debug-enabled, bad host | 0 |
| pip-audit | flask 3.0.3: PYSEC-2026-2151 | вразливостей немає |
| Code scanning | 9 відкритих алертів | 9 у стані fixed |
