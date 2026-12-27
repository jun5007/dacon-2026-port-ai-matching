import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path
from scripts.build_submission import build
from scripts.verify_submission import verify, EXPECTED_MEMBERS

class ArchiveIntegrityTests(unittest.TestCase):
    def test_extra_and_duplicate_members_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            for extra in ("../unexpected.py","script.py"):
                path=Path(tmp)/"test.zip"
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore",UserWarning)
                    with zipfile.ZipFile(path,"w") as z:
                        for name in EXPECTED_MEMBERS:
                            z.writestr(name,"")
                        z.writestr(extra,"")
                with self.subTest(extra=extra), self.assertRaisesRegex(RuntimeError,"Unexpected|Duplicate"):
                    verify(path,None,None)

    def test_same_input_output_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"input.zip"
            path.write_bytes(b"original")
            with self.assertRaises(ValueError):
                build(path,path)
            self.assertEqual(path.read_bytes(),b"original")
