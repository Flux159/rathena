"""Run the generator against a small text table, without any client files."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class GradeBonusTest(unittest.TestCase):
    def test_grade_section_after_set(self):
        # As on Heretic Mage Boots, the last card set precedes the item's
        # grade section. An inline grade condition can still belong to a set.
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'itemInfo.lua'
            items = Path(tmp) / 'items.yml'
            combos = Path(tmp) / 'combos.yml'
            source.write_text('''
                tbl = {
                    [470468] = {
                        identifiedDisplayName = "Test Shoes",
                        identifiedDescriptionName = {
                            "Type: Shoes", "Armor Level: 2",
                            "Set Bonus:", "Test Shoes", "Weakened Fenrir Card", "",
                            "INT + 1", "[Grade D] DEX + 2", "------------",
                            "[Grade Bonus]", "[Grade B] INT + 3",
                            "[Grade A] Removes Gemstone requirements for skill usage."
                        }
                    }
                }
            ''', encoding='utf-8')
            subprocess.run([sys.executable, str(Path(__file__).with_name('generate.py')),
                            '--iro', str(source), '--out', str(items), '--out-combos', str(combos)],
                           check=True, capture_output=True)
            item = items.read_text(encoding='utf-8')
            combo = combos.read_text(encoding='utf-8')
        self.assertIn('bonus bInt,1;', combo)
        self.assertIn('if (getenchantgrade(EQI_SHOES) >= ENCHANTGRADE_D) {\n        bonus bDex,2;', combo)
        self.assertNotIn('ENCHANTGRADE_D', item)
        self.assertIn('if (getenchantgrade() >= ENCHANTGRADE_B) {\n        bonus bInt,3;', item)
        self.assertIn('if (getenchantgrade() >= ENCHANTGRADE_A) {\n        bonus bNoGemStone;', item)
        self.assertNotIn('ENCHANTGRADE_B', combo)
        self.assertNotIn('ENCHANTGRADE_A', combo)


if __name__ == '__main__':
    unittest.main()
