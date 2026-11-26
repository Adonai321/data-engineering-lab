select * from raw.ventas

select * from raw.ventas_problemas

select 'APTO' as estado, count(*) as Total from raw.ventas 
union
select estado_calidad, count(*) as Total
from raw.ventas_problemas
group by estado_calidad;

ALTER TABLE raw.ventas DROP CONSTRAINT uq_raw_ventas_clave;

TRUNCATE TABLE raw.ventas;
truncate table raw.ventas_problemas;

alter table raw.ventas
add constraint uq_raw_ventas_clave
unique (venta_id, linea_id);

select venta_id, linea_id, count(*) as repetidos
from raw.ventas
group by venta_id, linea_id
having count (*) > 1;