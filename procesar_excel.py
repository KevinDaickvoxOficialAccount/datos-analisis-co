from pathlib import Path
import traceback
from utils.io_manager import ensure_dirs, load_any, save_outputs, timestamped_basename, list_entrada
from utils.transformer import map_and_order
from utils.cleaner import drop_and_dedupe
from utils.logger import save_diagnostics, write_report
from config import BASE_DIR, ENTRADA, SALIDA, LOGS, DIAG, DROP_SOURCE_COLS, COLUMN_MAP, DEST_COLS, ORDER_FINAL

print(f"🔍 Verificando ruta base: {BASE_DIR}")
ensure_dirs(SALIDA, LOGS, DIAG, LOGS / "errores")
if not BASE_DIR.exists(): print("❌ ERROR: La ruta base no existe."); exit()
if not ENTRADA.exists(): print("❌ ERROR: La carpeta de entrada no existe."); exit()

archivos = list_entrada(ENTRADA)
if not archivos:
    print(f"⚠️ No se encontró ningún archivo en: {ENTRADA}")
    exit()

errores = []
for archivo in archivos:
    try:
        print(f"\n📂 Procesando: {archivo.name}")
        df = load_any(archivo)
        df, columnas_origen = map_and_order(df, COLUMN_MAP, DROP_SOURCE_COLS, DEST_COLS, ORDER_FINAL)
        total_inicial = len(df)

        df, df_sin_doc, df_dupes, df_sin_tel, stats = drop_and_dedupe(df)
        base_name = timestamped_basename(archivo.stem)

        xlsx, csv = save_outputs(df, base_name, SALIDA)
        diag_paths = save_diagnostics(df_sin_doc, df_dupes, df_sin_tel, base_name, DIAG)
        rutas = {"salida_xlsx": str(xlsx), "salida_csv": str(csv), **diag_paths, "final_para_carga": len(df), "total_inicial": total_inicial}

        write_report(archivo.name, base_name, rutas, stats, LOGS, columnas_origen)

        print("✅ Generados:")
        print(f"   XLSX: {xlsx.name}")
        print(f"   CSV : {csv.name}")
        if "omitidos" in diag_paths: print(f"   Diagnóstico: {Path(diag_paths['omitidos']).name}")
        if "duplicados" in diag_paths: print(f"   Duplicados : {Path(diag_paths['duplicados']).name}")

        archivo.unlink(missing_ok=True)
    except Exception as e:
        errfile = LOGS / "errores" / f"{archivo.stem}_error.txt"
        with open(errfile, "w", encoding="utf-8") as fh:
            fh.write("ERROR en procesamiento del archivo:\n")
            fh.write(f"Archivo: {archivo}\n\n{traceback.format_exc()}")
        print(f"❌ Error procesando {archivo.name}. Detalle en: {errfile}")
        errores.append((archivo.name, str(e)))

if errores:
    print("\n⚠️ Archivos con error:")
    for n, msg in errores:
        print(f" - {n}: {msg}")
else:
    print("\n🧹 Carpeta de entrada quedó vacía y todo salió OK.")

# --- Comandos Git útiles para actualizar el repositorio ---
# git add .
# git commit -m "Descripción de los cambios"
# git push
