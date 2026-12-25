import unittest
from PyQt6.QtCore import Qt
from pkgmaster.ui.model import PackageModel
from pkgmaster.core.scanner import Package as P

class ModelTest(unittest.TestCase):
    def test_filter_sort_and_picks(self):
        m = PackageModel()
        m.load([P("b", "rpm", size=1), P("a", "rpm", size=5), P("kernel", "rpm", rating="system")])
        check = Qt.ItemDataRole.CheckStateRole
        self.assertTrue(m.setData(m.index(0, 0), Qt.CheckState.Checked.value, check))
        self.assertFalse(m.setData(m.index(2, 0), Qt.CheckState.Checked.value, check))   # protected
        m.sort(2, Qt.SortOrder.DescendingOrder)
        self.assertEqual(m.rows[0].name, "a")
        m.filter(lambda p: p.name == "b")
        self.assertEqual(([p.name for p in m.rows], [p.name for p in m.checked()]), (["b"], ["a"]))
        m.load([P("b", "rpm")])
        self.assertEqual(m.checked(), [])
