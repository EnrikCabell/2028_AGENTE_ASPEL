# 2028 Agente

Plataforma modular para concentrar información administrativa y contable, normalizar fuentes de origen y generar análisis bajo una estructura de datos propia.

## Lectura de información de Aspel

La importación reconoce de forma automática el reporte de compras detallado en hojas de cálculo. El lector identifica documentos, proveedores, fechas, moneda, tipo de cambio, referencias, partidas, costos, totales y notas, aunque las columnas cambien de posición entre páginas. Conserva el archivo original y guarda los documentos reconocidos como registros estructurados.

El lector señala diferencias entre los importes de las partidas y el total impreso. No corrige importes ni descarta registros silenciosamente.

Esta primera integración automatiza la lectura del reporte de compras compartido. La conexión directa con las bases de datos de Aspel requiere confirmar la versión instalada y el mecanismo de extracción permitido desde la sesión disponible; la aplicación no intenta acceder al servidor ni modificar sus datos.

## Formatos de entrada

- Texto: `.txt`
- Reportes: `.qrp`
- Hojas de cálculo: `.xlsx`
- Texto enriquecido: `.rtf`

Los formatos se interpretan y convierten a una estructura interna. El archivo original se conserva como respaldo de la importación. Cada familia de reportes requiere sus propias reglas de lectura.

## Ejecución

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

En Windows:

```powershell
.venv\Scripts\Activate.ps1
```

## Estructura

- `app.py`: punto de entrada y composición de la interfaz.
- `application/`: casos de uso y coordinación de operaciones.
- `domain/`: entidades y reglas del negocio.
- `infrastructure/`: persistencia, lectura de archivos y lectores específicos de Aspel.
- `ui/`: páginas y componentes de presentación.
- `tests/`: pruebas automatizadas.

## Persistencia

La configuración local utiliza SQLite. Para una instalación compartida, define `DATABASE_URL` con una conexión PostgreSQL y configura almacenamiento persistente para los archivos importados.
