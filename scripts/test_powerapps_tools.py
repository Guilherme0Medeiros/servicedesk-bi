"""Verifica ferramentas locais; não executa o Power Fx nem acessa o tenant."""
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from build_powerapps_formulas import FORMULAS, ROOT, localize
from inspect_msapp import inspect


class FormulaTests(unittest.TestCase):
    def test_separators_preserve_literals(self):
        self.assertEqual(localize('Notify("a,b;c", NotificationType.Success); Refresh(Tickets)'),
                         'Notify("a,b;c"; NotificationType.Success);; Refresh(Tickets)')

    def test_escaped_quotes(self):
        self.assertEqual(localize('If(true, "Ele disse ""sim,não;""", "")'),
                         'If(true; "Ele disse ""sim,não;"""; "")')

    def test_unterminated_literal_is_rejected(self):
        with self.assertRaises(ValueError):
            localize('Notify("aberto,')

    def test_targets_are_unique_and_lifecycle_present(self):
        targets = [(control, prop) for control, prop, _ in FORMULAS]
        self.assertEqual(len(targets), len(set(targets)))
        formulas = {(control, prop): formula for control, prop, formula in FORMULAS}
        self.assertIn('Coalesce(EditForm1.Item.ResolvedAt, Now())', formulas['ResolvedAt_DataCard', 'Update'])
        self.assertIn('Blank()', formulas['ResolvedAt_DataCard', 'Update'])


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
