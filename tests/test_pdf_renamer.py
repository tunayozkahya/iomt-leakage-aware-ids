import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / '03_pdf_adlandir.py'
spec = importlib.util.spec_from_file_location('rename_script', SCRIPT)
renamer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(renamer)


def test_pdf_manifest_dry_run_plan(tmp_path):
    p = tmp_path / 'ALKHAT~1.PDF'
    p.write_bytes(b'%PDF-1.4')
    manifest = tmp_path / 'map.csv'
    manifest.write_text('old_name,new_name\nALKHAT~1.PDF,Alkhattabi_2026_IoMT.pdf\n', encoding='utf-8')
    moves = renamer.plan(tmp_path, manifest)
    assert len(moves) == 1
    assert p.exists()  # Planlamak dosya adını değiştirmez.


def test_pdf_renamer_does_not_overwrite(tmp_path):
    (tmp_path / 'a.pdf').write_bytes(b'a')
    (tmp_path / 'b.pdf').write_bytes(b'b')
    manifest = tmp_path / 'map.csv'
    manifest.write_text('old_name,new_name\na.pdf,b.pdf\n', encoding='utf-8')
    with pytest.raises(FileExistsError):
        renamer.plan(tmp_path, manifest)
