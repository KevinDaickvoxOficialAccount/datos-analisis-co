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
    # quitamos omitir telefonos
    stats = {
        "omitidos_sin_documento": int(mask_no_doc.sum()),
        "duplicados_documento": int(dup_mask.sum()),
    }
    return df, df_sin_doc, df_dupes, stats

def split_and_validate_phones(df: pd.DataFrame):
    """
    - Normaliza TELEFONO a solo dígitos.
    - Si tiene 10 dígitos, se queda en TELEFONO.
    - Si tiene 7 dígitos, se mueve a TELEFONO_FIJO y TELEFONO queda vacío.
    - Si no tiene 7 ni 10, el registro se marca como inválido y se excluye del DF válido.
    Devuelve: df_valid, df_tel_invalid
    """
    if "TELEFONO" not in df.columns:
        # si no existe, todo cae como inválido por teléfono
        df_invalid = df.copy()
        df_invalid["MOTIVO_OMISION"] = "TELEFONO_INVALIDO"
        return df.iloc[0:0].copy(), df_invalid

    # Asegurar columna TELEFONO_FIJO
    if "TELEFONO_FIJO" not in df.columns:
        df["TELEFONO_FIJO"] = np.nan

    # Solo dígitos en TELEFONO
    tel = df["TELEFONO"].astype(str).str.replace(r"\D", "", regex=True)

    len10 = tel.str.len() == 10
    len7  = tel.str.len() == 7

    # Mover 7 dígitos a TELEFONO_FIJO y vaciar TELEFONO
    df.loc[len7, "TELEFONO_FIJO"] = tel[len7].values
    df.loc[len7, "TELEFONO"] = np.nan

    # Mantener 10 dígitos en TELEFONO
    df.loc[len10, "TELEFONO"] = tel[len10].values

    # Invalidar el resto
    invalid_mask = ~(len10 | len7)
    df_invalid = df[invalid_mask].copy()
    df_invalid["MOTIVO_OMISION"] = "TELEFONO_INVALIDO"

    # DF válido (solo 10 en TELEFONO o 7 en TELEFONO_FIJO)
    df_valid = df[~invalid_mask].copy()

    return df_valid, df_invalid