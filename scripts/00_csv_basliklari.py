#!/usr/bin/env python3
"""CSV dosyalarının başlığını görerek gerçek etiket/grup sütununu saptar.

Ham satır değerlerini yazdırmaz; veriyi veya modeli değiştirmez.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description='CSV dosyalarındaki sütun başlıklarını listele')
    parser.add_argument('--data-dir', required=True, type=Path)
    args = parser.parse_args()
    if not args.data_dir.is_dir():
        parser.error(f'Klasör bulunamadı: {args.data_dir}')
    files = sorted(p for p in args.data_dir.rglob('*') if p.is_file() and p.suffix.lower() == '.csv')
    if not files:
        parser.error('Belirtilen klasörde CSV bulunamadı.')
    for path in files:
        with path.open('r', encoding='utf-8-sig', newline='') as stream:
            cols = next(csv.reader(stream), None)
        print(json.dumps({'file': str(path), 'columns': cols}, ensure_ascii=False))


if __name__ == '__main__':
    main()
