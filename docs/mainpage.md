# OmegaTmPro {#mainpage}

OmegaTmPro es un proyecto académico de mensajería distribuida. La implementación divide responsabilidades en dos procesos:

- **Backend gRPC:** contiene reglas de negocio, persistencia, concurrencia y contrato Protocol Buffers.
- **Frontend Django:** renderiza templates, procesa formularios y llama al backend por gRPC.

## Diagrama general

\dotfile architecture.dot

## Principios usados

- Separación de dominio, casos de uso, infraestructura y adaptadores.
- Inversión de dependencias: los casos de uso dependen de puertos, no de SQLite ni gRPC.
- Persistencia fuera de Django para respetar el enunciado.
- Transacciones atómicas para proteger capacidad de bandejas.
