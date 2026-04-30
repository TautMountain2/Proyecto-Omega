# Runbook de ejecución

## Arranque normal

1. Abrir PowerShell en el proyecto.
2. Activar `.venv`.
3. Ejecutar backend: `python -m omegatmpro.backend`.
4. En otra terminal, ejecutar frontend: `python manage.py runserver 127.0.0.1:8000`.
5. Abrir `http://127.0.0.1:8000/`.

## Problemas comunes

### `No se pudo contactar al backend gRPC`
El servidor gRPC no está ejecutándose o el puerto no coincide. Inicia `python -m omegatmpro.backend`.

### `Token inválido o sesión expirada`
Cierra sesión e ingresa nuevamente. Los tokens viven en memoria del backend; si reinicias el backend, debes iniciar sesión otra vez.

### `bandeja llena`
Elimina correos de la bandeja correspondiente para liberar espacio.

### Cambié el `.proto` y falló el import
Ejecuta `python scripts\generate_grpc.py`. El script regenera los stubs y corrige el import relativo.
