"""Verifica ferramentas locais; não executa o Power Fx nem acessa o tenant."""
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from inspect_msapp import ROOT, inspect


class InspectionTests(unittest.TestCase):
    def setUp(self):
        (ROOT / '.local').mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / '.local')
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)

    def test_only_sources_are_extracted_without_modifying_package(self):
        package = self.directory / 'example.msapp'
        with ZipFile(package, 'w') as archive:
            archive.writestr('Src/BrowseScreen1.pa.yaml', 'Screens:\n  BrowseScreen1:\n    Children:\n      - BrowseGallery1:\n          Control: Gallery@2.15.0\n')
            archive.writestr('Connections/connections.json', '{"private": "do-not-extract"}')
        before = package.read_bytes()
        destination = self.directory / 'output'
        result = inspect(package, destination)
        self.assertEqual(result['status'], 'sources_extracted')
        self.assertEqual(result['sources'][0]['controls'][0]['name'], 'BrowseGallery1')
        self.assertFalse((destination / 'Connections').exists())
        self.assertEqual(package.read_bytes(), before)

    def test_legacy_package_has_explicit_status(self):
        package = self.directory / 'legacy.msapp'
        with ZipFile(package, 'w') as archive:
            archive.writestr('Controls/1.json', '{}')
        self.assertEqual(inspect(package, self.directory / 'legacy')['status'], 'no_pa_yaml_sources')

    def test_parent_path_is_rejected(self):
        package = self.directory / 'invalid.msapp'
        with ZipFile(package, 'w') as archive:
            archive.writestr('Src/../../outside.pa.yaml', 'invalid')
        with self.assertRaises(ValueError):
            inspect(package, self.directory / 'output')


if __name__ == '__main__':
    unittest.main()
