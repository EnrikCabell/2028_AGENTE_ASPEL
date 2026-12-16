# 2028 Agente

Plataforma modular para concentrar información administrativa y contable, normalizar archivos de origen y generar análisis bajo una estructura de datos propia.

## Ejecución

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

En Windows, activa el entorno con:

```powershell
.venv\Scripts\Activate.ps1
```

## Estructura

- `app.py`: punto de entrada y composición de la interfaz.
- `application/`: casos de uso y coordinación de operaciones.
- `domain/`: entidades y reglas del negocio.
- `infrastructure/`: persistencia y lectura de archivos.
- `ui/`: páginas y componentes de presentación.
- `tests/`: pruebas automatizadas.

## Persistencia

La configuración local utiliza SQLite. Para una instalación compartida, define `DATABASE_URL` con una conexión PostgreSQL y configura almacenamiento persistente para los archivos importados.

## Importación

Se admiten archivos CSV y Excel. La importación conserva el archivo original, registra su origen y permite asociar sus columnas con campos normalizados antes de incorporar los datos.
