from pathlib import Path

BASE_DIR = Path("/Users/kevindikckinson/Library/CloudStorage/OneDrive-Daickvox/DESARROLLOVSCODEdata")
ENTRADA = BASE_DIR / "EntradaArchivoExcel"
SALIDA  = BASE_DIR / "SalidaArchivoCSV"
LOGS    = BASE_DIR / "LogsProcesos"
REG_OMITIDOS = BASE_DIR / "RegistrosOmitidos"


# Listas que ya definiste
DROP_SOURCE_COLS = [
    "Responsable_solicitud","Observacion_digitador","Fecha_dmc","Desarrolador_dmc","Dmc","Observacion_dmc",
    "Fecha_Llamada1","Observacion_llamada1","Fecha_Llamada2","Observacion_llamada2","Fecha_Llamada3","Observacion_llamada3",
    "Contesta","Fecha_clasificacion"
]

COLUMN_MAP = {
    "Tipo_doc":"TIPO_DOC","Documento":"DOCUMENTO","Radicado":"RADICADO","Direccion":"DIRECCION","Telefono":"TELEFONO","Correo":"CORREO",
    "Jornada":"JORNADA","Tramite_realizado_digitador":"TRAMITE_REALIZADO_DIGITADOR","Estado_digitador":"ESTADO_DIGITADOR",
    "Estado_tramite":"ESTADO_TRAMITE","Id_nuevo":"ID_NUEVO","Fecha_gestion":"FECHA_GESTION","Ficha_nueva":"FICHA_NUEVA",
    "Tip_Solicitud-nombre_solicitante":"TIPOSOLICITUD_NOMBRE","Clasificacion anterior":"CLASIFICACION_ANTERIOR",
    "Clasificacion nueva":"CLASIFICACION_NUEVA","Fecha_digitador":"FECHA_DIGITADOR","No.":"N","Barrio":"BARRIO"
}

DEST_COLS = [
    "TIPO_DOC","DOCUMENTO","RADICADO","DIRECCION","TELEFONO","TELEFONO_FIJO","CORREO",
    "DATOS_PERSONALES","GESTION","JORNADA","ID_NUEVO","FICHA_NUEVA",
    "TIPOSOLICITUD_NOMBRE","FECHA_GESTION",
    "ESTADO_DIGITADOR","FECHA_DIGITADOR","CLASIFICACION_ANTERIOR","CLASIFICACION_NUEVA",
    "ESTADO_TRAMITE","BARRIO","OTRO_BARRIO","N",
    "TELEFONO_ADICIONAL_A","TELEFONO_ADICIONAL_B",
    "ESTADO_CARPETA","AGENTE","wolkvox_owner","OBSERVACIONES_DIGITADOR","ASIGNA_PROPIETARIO"
]


DEST_COLS = [
    "TIPO_DOC","DOCUMENTO","RADICADO","DIRECCION","TELEFONO","TELEFONO_FIJO","CORREO",
    "DATOS_PERSONALES","GESTION","JORNADA","ID_NUEVO","FICHA_NUEVA",
    "TIPOSOLICITUD_NOMBRE","FECHA_GESTION",
    "ESTADO_DIGITADOR","FECHA_DIGITADOR","CLASIFICACION_ANTERIOR","CLASIFICACION_NUEVA",
    "ESTADO_TRAMITE","BARRIO","OTRO_BARRIO","N",
    "TELEFONO_ADICIONAL_A","TELEFONO_ADICIONAL_B",
    "ESTADO_CARPETA","AGENTE","wolkvox_owner","OBSERVACIONES_DIGITADOR", "ASIGNA_PROPIETARIO"
]
# ==========================
# Orden final de columnas
# ==========================
ORDER_FINAL = [
    "TIPO_DOC","DOCUMENTO","DATOS_PERSONALES","TELEFONO","TELEFONO_FIJO",
    "TELEFONO_ADICIONAL_A","TELEFONO_ADICIONAL_B",
    "CORREO","DIRECCION","BARRIO","OTRO_BARRIO",
    "GESTION","RADICADO","JORNADA","ID_NUEVO","FICHA_NUEVA","TIPOSOLICITUD_NOMBRE",
    "FECHA_GESTION","ESTADO_DIGITADOR","FECHA_DIGITADOR",
    "CLASIFICACION_ANTERIOR","CLASIFICACION_NUEVA",
    "ESTADO_TRAMITE","ESTADO_CARPETA","N","AGENTE","ASIGNA_PROPIETARIO","wolkvox_owner",
]
