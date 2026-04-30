# OmegaTmPro

**OmegaTmPro** es una versión profesional y académicamente alineada de TurboMessage: un sistema de mensajería estilo correo electrónico en el que **gRPC + Protocol Buffers implementan el backend real** y **Django funciona únicamente como frontend web por medio de templates**.

El proyecto fue diseñado para cumplir los requisitos del Proyecto Omega sin alejarse innecesariamente de lo visto en clase: comunicación request-reply con gRPC, persistencia con SQLite, templates de Django, concurrencia controlada, separación clara entre frontend y backend, y documentación con Doxygen + Graphviz.

## Características principales

- Registro persistente de usuarios con contraseña hasheada mediante PBKDF2.
- Login por gRPC con token de sesión emitido por el servidor.
- Envío de correos entre usuarios existentes.
- Bandeja de entrada y bandeja de salida con máximo de 5 correos activos cada una.
- Error explícito cuando el receptor no existe, la bandeja de entrada está llena o la salida del emisor está llena.
- Lectura de correos de entrada y salida.
- Cambio automático de estado `no leído -> leído` únicamente cuando el receptor abre por primera vez el correo.
- Eliminación lógica independiente en entrada y salida.
- Persistencia completa en SQLite dentro de `data/omegatmpro.sqlite3`.
- Backend thread-safe: operaciones críticas de escritura protegidas con transacciones `BEGIN IMMEDIATE` y bloqueo de proceso.
- Frontend Django sin modelos de dominio: Django no guarda usuarios ni correos; solo guarda sesión web en cookie firmada.
- UI empresarial-formal, responsiva y usable.
- Documentación lista para Doxygen y Graphviz.
- Scripts PowerShell para Windows/PyCharm.

## Arquitectura resumida

```text
Navegador
   │ HTTP
   ▼
Django web frontend
   │ gRPC client stubs
   ▼
Servidor gRPC OmegaTmPro
   │ casos de uso
   ▼
Dominio + repositorios SQLite
```

La regla arquitectónica central es que Django no contiene la lógica de negocio. Las vistas de Django recopilan datos de formularios, llaman al servidor gRPC y renderizan templates. Toda decisión relevante —registro, autenticación, capacidad de bandejas, lectura, borrado y persistencia— se ejecuta en el backend gRPC.

## Requisitos

- Windows 10/11.
- Python 3.10 o superior. Recomendado: Python 3.13
- Doxygen y Graphviz para documentación HTML con diagramas.

## Instalación rápida en PowerShell

Abrir PowerShell en la carpeta del proyecto:

```powershell
cd C:\Ruta\OmegaTmPro
```

Crear el entorno e instalar dependencias:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si se usa Python 3.10 solo cambiar ese argumento


## Ejecución

### Terminal 1: backend gRPC

```powershell
.\.venv\Scripts\Activate.ps1
python -m omegatmpro.backend
```

Resultado esperado:

```text
OmegaTmPro gRPC backend escuchando en 127.0.0.1:50051
```

### Terminal 2: frontend Django

```powershell
.\.venv\Scripts\Activate.ps1
python manage.py runserver 127.0.0.1:8000
```

Abre en el navegador:

```text
http://127.0.0.1:8000/
```

## Prueba funcional mínima

1. Registra `usr1` con contraseña `12345678`.
2. Cierra sesión.
3. Registra `usr2` con contraseña `12345678`.
4. Entra como `usr1`.
5. Envía un correo a `usr2`.
6. Entra como `usr2`.
7. Abre la bandeja de entrada.
8. Abre el correo recibido: debe cambiar automáticamente a leído.
9. Borra el correo desde entrada.
10. Verifica que se conserva la persistencia al cerrar y volver a ejecutar ambos procesos.

## Scripts útiles

```powershell
.\scripts\setup_windows.ps1       # crea venv e instala dependencias
.\scripts\run_backend.ps1         # ejecuta backend gRPC
.\scripts\run_web.ps1             # ejecuta Django
.\scripts\test.ps1                # corre pruebas unitarias
.\scripts\generate_docs.ps1       # genera documentación Doxygen/Graphviz
.\scripts\reset_data.ps1          # borra la base de datos local
.\scripts\run_stress.ps1          # ejecuta prueba de estrés básica
```

## Regenerar stubs gRPC

Los stubs ya vienen incluidos para que el proyecto arranque inmediatamente. Si se modifica `protos/mensaje.proto`, regenerar así:

```powershell
python scripts\generate_grpc.py
```


## Documentación

La descripción académica está en:

```text
docs/DESCRIPCION_PROYECTO.md
```

La documentación técnica se genera con:

```powershell
.\scripts\generate_docs.ps1
```

Archivo inicial generado:

```text
docs\html\index.html
```

## Decisiones de diseño importantes

- **Django sin modelos de dominio:** no hay `models.py` con usuarios o correos. Se usa sesión firmada en cookie para guardar temporalmente `usuario` y `token` del navegador.
- **gRPC como backend:** todo flujo de negocio pasa por `Autenticador` o `Mensajeria` definidos en Protocol Buffers.
- **SQLite centralizado:** suficiente para un proyecto académico, portable y persistente. La operación de envío usa una transacción atómica para evitar condiciones de carrera.
- **Clean Architecture pragmática:** dominio, casos de uso, infraestructura y adaptadores están separados, sin sobredimensionar el proyecto.
- **UI:** HTML/CSS propio con templates de Django, sin requerir Node, React ni herramientas externas.

## Estructura

```text
OmegaTmPro/
├── config/                         # configuración Django
├── web/                            # frontend Django: forms, views, templates, static
├── omegatmpro/backend/             # backend gRPC y lógica de negocio
├── protos/                         # contrato Protocol Buffers
├── docs/                           # Doxygen, Graphviz y descripción de entrega
├── scripts/                        # comandos reproducibles para Windows
├── stress/                         # prueba concurrente básica por gRPC
├── tests/                          # pruebas unitarias
└── data/                           # base SQLite local, ignorada por git
```
