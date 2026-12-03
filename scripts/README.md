# Generación de evidencias visuales

`render-evidencias.py` se utilizó para crear los SVG incrustados en el README a partir de los registros reales de `evidencias/`. Usa únicamente la biblioteca estándar de Python y conserva el texto seleccionado. Las imágenes son representaciones de salidas exportadas, no capturas de pantalla originales ni resultados simulados.

Desde la raíz del repositorio:

```bash
python scripts/render-evidencias.py
```

El script no se conecta a los equipos ni modifica su configuración. Para repetir las consultas, utilizar los comandos de [docs/VERIFICACION.md](../docs/VERIFICACION.md) y guardar nuevas salidas.
