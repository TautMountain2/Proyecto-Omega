# Trazabilidad de requisitos

| Requisito | Implementación |
|---|---|
| Comunicaciones usando gRPC y Protocol Buffers | `protos/mensaje.proto`, `interfaces/grpc/servicers.py`, `web/grpc_client.py` |
| Django solo como frontend | `web/views.py`, templates HTML, sin modelos de usuarios/correos |
| Registro persistente | `SQLiteUserRepository.create` |
| Login | `AuthUseCases.login`, `Autenticador.Autenticar` |
| Bandeja entrada máximo 5 | `MAX_INBOX`, validación atómica en `SQLiteMessageRepository.send` |
| Bandeja salida máximo 5 | `MAX_OUTBOX`, validación atómica en `SQLiteMessageRepository.send` |
| Enviar a usuario existente | Verificación de receptor dentro de transacción |
| Leer entrada/salida | `ObtenerBandejaEntrada`, `ObtenerBandejaSalida`, `read_mail` |
| Borrar entrada/salida | `EliminarCorreo`, soft delete por bandeja |
| ID autogenerado de correo | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| Sin adjuntos | El contrato protobuf solo tiene asunto y contenido |
| Estado no leído/leído persistente | columna `is_read` en SQLite |
| Cambio a leído solo al leer | `read_mail` llama `Leido` únicamente al abrir correo de entrada |
| Persistencia aunque clientes cierren | SQLite en `data/omegatmpro.sqlite3` |
| Concurrencia sin condiciones de carrera | transacciones `BEGIN IMMEDIATE` y `RLock` |
