# Sistema Predictivo de Abandono Estudiantil

Dashboard web para predicción y seguimiento del riesgo de abandono académico. Permite registrar asistencia, entrenar modelos de ML, visualizar predicciones e importar datos desde Excel.

## Stack

| Capa | Tecnología |
|------|-----------|
| Framework | Flutter 3 (target principal: Web) |
| State management | Provider (`ChangeNotifierProvider`) |
| HTTP | Dio con interceptores JWT |
| Routing | GoRouter (ShellRoute + auth redirect) |
| Storage local | SharedPreferences (token) |
| Gráficos | fl_chart |
| Despliegue | Firebase Hosting + Docker/nginx |
| CI/CD | GitHub Actions |

---

## Arquitectura

Feature-first, capa por capa:

```
lib/
├── core/
│   ├── constants/       # ApiEndpoints, AppColors
│   ├── network/         # DioClient (interceptor JWT + logging)
│   ├── router/          # GoRouter + AppRoutes
│   ├── storage/         # TokenStorage (SharedPreferences)
│   └── utils/           # ResponsiveUtils (mobile/tablet/desktop)
├── features/
│   ├── auth/
│   ├── panel_principal/
│   ├── estudiantes/
│   ├── asistencia/
│   ├── reportes/
│   ├── entrenamiento_modelo/
│   ├── importar_datos/
│   ├── gestion_usuarios/
│   ├── gestiones/
│   ├── paralelos/
│   ├── periodos_registro_malla/
│   └── dashboard/
└── shared/
    └── widgets/         # RefreshButton, ScreenDescriptionCard
```

Cada feature sigue el patrón:
```
feature/
├── api_service/      # Llamadas HTTP directas
├── data/models/      # Modelos de respuesta JSON
├── repositories/     # Manejo de errores + abstracción
└── presentation/
    ├── pages/        # Vistas completas (rutas)
    ├── providers/    # ChangeNotifier (estado + lógica)
    └── widgets/      # Componentes reutilizables
```

---

## Módulos y rutas

| Ruta | Módulo | Descripción |
|------|--------|-------------|
| `/login` | auth | Login con reCAPTCHA v2 |
| `/home/panel` | panel_principal | Dashboard: KPIs, alertas, distribución de riesgo |
| `/home/panel/all-alertas` | panel_principal | Listado completo de alertas |
| `/home/estudiantes` | estudiantes | Tabla de estudiantes con nivel de riesgo |
| `/home/estudiantes/perfil/:id` | estudiantes | Perfil detallado del estudiante |
| `/home/asistencia` | asistencia | Registro diario de asistencia por materia/paralelo |
| `/home/reportes` | reportes | Generación de reportes PDF |
| `/home/historial-reportes` | reportes | Historial de reportes generados |
| `/home/paralelos` | paralelos | Gestión de paralelos |
| `/home/gestiones` | gestiones | Gestiones académicas (activar/desactivar) |
| `/home/periodos-registro-malla` | periodos_registro_malla | Períodos de registro de malla curricular |
| `/home/importar-datos` | importar_datos | Hub de importación |
| `/home/importar-datos-estudiantes` | importar_datos | Importar estudiantes desde Excel |
| `/home/importar-datos-malla-curricular` | importar_datos | Importar malla curricular desde Excel |
| `/home/entrenamiento-modelo` | entrenamiento_modelo | Entrenar modelo ML, ver métricas, aceptar/rechazar |
| `/home/gestion-usuarios` | gestion_usuarios | CRUD de usuarios y módulos |
| `/home/mi-perfil` | dashboard | Perfil del usuario autenticado |

---

## API

Base URL configurada en [lib/core/constants/api_endpoints.dart](lib/core/constants/api_endpoints.dart):

```dart
// Desarrollo local
static const String baseUrl = 'http://localhost:8001/api/v1';

// Producción (descomentar para release)
// static const String baseUrl = 'https://sistema-predictivo-api.onrender.com/api/v1';
```

Autenticación: Bearer token en header `Authorization`. El token se almacena en SharedPreferences y el `DioClient` lo inyecta automáticamente en cada request.

---

## Correr en desarrollo

### Requisitos

- Flutter SDK ≥ 3.10.7
- Dart ≥ 3.10.7
- Backend corriendo en `localhost:8001`

### Comandos

```bash
# Instalar dependencias
flutter pub get

# Web (desarrollo)
flutter run -d chrome

# iOS
flutter run -d ios

# Android
flutter run -d android

# Build web para producción
flutter build web --release
```

---

## Despliegue

### Firebase Hosting

El proyecto está configurado en Firebase con ID `sistemapredictivo`.

```bash
# Deploy manual
firebase deploy --only hosting
```

GitHub Actions despliega automáticamente:
- **Merge a `main`** → producción ([.github/workflows/firebase-hosting-merge.yml](.github/workflows/firebase-hosting-merge.yml))
- **Pull request** → preview channel ([.github/workflows/firebase-hosting-pull-request.yml](.github/workflows/firebase-hosting-pull-request.yml))

### Docker + nginx

```bash
# Build imagen
docker build -t sistema-predictivo .

# Correr contenedor
docker run -p 80:80 sistema-predictivo
```

La configuración de nginx está en [nginx.conf](nginx.conf).

---

## Responsive

`ResponsiveUtils` define tres breakpoints:

| Breakpoint | Ancho |
|-----------|-------|
| Mobile | < 600 px |
| Tablet | 600–900 px |
| Desktop | > 900 px |

---

## Providers registrados

18 providers globales en `main.dart`:

`AuthProvider`, `MeProvider`, `EstudiantesProvider`, `AsistenciasProvider`, `MateriasProvider`, `ParalelosProvider`, `DashboardProvider`, `AlertasProvider`, `ReportesTiposProvider`, `ReportesHistorialProvider`, `EntrenamientoProvider`, `UsuariosProvider`, `ModulosProvider`, `GestionesProvider`, `PeriodosRegistroMallaProvider`, `ImportarEstudiantesProvider`, `ImportarMallaCurricularProvider`, `ImportarPrediccionesProvider`

---

## Assets

```
assets/
├── logo-emi.png
├── fondo-emi.png
├── sin-encargado.png
└── icons/
    ├── alertas.png
    ├── encargados.png
    ├── poblacion.png
    ├── riesgo.png
    ├── total-estudiantes.png
    └── total-paralelos.png
```
