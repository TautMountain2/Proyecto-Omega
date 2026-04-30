# Descripción del proyecto OmegaTmPro

## Introducción breve

OmegaTmPro es un servicio de mensajería distribuida inspirado en un servidor de correos con restricciones académicas específicas. El sistema permite que usuarios persistentes se registren, inicien sesión, envíen correos a otros usuarios existentes, consulten bandejas de entrada y salida, lean mensajes, borren correos y conserven el estado persistente de lectura. La implementación usa gRPC y Protocol Buffers como mecanismo principal de comunicación entre procesos, mientras que Django se usa exclusivamente como interfaz web para el usuario final mediante templates.

El objetivo del proyecto es cumplir la funcionalidad solicitada sin convertir Django en el dueño de los datos de negocio. Por ello, los usuarios y correos no se implementan con modelos de Django. La persistencia vive en el backend gRPC usando SQLite, y las vistas de Django solo actúan como cliente del servicio remoto.

## Descripción de la arquitectura del sistema

La arquitectura se divide en dos procesos. El primer proceso es el backend gRPC, responsable de exponer dos servicios: `Autenticador`, para registro e inicio de sesión, y `Mensajeria`, para bandejas, envío, lectura y eliminación de correos. El contrato de comunicación se define en `protos/mensaje.proto` y los stubs Python se generan con `grpcio-tools`.

Internamente, el backend sigue una Clean Architecture pragmática. El paquete `domain` contiene entidades y validaciones del negocio; `application` contiene casos de uso; `infrastructure` contiene persistencia SQLite y seguridad; e `interfaces.grpc` adapta las llamadas remotas al núcleo de aplicación. Esta separación permite que las reglas del proyecto se puedan probar sin depender de Django ni del transporte gRPC.

El segundo proceso es el frontend Django. Este proceso recibe solicitudes HTTP, muestra formularios, guarda temporalmente el usuario y token en una sesión firmada por cookie, consume el backend mediante stubs gRPC y renderiza templates. Django no define modelos de usuario ni de correo, evitando romper la restricción de que Django debe actuar como frontend.

Para evitar condiciones de carrera, el envío de correos se ejecuta en una transacción SQLite `BEGIN IMMEDIATE`: se valida la existencia del receptor, se cuentan los correos activos de entrada y salida, y se inserta el nuevo correo como una unidad atómica. Esto impide que dos solicitudes concurrentes superen el límite de cinco correos por bandeja.

## Conclusiones breves

OmegaTmPro cumple la separación principal solicitada: gRPC implementa el backend y Django proporciona la interfaz web. El proyecto conserva simplicidad académica, pero incorpora prácticas profesionales: contratos explícitos con Protocol Buffers, persistencia transaccional, hashing de contraseñas, estructura mantenible, UI usable, documentación técnica y scripts reproducibles para ejecución en Windows.
