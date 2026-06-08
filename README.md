# Sistema Predictivo de Abandono Estudiantil — Backend

API REST desarrollada con **FastAPI** y **PostgreSQL 17**. Parte del sistema de predicción de abandono estudiantil que incluye también un frontend Flutter y modelos ML en Python.

---

## Requisitos

- Python **3.12** (ver nota importante abajo)
- PostgreSQL **17**
- Entorno virtual recomendado (`venv`)

> **Importante:** Usar explícitamente Python 3.12. El comando `uvicorn` suelto del PATH puede usar Python 3.10, que es incompatible con los artefactos `.pkl` generados con scikit-learn 1.6.x.

---

## Instalación

```bash
# 1. Crear y activar entorno virtual
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/macOS

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Configurar variables de entorno
cp .env.example .env
# Editar .env con los valores de POSTGRES_*
```

### Variables de entorno (`.env`)

| Variable | Descripción |
|---|---|
| `APP_NAME` | Nombre de la aplicación |
| `DEBUG` | Modo debug (`true`/`false`) |
| `POSTGRES_HOST` | Host de PostgreSQL |
| `POSTGRES_PORT` | Puerto (default: 5432) |
| `POSTGRES_USER` | Usuario de PostgreSQL |
| `POSTGRES_PASSWORD` | Contraseña |
| `POSTGRES_DB` | Nombre de la base de datos |
| `ml_model_dir` | Directorio de artefactos ML (default: `ml_models/`) |

---

## Ejecución

```bash
# Servidor de desarrollo (puerto 8001)
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

- API: `http://localhost:8001`
- Swagger UI: `http://localhost:8001/docs`
- Health check: `http://localhost:8001/health`

Las tablas se crean automáticamente en el primer arranque via `init_db()`.

### Seeds y migraciones

```bash
# Seed de usuarios iniciales
python scripts/seed_tres_usuarios.py

# Migraciones SQL (aplicar manualmente en psql)
scripts/migrate_*.sql
```

---

## Estructura del proyecto

```
app/
├── api/
│   ├── __init__.py           # Rutas de perfil: GET/PATCH /me, POST /me/cambiar-contrasena
│   └── endpoints/            # Handlers por módulo funcional
│       ├── auth.py           # POST /auth/login, dependencia get_current_user
│       ├── estudiantes.py    # CRUD estudiantes + importación Excel
│       ├── asistencias.py    # Registro de asistencia diaria
│       ├── paralelos.py      # Configuración de paralelos
│       ├── materias.py       # Listado de materias desde malla curricular
│       ├── malla_curricular.py  # Importación de malla curricular
│       ├── predicciones.py   # Predicciones ML (individual, masiva, dashboard)
│       ├── alertas.py        # Gestión de alertas de riesgo
│       ├── acciones.py       # Acciones de seguimiento por estudiante
│       ├── usuarios.py       # CRUD usuarios
│       ├── gestiones.py      # Gestiones académicas
│       ├── periodos_registro_malla.py  # Ventanas de importación de malla
│       ├── reportes.py       # Generación de reportes PDF
│       ├── entrenamiento.py  # Reentrenamiento del modelo ML
│       └── modulos.py        # Listado de módulos del sistema
├── core/
│   ├── config.py             # Settings Pydantic cargados desde .env
│   ├── database.py           # Motor async SQLAlchemy + asyncpg
│   └── security.py           # bcrypt + PyJWT
├── models/                   # 21 tablas ORM SQLAlchemy
├── schemas/                  # Schemas Pydantic (request/response)
├── services/
│   ├── prediccion_service.py    # Pipeline ML: encode → impute → scale → predict → SHAP
│   ├── alerta_service.py        # Generación automática de alertas
│   ├── reporte_pdf_service.py   # Generación PDF con ReportLab
│   └── entrenamiento_service.py # Pipeline reentrenamiento (SMOTE + RandomizedSearchCV)
├── repositories/             # Acceso a datos (en expansión)
└── main.py                   # Entrada: FastAPI app, CORS, routers, lifespan ML
```

---

## Arquitectura

### Autenticación

JWT-based. `POST /api/v1/auth/login` retorna un token Bearer. Todas las rutas protegidas usan la dependencia `get_current_user`.

**Sin control de acceso por módulo en el backend** — el frontend lee la lista de `modulos` del usuario desde `GET /me` y renderiza solo las funcionalidades permitidas.

### Modelo ML (en producción)

Al arrancar, `PrediccionService` carga 5 artefactos desde `ml_models/`:

