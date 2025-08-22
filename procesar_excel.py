# procesar_excel.py
from pathlib import Path
import traceback

from utils.io_manager import (
    ensure_dirs, load_any, save_outputs,
    timestamped_basename, list_entrada
)
from utils.transformer import map_and_order
from utils.cleaner import drop_and_dedupe, split_and_validate_phones
from utils.logger import save_diagnostics, write_report

from config import (
    BASE_DIR, ENTRADA, SALIDA, LOGS, REG_OMITIDOS,
    DROP_SOURCE_COLS, COLUMN_MAP, DEST_COLS, ORDER_FINAL
)

print(f"🔍 Verificando ruta base: {BASE_DIR}")

# Crear carpetas requeridas
ensure_dirs(SALIDA, LOGS, REG_OMITIDOS)

# Validaciones iniciales de rutas
if not BASE_DIR.exists():
    print("❌ ERROR: La ruta base no existe.")
    exit()
if not ENTRADA.exists():
    print("❌ ERROR: La carpeta de entrada no existe.")
    exit()

# Listar archivos de entrada
archivos = list_entrada(ENTRADA)
if not archivos:
    print(f"⚠️ No se encontró ningún archivo en: {ENTRADA}")
    exit()

errores = []
for archivo in archivos:
    try:
        print(f"\n📂 Procesando: {archivo.name}")
        df = load_any(archivo)

        # 1) Mapear / eliminar / asegurar columnas y ordenar
        df, columnas_origen = map_and_order(
            df, COLUMN_MAP, DROP_SOURCE_COLS, DEST_COLS, ORDER_FINAL
        )
        total_inicial = len(df)

        # 2) Validar teléfonos (10 → TELEFONO, 7 → TELEFONO_FIJO, otros → omitidos)
        df, df_tel_invalid = split_and_validate_phones(df)

        # 3) Omitir sin DOCUMENTO + eliminar duplicados por DOCUMENTO
        df, df_sin_doc, df_dupes, stats = drop_and_dedupe(df)

        # 4) Guardar salidas (xlsx + csv)
        base_name = timestamped_basename(archivo.stem)
        xlsx, csv = save_outputs(df, base_name, SALIDA)

        # 5) Guardar registros omitidos (sin doc, duplicados, teléfono inválido)
        diag_paths = save_diagnostics(
            df_sin_doc, df_dupes, df_tel_invalid, base_name, REG_OMITIDOS
        )

        # 6) Reporte
        stats["total_inicial"] = total_inicial
        stats["final_para_carga"] = len(df)
        stats["omitidos_telefono_invalido"] = 0 if df_tel_invalid is None else int(len(df_tel_invalid))

        rutas = {
            "salida_xlsx": str(xlsx),
            "salida_csv": str(csv),
            **diag_paths
        }

        write_report(archivo.name, base_name, rutas, stats, LOGS, columnas_origen)

        # 6b) Consola
        print("✅ Generados:")
        print(f"   XLSX: {xlsx.name}")
        print(f"   CSV : {csv.name}")
        if "omitidos" in diag_paths:
            print(f"   Registros omitidos: {Path(diag_paths['omitidos']).name}")
        if "duplicados" in diag_paths:
            print(f"   Duplicados        : {Path(diag_paths['duplicados']).name}")
        # 7) Mantener el archivo original en EntradaArchivoExcel
        # archivo.unlink(missing_ok=True)


    except Exception as e:
        # Crear carpeta 'errores' SOLO si realmente hubo error
        (LOGS / "errores").mkdir(parents=True, exist_ok=True)
        errfile = LOGS / "errores" / f"{archivo.stem}_error.txt"
        with open(errfile, "w", encoding="utf-8") as fh:
            fh.write("ERROR en procesamiento del archivo:\n")
            fh.write(f"Archivo: {archivo}\n\n{traceback.format_exc()}")
        print(f"❌ Error procesando {archivo.name}. Detalle en: {errfile}")
        errores.append((archivo.name, str(e)))

# Resumen final en consola
if errores:
    print("\n⚠️ Archivos con error:")
    for n, msg in errores:
        print(f" - {n}: {msg}")
else:
    print("\n🧹 Todo salió OK.")
