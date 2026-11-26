#!/usr/bin/env python3
"""PDF'leri kullanıcının doğruladığı old_name,new_name manifestiyle yeniden adlandır.

Varsayılan davranış: SADECE ÖN İZLEME. Gerçek yeniden adlandırma için --apply.
CSV başlıkları: old_name,new_name. PDF içeriklerine müdahale etmez.
"""
import argparse
import csv
from pathlib import Path


def plan(folder: Path, mapping: Path):
    rows = list(csv.DictReader(mapping.open('r', encoding='utf-8-sig', newline='')))
    if not rows or not {'old_name', 'new_name'}.issubset(rows[0]):
        raise ValueError('Manifest old_name,new_name sütunları içermeli')
    moves = []
    target_names = set()
    for row in rows:
        old, new = row['old_name'].strip(), row['new_name'].strip()
        if Path(old).name != old or Path(new).name != new:
            raise ValueError('Sadece dosya adlarına izin verilir; dizin yok')
        if not old.lower().endswith('.pdf') or not new.lower().endswith('.pdf'):
            raise ValueError('Yalnız PDF dosyaları yeniden adlandırılır')
        src, dst = folder / old, folder / new
        if not src.is_file():
            raise FileNotFoundError(src)
        if dst.exists() and src != dst:
            raise FileExistsError(f'Hedef zaten var: {dst}')
        if new.casefold() in target_names:
            raise ValueError(f'Tekrarlanan hedef: {new}')
        target_names.add(new.casefold())
        moves.append((src, dst))
    return moves


def main():
    p = argparse.ArgumentParser(description='Makale PDF dosyası yeniden adlandırma — ön izleme varsayılan')
    p.add_argument('--pdf-dir', type=Path, required=True)
    p.add_argument('--manifest', type=Path, required=True)
    p.add_argument('--apply', action='store_true', help='Ön izleme yerine yeniden adlandır')
    args = p.parse_args()
    for old, new in plan(args.pdf_dir, args.manifest):
        print(f'{old.name}  =>  {new.name}')
        if args.apply and old != new:
            old.rename(new)
    print('İşlem:', 'UYGULANDI' if args.apply else 'SADECE ÖN İZLEME')


if __name__ == '__main__':
    main()