| Artefacto | Descripción |
|---|---|
| `mejor_modelo.pkl` | Random Forest entrenado (v3) |
| `scaler.pkl` | StandardScaler para features numéricas |
| `label_encoders.pkl` | LabelEncoders para categóricas |
| `iter_imputer.pkl` | IterativeImputer MICE para valores faltantes |
| `feature_columns.pkl` | Lista exacta de 23 columnas OHE |

Si faltan artefactos, el servidor arranca pero los endpoints de predicción retornan **503**.

**Pipeline de predicción:** Label encode → IterativeImputer MICE → OHE con `pd.get_dummies(drop_first=True)` → alineación a `feature_columns` → StandardScale → `predict_proba()` + `predict()`.

**Niveles de riesgo:** Bajo (<0.3), Medio (0.3–0.5), Alto (0.5–0.7), Crítico (≥0.7).

**Métricas actuales (v3):** F1=0.7222 · Precision=0.6190 · ROC-AUC=0.9249

### Base de datos (21 tablas)

| Grupo | Tablas |
|---|---|
| Seguridad | `roles`, `usuarios`, `modulos`, `usuario_modulo` |
| Académico | `areas`, `semestres`, `paralelos`, `gestiones_academicas` |
| Entidades | `estudiantes`, `materias`, `malla_curricular` |
| Operaciones | `inscripciones`, `asistencias` |
| Predicciones | `predicciones`, `acciones`, `lotes_prediccion`, `lotes_importacion_estudiantes`, `alertas` |
| Entrenamiento | `entrenamientos_modelo` |
| Reportes | `reportes_generados` |
| Configuración | `periodos_registro_malla` |

Todo el acceso a BD es asíncrono (SQLAlchemy 2.0 + asyncpg).

---

## Endpoints (49 rutas)

Todos requieren JWT salvo `POST /auth/login`. Prefijo base: `/api/v1`.

### Perfil
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/me` | Datos del usuario autenticado (incluye módulos) |
| PATCH | `/me` | Actualizar nombre, carnet, teléfono, cargo |
| POST | `/me/cambiar-contrasena` | Cambiar contraseña |

### Auth
| Método | Ruta | Descripción |
|---|---|---|
| POST | `/auth/login` | Login → JWT token |

### Estudiantes
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/estudiantes/tabla` | Lista con predicciones activas, filtrable por paralelo/fecha |
| GET | `/estudiantes/{id}/perfil` | Perfil completo: datos, asistencia, predicciones, alertas, acciones |
| POST | `/estudiantes/importar` | Importar desde Excel (.xlsx) |
| GET | `/estudiantes/plantilla` | Descargar plantilla Excel |

### Predicciones
| Método | Ruta | Descripción |
|---|---|---|
| POST | `/predicciones/individual` | Predicción para un estudiante |
| POST | `/predicciones/masiva` | Predicción masiva desde Excel |
| GET | `/predicciones/dashboard` | Estadísticas generales + distribución por paralelo |
| GET | `/predicciones/historial` | Historial de predicciones |
| GET | `/predicciones/historial/{id}` | Detalle de predicción |
| GET | `/predicciones/lotes` | Lista de lotes de predicción masiva |
| GET | `/predicciones/lotes/{id}` | Detalle de lote |
| GET | `/predicciones/plantilla` | Descargar plantilla Excel para predicción masiva |

### Alertas
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/alertas` | Listar alertas activas |
| PATCH | `/alertas/{id}` | Actualizar estado de alerta |

### Asistencias
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/asistencias/dia` | Asistencias del día (acepta `?fecha=YYYY-MM-DD`) |
| POST | `/asistencias/dia` | Registrar asistencias del día |

### Reportes
| Método | Ruta | Descripción |
|---|---|---|
| POST | `/reportes/generar` | Generar PDF (5 tipos) |
| GET | `/reportes/historial` | Historial de reportes generados |
| GET | `/reportes/tipos` | Tipos de reporte disponibles |

**Tipos de reporte:** `predictivo_general`, `estudiantes_riesgo`, `por_paralelo`, `asistencia`, `individual`.

### Usuarios
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/usuarios` | Listar usuarios |
| POST | `/usuarios` | Crear usuario (campo opcional `estado`) |
| PATCH | `/usuarios/{id}` | Editar usuario (incluye `motivo_inactivacion`) |

### Gestiones académicas
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/gestiones` | Listar gestiones |
| POST | `/gestiones` | Crear gestión |
| PATCH | `/gestiones/{id}/activar` | Activar gestión |
| PATCH | `/gestiones/{id}/ventana` | Editar ventana de fechas |

