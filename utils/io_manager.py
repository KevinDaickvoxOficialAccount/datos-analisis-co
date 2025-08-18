import pandas as pd
from datetime import datetime
from pathlib import Path

def ensure_dirs(*dirs):
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)

def load_any(archivo: Path) -> pd.DataFrame:
    if archivo.suffix.lower() == ".csv":
        return pd.read_csv(archivo, dtype=str)
    return pd.read_excel(archivo, dtype=str)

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
