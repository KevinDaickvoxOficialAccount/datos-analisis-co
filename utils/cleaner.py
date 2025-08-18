import pandas as pd
import numpy as np
import re

def strip_accents(s: str) -> str:
    return str(s).translate(str.maketrans("áéíóúÁÉÍÓÚñÑ", "aeiouAEIOUnN"))

def norm_key(s: str) -> str:
    s = strip_accents(s).strip()
    s = re.sub(r"[\s_\-]+", "", s)
    return s.lower()

def to_iso(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, errors="coerce", dayfirst=True).dt.strftime("%Y-%m-%d")

def normalize_doc(s):
    if s is None or (isinstance(s, float) and pd.isna(s)): return np.nan
    s = re.sub(r"\D", "", str(s))
    s = s.lstrip("0")
    return s if s else np.nan

def clean_phone(s):
    if s is None or (isinstance(s, float) and pd.isna(s)): return np.nan
    s = re.sub(r"\D", "", str(s))
    return s if len(s) >= 7 else np.nan

def drop_and_dedupe(df: pd.DataFrame):
    # omitir sin documento
    mask_no_doc = df["DOCUMENTO"].isna() | (df["DOCUMENTO"].astype(str).str.strip()=="")
    df_sin_doc = df[mask_no_doc].copy()
    df = df[~mask_no_doc]
    # duplicados por documento
    dup_mask = df["DOCUMENTO"].duplicated(keep="first")
    df_dupes = df[dup_mask].copy()
    df = df[~dup_mask]
    # omitir sin telefono
    mask_no_tel = df["TELEFONO"].isna() | (df["TELEFONO"].astype(str).str.strip()=="")
    df_sin_tel = df[mask_no_tel].copy()
    df = df[~mask_no_tel]
    stats = {
        "omitidos_sin_documento": int(mask_no_doc.sum()),
        "duplicados_documento": int(dup_mask.sum()),
        "omitidos_sin_telefono": int(mask_no_tel.sum())
    }
    return df, df_sin_doc, df_dupes, df_sin_tel, stats
