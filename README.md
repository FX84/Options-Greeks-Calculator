# Калькулятор Greeks на основе Блэка–Шоулза

## 📌 Описание проекта

**Options-Greeks-Calculator** — это универсальный Python-скрипт для расчёта теоретической цены опциона по модели Блэка–Шоулза и вычисления всех основных Greeks:

* Delta
* Gamma
* Vega
* Theta (в день)
* Rho

Скрипт `greeks.py` поддерживает работу как с единичными инструментами, так и с групповыми вычислениями через CSV. Также реализованы режимы грид-скана параметров и построение графиков Greeks. Проект предназначен для трейдеров, аналитиков и разработчиков, работающих с опционами, а также для образовательных целей.

---

## 🚀 Возможности

* Расчёт теоретической цены европейского call/put опциона.
* Вычисление всех ключевых Greeks.
* Работа в нескольких режимах:

  * **single** — расчёт для одного опциона.
  * **csv** — массовая обработка записей из CSV.
  * **grid** — грид-скан по цене базового актива и/или волатильности.
  * **plot** — построение графиков Greeks vs Цена.
* Сохранение результатов в CSV.
* Отображение результатов в консоли или в виде графиков.
* Минимальные зависимости и простой CLI-интерфейс.

---

## 📦 Установка

### 1. Клонировать репозиторий:

```bash
git clone https://github.com/FX84/Options-Greeks-Calculator.git
cd Options-Greeks-Calculator
```

### 2. Установить зависимости:

```bash
pip install -r requirements.txt
```

*(если в репозитории нет requirements.txt — зависимости можно установить вручную:)*

```bash
pip install numpy pandas scipy matplotlib
```

---

## 🧠 Использование

### 📍 Общие параметры

* `--mode` — режим работы (`single`, `csv`, `grid`, `plot`)
* `-t, --option_type` — тип опциона (`call` или `put`)
* `-S, --spot` — цена базового актива
* `-K, --strike` — цена исполнения
* `-T, --maturity` — время до экспирации (в годах)
* `-r, --rate` — безрисковая ставка (доля, например 0.03)
* `-v, --vol` — волатильность (доля, например 0.25)

---

## 🔹 Режимы работы

---

### ▶️ 1. **single** — один опцион

Пример:

```bash
python greeks.py --mode single \
  -t call -S 100 -K 105 -T 0.25 -r 0.02 -v 0.2
```

Скрипт выведет:

```
Price, Delta, Gamma, Vega, Theta, Rho
```

---

### ▶️ 2. **csv** — обработка таблицы

Входной CSV должен содержать столбцы:

```
option_type, S, K, T, r, sigma
```

Запуск:

```bash
python greeks.py --mode csv -i options.csv -o options_with_greeks.csv
```

На выходе будет CSV с добавленными колонками:

```
price, delta, gamma, vega, theta, rho
```

---

### ▶️ 3. **grid** — грид-скан

#### Сканирование по цене:

```bash
python greeks.py --mode grid \
  -t put -S 100 -K 100 -T 0.5 -r 0.01 -v 0.25 \
  --spot_min 50 --spot_max 150 --spot_steps 50 \
  -o grid_output.csv
```

#### Сканирование по волатильности:

```bash
python greeks.py --mode grid \
  -t call -S 100 -K 100 -T 1 -r 0.03 \
  --vol_min 0.1 --vol_max 0.5 --vol_steps 40 \
  -o vol_grid.csv
```

---

### ▶️ 4. **plot** — построение графиков Greeks

```bash
python greeks.py --mode plot \
  -t call \
  -S 100 -K 100 -T 1.0 -r 0.03 -v 0.2 \
  --spot_min 50 --spot_max 150 --spot_steps 100 \
  --show_greeks delta gamma vega theta rho \
  --show_price \
  --save greeks_plot.png
```

---

## 📜 Лицензия

Проект распространяется по лицензии **MIT**. Вы можете свободно использовать, модифицировать и распространять код в любых целях.
