"""Saf Python ile veri sızıntısı odaklı CSV yardımcıları.

Bu modüldeki şüpheli sütun taraması yalnız ad temelli UYARIDIR;
özellik ile etiket arasındaki gerçek sızıntının kanıtı değildir.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Mapping, Sequence

# Özellikle Rahaman ve Tawfik kaynaklarında tartışılan kimlik/oturum ipuçları.
# Bu liste otomatik özellik eleme listesi değildir.
IDENTIFIER_PATTERNS = (
    r"mac", r"\bip\b", r"ip[_ -]?(src|dst|source|dest|address)",
    r"device", r"session", r"identifier", r"identificador",
    r"timestamp", r"time", r"\biat\b", r"flow[_ -]?id",
    r"source", r"destination", r"capture", r"scenario", r"attack[_ -]?id",
)


def canonical_feature_columns(columns: Sequence[str], label_column: str) -> list[str]:
    """CSV sütun sıralamasından bağımsız, isim bazlı özellik sırası."""
    if label_column not in columns:
        raise ValueError(f"Etiket sütunu yok: {label_column!r}")
    if len(set(columns)) != len(columns):
        raise ValueError("Yinelenen sütun adları var; CSV güvenle okunamaz.")
    return sorted((c for c in columns if c != label_column), key=lambda s: (s.casefold(), s))


def normalized_row_hash(row: Mapping[str, object], columns: Sequence[str]) -> str:
    """Belirtilen sütunların ham metin değerlerinden deterministik SHA-256.

    Ön işleme/ondalık sayı dönüştürmesi YAPILMAZ: 1 ve 1.0 farklıdır.
    Sütun listesi çağıran tarafta kanonik tutulmalıdır.
    """
    payload = json.dumps([row.get(c, "") for c in columns], ensure_ascii=False,
                         separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def group_identifier(row: Mapping[str, str], columns: Sequence[str]) -> str | None:
    """Grupları ayraç kaynaklı anahtar çakışması olmadan kodlar."""
    if not columns:
        return None
    values = [row.get(c, "").strip() for c in columns]
    if any(not value for value in values):
        return None  # Eksik grup kimliği ile çakışma ölçümü yapılamaz.
    return json.dumps(values, ensure_ascii=False, separators=(",", ":"))


def suspect_columns(columns: Sequence[str]) -> list[str]:
    return [name for name in columns
            if any(re.search(pat, name.casefold()) for pat in IDENTIFIER_PATTERNS)]


def find_csv_files(path: Path) -> list[Path]:
    if not path.exists() or not path.is_dir():
        raise FileNotFoundError(f"CSV klasörü yok: {path}")
    return sorted(p for p in path.rglob("*") if p.is_file() and p.suffix.lower() == ".csv")


def sha256_file(path: Path, buffer_size: int = 1024 * 1024) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(buffer_size), b""):
            sha.update(chunk)
    return sha.hexdigest()
