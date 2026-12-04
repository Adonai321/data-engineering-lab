import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

# Sube 3 niveles: postgres_loader.py -> load -> src -> data-engineering-lab
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=True)


def conectar_postgres():
    """Establece una conexión con PostgreSQL."""
    dbname = os.getenv("POSTGRES_DATABASE")
    user = os.getenv("POSTGRES_USER")
    password = os.getenv("POSTGRES_PASSWORD")
    port = int(os.getenv("POSTGRES_PORT_EXTERNAL", 5433))

    if not all([dbname, user, password]):
        raise ValueError(
            f"Faltan variables de configuración para PostgreSQL. Se buscó .env en: {PROJECT_ROOT / '.env'}"
        )

    conexion = psycopg.connect(
        host="localhost",
        port=port,
        dbname=dbname,
        user=user,
        password=password,
    )
    return conexion


def limpiar_ventas(conexion):
    """Vacía ambas tablas antes de una carga FULL."""
    with conexion.cursor() as cursor:
        cursor.execute("TRUNCATE TABLE raw.ventas, raw.ventas_problemas;")


def cargar_ventas_aptas(df_aptos, conexion) -> int:
    """Guarda las ventas aptas usando la conexión recibida."""
    sql = """ 
            INSERT INTO raw.ventas (
                source_row_number, estado_calidad, venta_id,
                linea_id, fecha, cliente_id, producto_id, sucursal_id,
                cantidad, precio_unitario, descuento_pct
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (venta_id, linea_id)
            DO NOTHING
        """

    registros_insertados = 0

    with conexion.cursor() as cursor:
        for fila in df_aptos.itertuples(index=False):
            valores = (
                int(fila.source_row_number),
                fila.estado_calidad,
                fila.venta_id,
                fila.linea_id,
                fila.fecha.date(),
                fila.cliente_id,
                fila.producto_id,
                fila.sucursal_id,
                int(fila.cantidad),
                float(fila.precio_unitario),
                int(fila.descuento_pct),
            )
            cursor.execute(sql, valores)
            registros_insertados += cursor.rowcount

    return registros_insertados

def cargar_ventas_incremental(df_aptos, conexion):
    """inserta ventas nuevas y actualiza existentes si cambiaron"""
    afectados = 0
    sin_cambios = 0
    return {"afectados": afectados, "sin_cambios": sin_cambios}

def cargar_ventas_problemas(
    df_problemas, conexion, archivo_origen: str, hash_archivo: str
) -> int:
    """Guarda evidencia original de rechazados o revisión"""
    sql = """
        INSERT INTO raw.ventas_problemas (
            source_row_number,
            motivos_calidad,
            tiene_problemas,
            estado_calidad,
            venta_id,
            linea_id,
            fecha,
            cliente_id,
            producto_id,
            sucursal_id,
            cantidad,
            precio_unitario,
            descuento_pct,
            archivo_origen,
            hash_archivo
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (hash_archivo, source_row_number)
        DO NOTHING
    """

    registros_insertados = 0
    with conexion.cursor() as cursor:
        for fila in df_problemas.itertuples(index=False):
            valores = (
                int(fila.source_row_number),
                fila.motivos_calidad,
                bool(fila.tiene_problemas),
                fila.estado_calidad,
                fila.venta_id,
                fila.linea_id,
                fila.fecha,
                fila.cliente_id,
                fila.producto_id,
                fila.sucursal_id,
                fila.cantidad,
                fila.precio_unitario,
                fila.descuento_pct,
                archivo_origen,
                hash_archivo,
            )
            cursor.execute(sql, valores)
            registros_insertados += cursor.rowcount

    return registros_insertados


    """Guarda evidencia original de rechazados o revisión."""
    sql = """ 
            INSERT INTO raw.ventas_problemas (
                source_row_number, motivos_calidad, tiene_problemas,
                estado_calidad, venta_id, linea_id, fecha, cliente_id,
                producto_id, sucursal_id, cantidad, precio_unitario, descuento_pct
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (venta_id, linea_id)
            DO NOTHING
        """

    registros_insertados = 0
    with conexion.cursor() as cursor:
        for fila in df_problemas.itertuples(index=False):
            valores = (
                int(fila.source_row_number),
                fila.motivos_calidad,
                bool(fila.tiene_problemas),
                fila.estado_calidad,
                fila.venta_id,
                fila.linea_id,
                fila.fecha,
                fila.cliente_id,
                fila.producto_id,
                fila.sucursal_id,
                fila.cantidad,
                fila.precio_unitario,
                fila.descuento_pct,
            )
            cursor.execute(sql, valores)
            registros_insertados += cursor.rowcount

    return registros_insertados