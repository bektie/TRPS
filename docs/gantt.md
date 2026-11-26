# Диаграмма Ганта (относительный учебный план)
```mermaid
gantt
 dateFormat YYYY-MM-DD
 axisFormat %d.%m
 section Проектирование
 M01 :a, 2026-09-01, 14d
 M03–06 :b, after a, 21d
 section Реализация
 M07–08 :c, after b, 14d
 M09–11 :d, after c, 21d
 M12–13 :e, after d, 21d
 M15 :f, after e, 14d
 Демонстрация :milestone, after f, 0d
 Буфер :g, after f, 7d
```
Даты — условная сетка семестра, не фактические даты сдачи.
