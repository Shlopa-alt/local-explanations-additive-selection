"""Перенос геофизических показателей направлений на район Pine Creek.

Входы (каталог pine_creek/inputs, в репозиторий не входят):
pine.npz: row, col, shape (сетка 500 м, строка 0 на юге), field_row, field_col (ячейки полей),
    magnetic, gravity (поля в полном охвате), dykes (булева маска долеритов на сетке листа),
    distances (расстояния в метрах до восстановителей, поверхности несогласия, гранитов и долеритов).
pine_reference.npz: zone_nw, zone_ne (полосы 2 км вокруг разломов каждого направления),
    zone_any (полоса вокруг всех разломов), uau (индексы ячеек с уран-золотыми проявлениями).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INPUTS = ROOT / "inputs"
RESULTS = ROOT / "results"
