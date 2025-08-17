import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import re

# === RUTAS ===
BASE_DIR = Path("/Users/kevindikckinson/Library/CloudStorage/OneDrive-Daickvox/DESARROLLOVSCODEdata")
ENTRADA = BASE_DIR / "EntradaArchivoExcel"
SALIDA  = BASE_DIR / "SalidaArchivoCSV"

print(f"🔍 Verificando ruta base: {BASE_DIR}")
if not BASE_DIR.exists():
    print("❌ ERROR: La ruta base no existe."); exit()
if not ENTRADA.exists():
    print(f"❌ ERROR: No existe la carpeta de entrada: {ENTRADA}"); exit()
SALIDA.mkdir(parents=True, exist_ok=True)

# === LECTURA ===
files = list(ENTRADA.glob("*.xlsx")) + list(ENTRADA.glob("*.xls")) + list(ENTRADA.glob("*.csv"))
if not files:
    print(f"⚠️ No se encontró ningún archivo en: {ENTRADA}"); exit()
f = files[0]
print(f"📂 Archivo detectado: {f.name}")
df = pd.read_csv(f) if f.suffix.lower()==".csv" else pd.read_excel(f)
df.columns = [str(c).strip() for c in df.columns]

# === ELIMINAR/OMITIR columnas pedidas (si vienen en la fuente) ===
drop_source_cols = [
    "Responsable_solicitud","Observacion_digitador",
    "Fecha_dmc","Desarrolador_dmc","Dmc","Observacion_dmc",
    "Fecha_Llamada1","Observacion_llamada1",
    "Fecha_Llamada2","Observacion_llamada2",
    "Fecha_Llamada3","Observacion_llamada3",
    "Contesta"
]
df = df.drop(columns=[c for c in drop_source_cols if c in df.columns], errors="ignore")

# === MAPEO origen -> destino (hasta Estado_tramite) ===
column_map = {
    "Tipo_doc": "TIPO_DOC",
    "Documento": "DOCUMENTO",
    "Radicado": "RADICADO",                   # también lo usamos para GESTION
    "Direccion": "DIRECCION",
    "Telefono": "TELEFONO",
    "Correo": "CORREO",
    "Jornada": "JORNADA",
    "Tramite_realizado_digitador": "TRAMITE_REALIZADO_DIGITADOR",
    "Estado_digitador": "ESTADO_DIGITADOR",
    "Estado_tramite": "ESTADO_TRAMITE",
    # "Observacion_digitador": "OBSERVACIONES_DIGITADOR",  # OMITIDA por pedido
    "Id_nuevo": "ID_NUEVO",
    "Fecha_gestion": "FECHA_GESTION",
    "Ficha_nueva": "FICHA_NUEVA",
    "Tip_Solicitud-nombre_solicitante": "TIPOSOLICITUD_NOMBRE",
    "Clasificacion anterior": "CLASIFICACION_ANTERIOR",
    "Clasificacion nueva": "CLASIFICACION_NUEVA",
    "Fecha_digitador": "FECHA_DIGITADOR",
    "No.": "N",
    # "Responsable_solicitud": "AGENTE",  # OMITIDA por pedido
    "Barrio": "BARRIO"
}

def norm(s: str) -> str:
    s = str(s)
    s = s.replace("á","a").replace("é","e").replace("í","i").replace("ó","o").replace("ú","u").replace("ñ","n")
    s = re.sub(r"\s+"," ",s).strip()
    return s

orig_cols = {norm(c): c for c in df.columns}
safe_map = {orig_cols[norm(o)]: d for o, d in column_map.items() if norm(o) in orig_cols}

if not safe_map:
    print("❌ ERROR: No se reconocieron columnas esperadas en el archivo."); exit()
df = df.rename(columns=safe_map)

# === DERIVADOS / LIMPIEZA ===
# GESTION desde RADICADO si no viene
if "GESTION" not in df.columns and "RADICADO" in df.columns:
    df["GESTION"] = df["RADICADO"]

# DATOS_PERSONALES = Nombre (limpio) + tipo/doc
def limpiar_nombre(x: str) -> str:
    if not isinstance(x, str): return ""
    return re.sub(r"^\s*verificaci[oó]n\s*-\s*","",x, flags=re.IGNORECASE).strip()

if "TIPOSOLICITUD_NOMBRE" in df.columns:
    nombres = df["TIPOSOLICITUD_NOMBRE"].astype(str).apply(limpiar_nombre)
