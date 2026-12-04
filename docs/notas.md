# Notas Importantes

Crear un `entorno virtual`
```bash
    python -m venv .venv
```

Activar el `entorno virtual`
```bash
    .\.venv\Scripts\Activate.ps1
```


# Carga incremental

# Queries de prueba iniciales

```sql
SELECT venta_id, linea_id, cantidad, precio_unitario, descuento_pct
FROM raw.ventas
WHERE venta_id IN ('2002', '2006')
ORDER BY venta_id, linea_id;

BEGIN;

INSERT INTO raw.ventas (
    source_row_number, estado_calidad, venta_id, linea_id,
    fecha, cantidad, precio_unitario, descuento_pct
)
VALUES (1, 'APTO', '2002', '1', '2026-09-08', 2, 1200.00, 5)
ON CONFLICT (venta_id, linea_id)
DO UPDATE SET
    cantidad = EXCLUDED.cantidad,
    precio_unitario = EXCLUDED.precio_unitario,
    descuento_pct = EXCLUDED.descuento_pct
WHERE ROW (
    raw.ventas.cantidad,
    raw.ventas.precio_unitario,
    raw.ventas.descuento_pct
) IS DISTINCT FROM ROW (
    EXCLUDED.cantidad,
    EXCLUDED.precio_unitario,
    EXCLUDED.descuento_pct
)
RETURNING venta_id, linea_id, cantidad, precio_unitario;

SELECT venta_id, linea_id, cantidad
FROM raw.ventas
WHERE venta_id = '2002' AND linea_id = '1';

ROLLBACK;

SELECT
    ROW(1, 1200.00) IS DISTINCT FROM ROW(2, 1200.00) AS diferentes,
    ROW(2, 1200.00) IS DISTINCT FROM ROW(2, 1200.00) AS iguales,
    ROW(NULL, 5) IS DISTINCT FROM ROW(3, 5) AS nulo_vs_valor;
	
BEGIN

UPDATE raw.ventas
SET cantidad = 2
WHERE venta_id = '2002'
  AND linea_id = '1'
  AND cantidad IS DISTINCT FROM 2
RETURNING venta_id, linea_id, cantidad;

rollback

begin

INSERT INTO raw.ventas (
    source_row_number, estado_calidad, venta_id, linea_id, fecha,
    cliente_id, producto_id, sucursal_id, cantidad,
    precio_unitario, descuento_pct
)
VALUES (
    1, 'APTO', '2007', '1', '2026-09-10',
    '3', '103', '1', 2, 750.00, 0
)
ON CONFLICT (venta_id, linea_id)
DO NOTHING
RETURNING venta_id, linea_id, cantidad, precio_unitario;

```