### Paralelos
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/paralelos` | Listar paralelos |
| POST | `/paralelos` | Crear paralelo |
| PATCH | `/paralelos/{id}` | Editar paralelo |

### Malla curricular
| Método | Ruta | Descripción |
|---|---|---|
| POST | `/malla-curricular/importar` | Importar desde Excel (requiere período activo) |

### Materias
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/materias` | Listar materias (desde `malla_curricular`, deduplicadas por materia+área+semestre) |

### Períodos de Registro de Malla
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/periodos-registro-malla` | Listar períodos |
| POST | `/periodos-registro-malla` | Crear período |
| PATCH | `/periodos-registro-malla/{id}/activar` | Activar período (desactiva los demás) |
| PATCH | `/periodos-registro-malla/{id}/desactivar` | Desactivar período activo |

### Entrenamiento del modelo
| Método | Ruta | Descripción |
|---|---|---|
| POST | `/entrenamiento/iniciar` | Iniciar reentrenamiento desde Excel (async, HTTP 202) |
| GET | `/entrenamiento/{id}/estado` | Consultar estado del entrenamiento |
| POST | `/entrenamiento/{id}/aceptar` | Aceptar modelo candidato → reemplaza producción |
| POST | `/entrenamiento/{id}/rechazar` | Rechazar modelo candidato |
| GET | `/entrenamiento/historial` | Historial de entrenamientos |
| GET | `/entrenamiento/plantilla` | Descargar plantilla Excel de entrenamiento |
| GET | `/entrenamiento/modelo-actual` | Info y métricas del modelo en producción |

### Módulos
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/modulos` | Listar módulos del sistema |

### Acciones
| Método | Ruta | Descripción |
|---|---|---|
| POST | `/acciones` | Registrar acción de seguimiento |
| GET | `/acciones` | Listar acciones (filtrable por `estudiante_id`, `prediccion_id`) |

---

## Roles y módulos

El control de acceso es responsabilidad del **frontend**. El backend no restringe endpoints por módulo.

| Rol | Permisos |
|---|---|
| Super Administrador | Todos los módulos + asignar módulos a usuarios + activar nuevos usuarios |
| Administrador | Módulos asignados. Gestiona usuarios pero no puede asignar módulos ni activar usuarios |
| Encargado | Solo `Registro de Asistencia` + perfil propio |

| Módulo (nombre exacto en BD) | Funcionalidad |
|---|---|
| `Gestión de Usuarios` | CRUD usuarios, asignación de módulos, gestiones académicas |
| `Gestión de Datos de Estudiantes` | Tabla estudiantes, perfil, importación |
| `Predicciones` | Dashboard, predicciones, historial, alertas, entrenamiento |
| `Registro de Asistencia` | Ver y registrar asistencia diaria |
| `Reportes` | Generar PDF, historial de reportes |
| `Configuracion Academica` | Malla curricular, paralelos, períodos |

---

## Dependencias principales

| Paquete | Uso |
|---|---|
| `fastapi` | Framework web |
| `uvicorn` | Servidor ASGI |
| `sqlalchemy[asyncio]` + `asyncpg` | ORM async + driver PostgreSQL |
| `pydantic` + `pydantic-settings` | Validación y configuración |
| `PyJWT` + `bcrypt` | Auth JWT + hashing de contraseñas |
| `scikit-learn>=1.6,<1.7` | Modelo Random Forest + preprocessing |
| `numpy>=2.0` | Requerido para deserializar `iter_imputer.pkl` |
| `pandas` + `openpyxl` | Procesamiento de Excel |
| `imbalanced-learn` | SMOTE para balanceo en reentrenamiento |
| `shap` | Explicabilidad del modelo en reportes PDF |
| `reportlab` | Generación de reportes PDF |
| `xgboost` | Modelo alternativo (referencia) |

---

## Actualizar el modelo ML

**Opción A — Manual:**
1. Ejecutar `Abandono_modeling.ipynb` en Google Colab
2. Descargar los 5 artefactos desde `/content/outputs/models/`
3. Copiar a `ml_models/`
4. Reiniciar el servidor

**Opción B — In-app (recomendado):**
1. Ir a *Predicciones > Entrenamiento del Modelo* en el frontend
2. Subir Excel con 15 features + columna `Abandono` (mínimo 50 registros)
3. Comparar métricas nuevo vs actual
4. Aceptar o rechazar el modelo candidato
