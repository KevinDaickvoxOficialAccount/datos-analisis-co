# utils/io_manager.py
import pandas as pd
from datetime import datetime
from pathlib import Path

# Para inspeccionar hojas y evitar "0 worksheets found"
from openpyxl import load_workbook

def ensure_dirs(*dirs):
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)

def _read_excel_strict(path: Path) -> pd.DataFrame:
    """
    Lee Excel con tolerancia:
    1) intenta con pandas/openpyxl (hoja por defecto)
    2) si falla, inspecciona hojas disponibles y usa la primera
    3) si no hay hojas o sigue fallando, lanza un RuntimeError legible
    """
    # 1) intento directo
    try:
        return pd.read_excel(path, dtype=str, engine="openpyxl")
    except Exception:
        pass

    # 2) inspección de hojas
    try:
        wb = load_workbook(filename=path, read_only=True, data_only=True)
        sheets = wb.sheetnames
        if not sheets:
            raise RuntimeError("El archivo .xlsx no contiene hojas (0 worksheets).")
        # usar la primera hoja encontrada
        return pd.read_excel(path, dtype=str, engine="openpyxl", sheet_name=sheets[0])
    except Exception as e:
        raise RuntimeError(f"No se pudo leer Excel '{path.name}': {e}")

def _read_csv_robusto(path: Path) -> pd.DataFrame:
    """
    Lector CSV tolerante:
    - prueba coma, luego punto y coma, luego autodetección con engine=python
    - reintenta con latin-1 por si hay caracteres problemáticos
    - último recurso: on_bad_lines='skip'
    """
    # intentos con UTF-8
    for args in (
        dict(dtype=str),
        dict(dtype=str, sep=";"),
        dict(dtype=str, sep=None, engine="python"),  # autodetección
    ):
        try:
            return pd.read_csv(path, **args)
        except Exception:
            continue

    # intentos con latin-1
    for args in (
        dict(dtype=str, sep=",", engine="python", encoding="latin-1"),
        dict(dtype=str, sep=";", engine="python", encoding="latin-1"),
        dict(dtype=str, sep=None, engine="python", encoding="latin-1"),
    ):
        try:
            return pd.read_csv(path, **args)
        except Exception:
            continue

    # último recurso: saltar líneas malas
    return pd.read_csv(path, dtype=str, sep=None, engine="python", on_bad_lines="skip")

def load_any(archivo: Path) -> pd.DataFrame:
    suf = archivo.suffix.lower()
    if suf == ".csv":
        return _read_csv_robusto(archivo)

    if suf in (".xlsx", ".xlsm", ".xltx", ".xltm"):
        return _read_excel_strict(archivo)

    if suf == ".xls":
        # .xls antiguo: si falla, pedir guardar como .xlsx
        try:
            return pd.read_excel(archivo, dtype=str)
        except Exception as e:
            raise RuntimeError(
                f"No se pudo leer .xls '{archivo.name}'. Abre en Excel y guarda como .xlsx. Detalle: {e}"
            )

    # extensión desconocida
    raise RuntimeError(f"Extensión no soportada: {suf}")

def save_outputs(df_final: pd.DataFrame, base_name: str, SALIDA: Path):
    xlsx = SALIDA / f"{base_name}.xlsx"
    csv  = SALIDA / f"{base_name}.csv"
    df_final.to_excel(xlsx, index=False)
    df_final.to_csv(csv, index=False, encoding="utf-8-sig")
    return xlsx, csv

def timestamped_basename(stem: str) -> str:
    return f"{stem}_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S-%f')}"

def list_entrada(ENTRADA: Path):
    return list(ENTRADA.glob("*.xlsx")) + list(ENTRADA.glob("*.xls")) + list(ENTRADA.glob("*.csv"))
