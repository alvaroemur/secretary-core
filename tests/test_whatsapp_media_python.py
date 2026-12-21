import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from secretary.whatsapp_review import REEXEC_FLAG, media_python


class MediaPythonTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.python = self.root / 'python'
        self.python.touch()
        (self.root / '.secretary.yml').write_text(f'whatsapp_review:\n  python: {self.python}\n')

    def test_switches_only_when_decryption_is_missing_and_needed(self):
        with patch('secretary.whatsapp_review.importlib.util.find_spec', return_value=None), patch.dict('os.environ', {}, clear=True):
            self.assertEqual(media_python(self.root, 'collect', True), str(self.python))
            self.assertEqual(media_python(self.root, 'audio', False), str(self.python))
            self.assertIsNone(media_python(self.root, 'collect', False))
            self.assertIsNone(media_python(self.root, 'probe', False))
        with patch('secretary.whatsapp_review.importlib.util.find_spec', return_value=object()):
            self.assertIsNone(media_python(self.root, 'audio', False))

    def test_no_loop_after_switching(self):
        with patch('secretary.whatsapp_review.importlib.util.find_spec', return_value=None), patch.dict('os.environ', {REEXEC_FLAG: '1'}):
            self.assertIsNone(media_python(self.root, 'audio', False))


if __name__ == '__main__':
    unittest.main()
