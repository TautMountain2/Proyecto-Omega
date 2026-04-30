# Checklist de evaluación rápida

- [ ] Backend gRPC arranca en `127.0.0.1:50051`.
- [ ] Django arranca en `127.0.0.1:8000`.
- [ ] Registro crea usuario persistente.
- [ ] Login entrega token y permite entrar al panel.
- [ ] Envío falla si el receptor no existe.
- [ ] Envío falla si la entrada del receptor ya tiene 5 correos.
- [ ] Envío falla si la salida del emisor ya tiene 5 correos.
- [ ] El correo aparece en entrada del receptor y salida del emisor.
- [ ] El correo nuevo aparece como no leído.
- [ ] Al abrirlo desde entrada cambia a leído.
- [ ] Al abrirlo desde salida no cambia reglas del receptor.
- [ ] Borrado desde entrada oculta el correo al receptor.
- [ ] Borrado desde salida oculta el correo al emisor.
- [ ] Reiniciar los procesos no elimina usuarios ni correos.
- [ ] Django no contiene modelos de usuarios/correos.
- [ ] Doxygen genera HTML sin depender de internet.
