# 2028 Agente

Plataforma modular para concentrar información administrativa y contable, normalizar archivos de origen y generar análisis bajo una estructura de datos propia.

## Formatos de entrada

- Texto: `.txt`
- Reportes: `.qrp`
- Hojas de cálculo: `.xlsx`
- Texto enriquecido: `.rtf`

Los archivos se interpretan y convierten a una estructura tabular interna. El archivo original se conserva como respaldo de la importación.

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
