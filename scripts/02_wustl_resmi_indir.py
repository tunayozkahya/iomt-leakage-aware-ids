#!/usr/bin/env python3
"""WUSTL-EHMS-2020 CSV'yi resmî üniversite kaynağından indir (yerel bilgisayarda).

Kullanım: python scripts/02_wustl_resmi_indir.py
Giriş/üyelik bilgisi toplamaz; orijinal dosyayı değiştirmez; var olanı ezmez.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen

URL = 'https://www.cs.wustl.edu/~jain/ehms/ftp/wustl-ehms-2020_with_attacks_categories.csv'
BASE = Path(__file__).resolve().parents[1]
DEST = BASE / 'data/wustl/wustl-ehms-2020_with_attacks_categories.csv'


def main():
    DEST.parent.mkdir(parents=True, exist_ok=True)
    if DEST.exists():
        sys.exit(f'Dosya zaten var, üzerine yazılmadı: {DEST}')
    part = DEST.with_suffix('.csv.part')
    if part.exists():
        sys.exit(f'Önceki tamamlanmamış dosya var: {part}')
    sha = hashlib.sha256()
    total = 0
    try:
        req = Request(URL, headers={'User-Agent': 'BIL718-Academic-Data-Audit/1.0'})
        with urlopen(req, timeout=90) as response, part.open('xb') as out:
            content_type = response.headers.get('Content-Type', '')
            if 'text/html' in content_type.lower():
                raise RuntimeError('CSV yerine HTML döndü; erişim/yanıtı kontrol et')
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                out.write(chunk)
                sha.update(chunk)
                total += len(chunk)
        if total < 1000:
            raise RuntimeError('Beklenenden çok küçük indirme; veri geçersiz olabilir')
        with part.open('rb') as file:
            first = file.readline(1024 * 128).decode('utf-8-sig', 'replace')
            if ',' not in first:
                raise RuntimeError('CSV başlığına benzemiyor; dosya tutulmadı')
        part.rename(DEST)
        receipt = {
            'source_url': URL, 'local_path': str(DEST), 'size_bytes': total,
            'sha256': sha.hexdigest(), 'data_inspected': False,
        }
        (DEST.parent / 'indirme_kaydi.json').write_text(json.dumps(receipt, indent=2), encoding='utf-8')
        print(json.dumps(receipt, indent=2))
    except Exception:
        # Yarım dosyayı hiç tam CSV gibi göstermeyin.
        part.unlink(missing_ok=True)
        raise


if __name__ == '__main__':
    main()
