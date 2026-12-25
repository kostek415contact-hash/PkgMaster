import importlib, pkgutil, subprocess, sys, unittest
import pkgmaster

def modules(prefix):
    return [m.name for m in pkgutil.walk_packages(pkgmaster.__path__, "pkgmaster.")
            if m.name.startswith(prefix) and not m.name.endswith("__main__")]

class StructureTest(unittest.TestCase):
    def test_every_module_imports(self):
        for name in modules("pkgmaster."):
            importlib.import_module(name)

    def test_core_never_loads_qt(self):
        code = "import sys, importlib\n" + "".join(f"importlib.import_module('{n}')\n" for n in modules("pkgmaster.core"))
        code += "sys.exit(any(m.startswith('PyQt6') for m in sys.modules))"
        self.assertEqual(subprocess.run([sys.executable, "-c", code]).returncode, 0)
