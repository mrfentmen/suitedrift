"""Exercise package roots using temporary repositories, without executing source."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from suitedrift_select import recommend


class Monorepo(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)

    def analyze(self, sources, target):
        for path, source in sources.items():
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            Path(path).write_text(source, encoding="utf-8")
        return recommend(sources, [target])

    def test_backend_app(self):
        test = "backend/tests/test_patient.py"
        api = "backend/app/api.py"
        target = "backend/app/patient.py"
        result = self.analyze({
            test: "from app.api import simulate",
            api: "from .patient import answer",
            target: "raise RuntimeError",
        }, target)
        self.assertFalse(result["full_suite"], result)
        self.assertEqual(result["tests"], {test: [test, api, target]})

    def test_nested_src(self):
        test = "services/clinic/tests/test_visit.py"
        target = "services/clinic/src/clinic/visit.py"
        result = self.analyze({test: "import clinic.visit", target: ""}, target)
        self.assertFalse(result["full_suite"], result)
        self.assertEqual(result["tests"], {test: [test, target]})

    def test_duplicate_roots(self):
        test = "backend/tests/test_patient.py"
        target = "backend/app/patient.py"
        result = self.analyze({
            test: "import app.patient",
            target: "",
            "other/src/app/patient.py": "",
        }, target)
        self.assertTrue(result["full_suite"])
        self.assertTrue(any("Ambiguous" in reason for reason in result["reasons"]))
        self.assertIn(test, result["tests"])
