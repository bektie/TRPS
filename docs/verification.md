# Фактическая проверка

Локальный прогон Python, память вместо PostgreSQL. Один интеграционный тест пропущен из-за отсутствия TEST_DATABASE_URL. Покрытие рассчитано по пакету gatelog с учётом ветвей (совокупная метрика coverage, не доля только ветвей).

```text
s.........................                                               [100%]
25 passed, 1 skipped in 4.30s
Name                                    Stmts   Miss Branch BrPart  Cover
-------------------------------------------------------------------------
src/gatelog/__init__.py                     0      0      0      0   100%
src/gatelog/__main__.py                     2      2      0      0     0%
src/gatelog/adapters/__init__.py            0      0      0      0   100%
src/gatelog/adapters/async_support.py      33     23     10      2    33%
src/gatelog/adapters/memory.py             33      0      8      3    93%
src/gatelog/adapters/postgres.py           39     27      6      1    29%
src/gatelog/app.py                        123      5     24      2    95%
src/gatelog/auth.py                        26      1      6      0    97%
src/gatelog/config.py                      23      0      2      1    96%
src/gatelog/domain/__init__.py              0      0      0      0   100%
src/gatelog/domain/errors.py                3      0      6      0   100%
src/gatelog/domain/models.py               43      0     12      0   100%
src/gatelog/services/__init__.py            0      0      0      0   100%
src/gatelog/services/access.py             14      0      2      0   100%
src/gatelog/worker.py                      50     50     12      0     0%
-------------------------------------------------------------------------
TOTAL                                     389    108     88      9    71%
```

Синтаксис Python проверен compileall, синтаксис двух JS-модулей — node --check. Docker, PostgreSQL, RabbitMQ, Valkey, сборка Vue и E2E фактически не запускались.
