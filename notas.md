# comandos importantes
1.  hacer un .tar de una imagen que ya esta en la computadora:

```bash
    docker save -o <nombre_del_archivo>.tar <nombre_de_la_imagen>

```

2.  Cargar la imagen desde un archivo .tar:

```bash
    docker load -i <nomrbe_del_archivo>.tar
```

# Diferencia entre cargas

- **FULL:** El archivo contiene el estado completo que debe remplazar a las tablas; podemmos vaciar y volver a insertar
- **APPEND:** Se reciben registros adicionales; no se borran los existentes pero se debe definir que hacer con duplicados si llega de nuevo el mismo archivo
- **INCREMENTAL:** Tambien considera modificaciones de ventas existentes