else:
    nombres = pd.Series([""]*len(df))

tipo = df["TIPO_DOC"].astype(str) if "TIPO_DOC" in df.columns else pd.Series([""]*len(df))
doc  = df["DOCUMENTO"].astype(str) if "DOCUMENTO" in df.columns else pd.Series([""]*len(df))
df["DATOS_PERSONALES"] = (nombres.fillna("") + " | " + tipo.fillna("") + " " + doc.fillna("")).str.strip(" |")

# Teléfonos
for c in ["TELEFONO","TELEFONO_ADICIONAL_A","TELEFONO_ADICIONAL_B"]:
    if c in df.columns:
        df[c] = df[c].astype(str).str.replace(r"\D","",regex=True).apply(lambda x: x if len(x)>=7 else np.nan)

# Correo
if "CORREO" in df.columns:
    df["CORREO"] = df["CORREO"].astype(str).str.strip().str.lower()

# Fechas
for c in ["FECHA_GESTION","FECHA_DIGITADOR"]:
    if c in df.columns:
        df[c] = pd.to_datetime(df[c], errors="coerce", dayfirst=True).dt.strftime("%Y-%m-%d")

# BARRIO: si no existe o viene vacío, intenta inferir desde DIRECCION usando " - "
if "BARRIO" not in df.columns:
    df["BARRIO"] = np.nan
if "DIRECCION" in df.columns:
    vac = df["BARRIO"].isna() | (df["BARRIO"].astype(str).str.strip()=="")
    derecha = df.loc[vac, "DIRECCION"].astype(str).str.split(" - ").str[-1].str.strip()
    mismo = (derecha == df.loc[vac, "DIRECCION"].astype(str).str.strip())
    df.loc[vac, "BARRIO"] = derecha.mask(mismo, np.nan)

# Asegurar todas las columnas destino (sin AGENTE ni OBSERVACIONES_DIGITADOR)
dest_cols = [
    "TIPO_DOC","DOCUMENTO","RADICADO","DIRECCION","TELEFONO","CORREO",
    "DATOS_PERSONALES","GESTION","JORNADA","ID_NUEVO","FICHA_NUEVA",
    "TIPOSOLICITUD_NOMBRE","FECHA_GESTION",
    "ESTADO_DIGITADOR","FECHA_DIGITADOR","CLASIFICACION_ANTERIOR","CLASIFICACION_NUEVA",
    "ESTADO_TRAMITE",
    "BARRIO","OTRO_BARRIO","N",
    "TELEFONO_ADICIONAL_A","TELEFONO_ADICIONAL_B",
    "ESTADO_CARPETA","wolkvox_owner"
]
for c in dest_cols:
    if c not in df.columns:
        df[c] = np.nan

# Orden final (Datos personales primero, y excluimos AGENTE/OBSERVACIONES_DIGITADOR)
orden_final = [
    # Datos personales
    "TIPO_DOC","DOCUMENTO","DATOS_PERSONALES","TELEFONO","TELEFONO_ADICIONAL_A","TELEFONO_ADICIONAL_B",
    "CORREO","DIRECCION","BARRIO","OTRO_BARRIO",
    # Gestión
    "GESTION","RADICADO","JORNADA","ID_NUEVO","FICHA_NUEVA","TIPOSOLICITUD_NOMBRE",
    "FECHA_GESTION","ESTADO_DIGITADOR","FECHA_DIGITADOR",
    "CLASIFICACION_ANTERIOR","CLASIFICACION_NUEVA",
    "ESTADO_TRAMITE","ESTADO_CARPETA","N","wolkvox_owner"
]
# Quédate solo con las que existan (por si falta alguna en la fuente)
orden_final = [c for c in orden_final if c in df.columns]
df = df.loc[:, orden_final]

# === EXPORTAR ===
FECHA = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
out_xlsx = SALIDA / f"base_limpia_{FECHA}.xlsx"
out_csv  = SALIDA / f"base_limpia_{FECHA}.csv"

# Excel (opcional, útil para revisar)
df.to_excel(out_xlsx, index=False)

# CSV para carga
df.to_csv(out_csv, index=False, encoding="utf-8-sig")  # BOM para Excel

print(f"✅ Archivos guardados:\n  XLSX: {out_xlsx}\n  CSV : {out_csv}")
print("🎉 Proceso completado.")
