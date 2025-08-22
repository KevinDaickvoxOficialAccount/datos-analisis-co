# utils/logger.py
from pathlib import Path
from datetime import datetime
import pandas as pd

def save_diagnostics(df_sin_doc, df_dupes, df_tel_invalid, base_name: str, DIAG: Path):
    """Guarda un único archivo de omitidos y, si existen, uno de duplicados."""
    created = {}
    frames = []

    if df_sin_doc is not None and not df_sin_doc.empty:
        d = df_sin_doc.copy()
        if "MOTIVO_OMISION" not in d.columns:
            d["MOTIVO_OMISION"] = "SIN_DOCUMENTO"
        frames.append(d)

    if df_tel_invalid is not None and not df_tel_invalid.empty:
        frames.append(df_tel_invalid)  # ya trae MOTIVO_OMISION=TELEFONO_INVALIDO

    if df_dupes is not None and not df_dupes.empty:
        dup_path = DIAG / f"{base_name}_duplicados.xlsx"
        d = df_dupes.copy()
        if "MOTIVO_OMISION" not in d.columns:
            d["MOTIVO_OMISION"] = "DUPLICADO_DOCUMENTO"
        d.to_excel(dup_path, index=False)
        created["duplicados"] = str(dup_path)
        frames.append(d)

    if frames:
        omit_path = DIAG / f"{base_name}_omitidos.xlsx"
        pd.concat(frames, axis=0, ignore_index=True).to_excel(omit_path, index=False)
        created["omitidos"] = str(omit_path)

    return created

def write_report(archivo_name: str, base_name: str, rutas: dict, stats: dict, LOGS: Path, _columnas_origen_ignored):
    """Escribe SOLO el LOG_PROCESOS.txt legible (una entrada por ejecución)."""
    total_inicial       = int(stats.get("total_inicial", 0) or 0)
    final_para_carga    = int(stats.get("final_para_carga", 0) or 0)
    omitidos_sin_doc    = int(stats.get("omitidos_sin_documento", 0) or 0)
    duplicados_doc      = int(stats.get("duplicados_documento", 0) or 0)
    omitidos_tel_inv    = int(stats.get("omitidos_telefono_invalido", 0) or 0)

    legible = (
        f"===== Resumen de procesamiento ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')}) =====\n"
        f"Archivo de entrada : {archivo_name}\n"
        f"ID de ejecución    : {base_name}\n"
        f"Registros          : {total_inicial} → {final_para_carga}\n"
        f"Omitidos           : sin documento={omitidos_sin_doc} | teléfono inválido={omitidos_tel_inv} | duplicados doc={duplicados_doc}\n"
        f"Salidas            : XLSX={rutas.get('salida_xlsx','-')}\n"
        f"                     CSV={rutas.get('salida_csv','-')}\n"
        f"Diagnósticos       : Omitidos={rutas.get('omitidos','-')} | Duplicados={rutas.get('duplicados','-')}\n"
        f"------------------------------------------------------------------------\n"
    )
    (LOGS / "LOG_PROCESOS.txt").write_text(
        ((LOGS / "LOG_PROCESOS.txt").read_text(encoding="utf-8") if (LOGS / "LOG_PROCESOS.txt").exists() else "")
        + legible,
        encoding="utf-8"
    )
