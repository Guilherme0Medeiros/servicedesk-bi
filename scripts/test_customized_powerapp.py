"""Checagens estruturais do código gerado; não são compilação Power Apps."""
import re
import unittest
from pathlib import Path

from customize_exported_powerapp import ROOT, block, node, properties


class GeneratedScreenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (ROOT / 'powerapps/generated/ServiceDesk.paste.yaml').read_text(encoding='utf-8')

    def test_control_names_are_unique(self):
        names = re.findall(r'^\s*- ([^:\n]+):$', self.text, re.M)
        self.assertEqual(len(names), len(set(names)))
        for name in ['ScreenContainer1', 'Form1', 'RecordsGallery1', 'SdFilterStatus', 'SdFilterPriority', 'SdStatus']:
            self.assertIn(name, names)

    def test_form_has_nine_business_fields_and_no_system_inputs(self):
        form = block(self.text, 'Form1')
        fields = re.findall(r'DataField: (?:\|-\n\s*)?="([^"]+)"', form)
        self.assertEqual(set(fields), {'Title', 'Description', 'Requester', 'Department', 'Category', 'Priority', 'Status', 'AssignedTo', 'ResolvedAt'})
        self.assertEqual(len(fields), 9)
        self.assertNotIn('SourceID', fields)
        self.assertNotIn('SourceCreated', fields)
        self.assertNotIn('Anexos_DataCard1', form)

    def test_choice_values_come_from_sharepoint(self):
        for field in ['Department', 'Category', 'Priority', 'Status']:
            self.assertIn(f'Choices([@Tickets].{field})', block(self.text, 'Sd' + field))

    def test_uses_actual_names_and_lifecycle(self):
        self.assertNotIn('BrowseGallery1', self.text)
        self.assertNotIn('EditForm1', self.text)
        self.assertIn('Coalesce(RecordsGallery1.Selected.ResolvedAt, Now())', self.text)
        self.assertIn('Form1.Mode = FormMode.New, Blank()', self.text)
        self.assertIn("StartsWith('Título', SearchInput1.Text)", self.text)
        self.assertIn("Coalesce(ThisItem.SourceCreated, ThisItem.'Criado')", self.text)

    def test_old_system_metadata_is_not_displayed(self):
        self.assertNotIn("'Criado por'.Claims", self.text)
        self.assertNotIn('ID de Ativo de Conformidade', self.text)
        self.assertNotIn('sharepoint.com', self.text)

    def test_property_edit_preserves_neighbors(self):
        original = node('Example', 'Label@2.5.1', {'Text':'"a: b"', 'Color':'Color.White'})
        changed = properties(original, 'Example', {'Text':'"novo"'})
        self.assertIn('="novo"', changed)
        self.assertIn('=Color.White', changed)
        self.assertNotIn('a: b', changed)

    def test_declared_sd_references(self):
        declared = set(re.findall(r'^\s*- (Sd\w+):$', self.text, re.M))
        referenced = set(re.findall(r'\b(Sd\w+)\.', self.text))
        self.assertTrue(referenced <= declared, referenced - declared)

    def test_no_rejected_schema_properties(self):
        # PA2108 reportado pelo Studio real: Value não é propriedade de dropdown
        # no schema de colagem, e AutoLayout não aceita DisplayMode.
        for name in ['SdFilterStatus', 'SdFilterPriority', 'SdDepartment', 'SdCategory', 'SdPriority', 'SdStatus']:
            control = block(self.text, name)
            self.assertNotRegex(control, r'(?m)^      Value:')
            self.assertIn('Items:', control)
        filters = block(self.text, 'SdFilters').split('    Children:')[0]
        self.assertNotIn('DisplayMode:', filters)
        self.assertIn('SdStatus.Selected.Value', self.text)

    def test_no_readback_of_form_item_or_ambiguous_choice_defaults(self):
        self.assertNotIn('Form1.Item', self.text)
        self.assertNotIn('Parent.Default.Value', self.text)
        for name in ['EditIconButton1', 'DeleteIconButton1']:
            self.assertIn('selectedRecord: RecordsGallery1.Selected', block(self.text, name))
        for field in ['Department', 'Category', 'Priority', 'Status']:
            self.assertIn(f'RecordsGallery1.Selected.{field}.Value', block(self.text, 'Sd' + field))


if __name__ == '__main__':
    unittest.main()
