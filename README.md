# Локальные объяснения аддитивной ранговой модели отбора

Код к статье «Локальные объяснения аддитивной ранговой модели отбора: достижимость порога и устойчивость к выбору весов» (А. Балтаджи, Г. Э. Стаценко, Ю. В. Трофимов). Подробные результаты приведены в [docs/ANABAR_GGK200.md](docs/ANABAR_GGK200.md) и [docs/PINE_CREEK.md](docs/PINE_CREEK.md).

| Пакет | Содержание |
|---|---|
| [xai_selection](xai_selection) | Ранговая близость к объектам, четыре оценки весов без целевой переменной (CRITIC, информационная уникальность, кластеры с бустингом и перестановочной важностью, радиус вариограммы), разложение балла на вклады и наибольший прирост на шкале наблюдаемых значений. Составные показатели направлений по магнитному и гравитационному полям, циклические сдвиги и интервалы по пространственным блокам |
| [ggk200](ggk200) | Оцифровка листа R-48-XI,XII Государственной геологической карты масштаба 1 : 200 000, пять слоёв на сетке 500 м, веса, локальные объяснения, розыгрыши Дирихле, таблицы и рисунки 1–13 статьи |
| [pine_creek](pine_creek) | Перенос показателей направлений на район Pine Creek и их влияние на попадания уран-золотых проявлений |

Проверено под Python 3.13. Зависимости: `py -m pip install -r requirements.txt`.

## Лист R-48-XI,XII

Нужен привязанный скан листа R-48-XI,XII (р. Балыга-Суох) из электронной библиотеки geokniga.org, файл `r-48-xixiigeologicheskayakarta.tif`. Скан в репозиторий не входит. Его можно положить в `ggk200/inputs/` или указать путь через `--scan`:

```powershell
py -m ggk200 --scan путь\к\r-48-xixiigeologicheskayakarta.tif
```

| Этап | Что делает | Результат |
|---|---|---|
| `digitize_faults` | Разломы со скана преобразованием Хафа | `ggk200/inputs/faults.gpkg` |
| `prepare` | Классы пород по цвету, маска рифея, пять слоёв объектов, расстояния на сетке 500 м | `anabar_ggk.npz`, `objects.npz` |
| `analysis` | Веса четырьмя способами, разложение балла, розыгрыши Дирихле, локальный пример, чувствительность | `result.json`, `result.npz`, таблицы CSV |
| `figures`, `schemes` | Рисунки результатов и схемы методов | `ggk200/results/figures/fig01.png` … `fig13.png` |

Результаты всех этапов сохранены в `ggk200/results/`. Этапы после `prepare` работают без скана: `py -m ggk200 --stage analysis figures schemes`. Расчёт занимает около четырёх минут.

## Pine Creek

```powershell
py -m pine_creek --data pine_creek\inputs --out pine_creek\results
```

Подготовленные массивы `pine.npz` и `pine_reference.npz` в репозиторий не входят, их формат описан в [pine_creek/__init__.py](pine_creek/__init__.py). Поля взяты из компиляции DIP046, геологические слои, трассы разломов и рудопроявления из пакета ON47. Полосы вдоль разломов имеют ширину 2 км с каждой стороны.

## Данные

- Геологическая карта СССР масштаба 1 : 200 000, Анабарская серия, лист R-48-XI,XII (р. Балыга-Суох). Авторы Ю. П. Куликов, В. Г. Втюрин, В. М. Голубев, редактор Б. Г. Лопатин. Ленинград, ВСЕГЕИ, 1985.
- Compilation of geophysical data in the broader Pine Creek region, Northern Territory. Digital Information Package DIP046. Northern Territory Geological Survey, 2026. https://geoscience.nt.gov.au/web/handle/1/94621. Лицензия [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), © Northern Territory of Australia (Northern Territory Geological Survey).
- Wyborn L. A. I., Ratajkoski M., Thost D. Pine Creek Metallogenic GIS package 1:500 000 scale (ON47), version 1.2. Australian Geological Survey Organisation, 1998. https://pid.geoscience.gov.au/dataset/ga/21913. Лицензия [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), © Commonwealth of Australia (Geoscience Australia).
