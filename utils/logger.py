import json
from pathlib import Path
import pandas as pd

def save_diagnostics(df_sin_doc, df_dupes, df_sin_tel, base_name: str, DIAG: Path):
    created = {}
    if not df_sin_doc.empty or not df_dupes.empty or not df_sin_tel.empty:
        all_omit = []
        if not df_sin_doc.empty:
            df_sin_doc = df_sin_doc.copy(); df_sin_doc["MOTIVO_OMISION"]="SIN_DOCUMENTO"; all_omit.append(df_sin_doc)
        if not df_dupes.empty:
            df_dupes = df_dupes.copy(); df_dupes["MOTIVO_OMISION"]="DUPLICADO_DOCUMENTO"; all_omit.append(df_dupes)
            dup_path = DIAG / f"{base_name}_duplicados.xlsx"
            df_dupes.to_excel(dup_path, index=False); created["duplicados"] = str(dup_path)
        if not df_sin_tel.empty:
            df_sin_tel = df_sin_tel.copy(); df_sin_tel["MOTIVO_OMISION"]="SIN_TELEFONO"; all_omit.append(df_sin_tel)
        if all_omit:
            omit_path = DIAG / f"{base_name}_omitidos.xlsx"
            pd.concat(all_omit, axis=0, ignore_index=True).to_excel(omit_path, index=False)
            created["omitidos"] = str(omit_path)
    return created

def write_report(archivo_name: str, base_name: str, rutas: dict, stats: dict, LOGS: Path, columnas_origen: list):
    report_path = LOGS / f"{base_name}_reporte.json"
    payload = {
        "archivo_entrada": archivo_name,
        **stats,
        **rutas,
        "columnas_origen_detectadas": columnas_origen
    }
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    with open(LOGS / "LOG_PROCESOS.txt", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": base_name, **payload}, ensure_ascii=False) + "\n")
