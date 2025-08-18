# utils/transformer.py

import pandas as pd
import numpy as np
from .cleaner import norm_key, normalize_doc, clean_phone, to_iso

def map_and_order(df: pd.DataFrame,
                  column_map: dict,
                  drop_source_cols: list,
                  dest_cols: list,
                  order_final: list):
    """
    - Normaliza encabezados del DF para hacer matching robusto (sin acentos, sin espacios/guiones, minúsculas)
    - Renombra columnas según column_map (origen -> destino)
    - Elimina columnas de drop_source_cols (solo si no fueron mapeadas)
    - Crea columnas faltantes de dest_cols
    - Normaliza DOCUMENTO/TELEFONO/FECHAS
    - NO completa GESTION ni OBSERVACIONES_DIGITADOR (quedan como vengan o vacías)
    - Devuelve df reordenado y la lista de columnas originales (para logging)
    """

    # Guardamos encabezados tal como llegaron (para el log)
    columnas_origen = list(df.columns)

    # 1) Normalizar encabezados para matching interno
    df.columns = [norm_key(c) for c in df.columns]

    # Construimos índices normalizados de map y drop
    norm_map = {norm_key(k): v for k, v in column_map.items()}
    norm_drop = {norm_key(c) for c in drop_source_cols}

    # 2) Renombrar columnas a destino (según map)
    rename_to_dest = {c: norm_map[c] for c in df.columns if c in norm_map}
    df = df.rename(columns=rename_to_dest)

    # 3) Eliminar columnas NO mapeadas que estén en drop
    cols_to_drop = [c for c in df.columns if (c in norm_drop and c not in rename_to_dest)]
    if cols_to_drop:
        df = df.drop(columns=cols_to_drop, errors="ignore")

    # 4) Asegurar todas las columnas destino (crear vacías si faltan)
    for col in dest_cols:
        if col not in df.columns:
            df[col] = np.nan

    # 5) Normalizaciones de valores
    # Documento y teléfonos principales/adicionales
    df["DOCUMENTO"] = df["DOCUMENTO"].apply(normalize_doc)
    df["TELEFONO"]  = df["TELEFONO"].apply(clean_phone)
    for c in ["TELEFONO_ADICIONAL_A", "TELEFONO_ADICIONAL_B"]:
        if c in df.columns:
            df[c] = df[c].apply(clean_phone)

    # Fechas a ISO (YYYY-MM-DD)
    for c in ["FECHA_GESTION", "FECHA_DIGITADOR"]:
        if c in df.columns:
            df[c] = to_iso(df[c])

    # Columnas nuevas se dejan como estén (si no existían ya están como NaN por el paso 4)
    # - DATOS_PERSONALES
    # - OBSERVACIONES_DIGITADOR
    # - GESTION (no la completamos con RADICADO por tu indicación)

    # 6) Reordenar a orden final (fill_value NaN si falta alguna)
    df = df[[col for col in order_final]]

    return df, columnas_origen
