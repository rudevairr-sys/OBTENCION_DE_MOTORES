# Guía rápida de consulta

## 1. ¿Qué necesito?

| Necesidad | Consultar | Etapa |
|---|---|---|
| Ejecutar JavaScript / comprobar Node | Runtime Node y npm | T0 |
| Compilar frontend o TypeScript | Next.js, Vite, TypeScript, SWC, esbuild | T1 |
| Ejecutar tests, lint o formato | Vitest, fast-check, Testing Library, ESLint, Prettier | T2 |
| Analizar dependencias y SBOM | Knip, ts-morph, npm SBOM | T2 |
| Crear o validar una API | Fastify, Express, NestJS, Zod, Ajv, Swagger | T3 |
| Medir HTTP local | autocannon | T3 |
| Automatizar navegador | Playwright, Chromium, axe-core | T4 |
| Incorporar una dependencia nueva | Protocolo de crecimiento y adquisición | T5 |

## 2. Orden de actuación

1. Leer el catálogo y reutilizar lo que ya existe.
2. Comprobar el host actual y las restricciones del proyecto.
3. Seleccionar la capacidad mínima.
4. Si falta, abrir una propuesta de adquisición.
5. Ejecutar adquisición y verificación de integridad.
6. Restaurar en una base aislada.
7. Probar versión, funcionamiento e integración.
8. Aprobar y actualizar el catálogo solo con evidencia.

## 3. Diagnóstico rápido

| Señal | Qué hacer | Qué NO hacer |
|---|---|---|
| El paquete ya está en catálogo | Verificar hash y cobertura del lockfile. | Volver a descargarlo sin motivo. |
| `coverage` muestra una dependencia ausente | Identificar nombre, versión y URL exacta; preparar candidato. | Cambiar versiones del proyecto para que encaje. |
| SRI o SHA-256 no coincide | Bloquear y revisar origen/archivo. | Recalcular y aceptar el hash sin investigar. |
| Lockfile v1 o sin `resolved`/`integrity` | Adaptar el procedimiento y revisar el lockfile. | Fingir que el kit npm actual lo admite. |
| Hay scripts `preinstall` o `postinstall` | Inventariarlos y revisar si requieren un adaptador explícito. | Ejecutarlos automáticamente. |
| El artefacto de Actions ha caducado | Repetir la adquisición aprobada o localizar una copia archivada verificable. | Tratar el log como si fuera el ZIP. |
| La prueba funcional falla | Registrar `FAILED_VERIFICATION` y corregir antes de promover. | Marcar la herramienta como disponible. |
| El host cambió | Repetir probes y verificaciones pertinentes. | Heredar `AVAILABLE` de una sesión anterior. |

## 4. Comprobaciones mínimas antes de declarar disponibilidad

- [ ] El motor está en el catálogo aprobado.
- [ ] La fuente y la versión son conocidas.
- [ ] El archivo y el manifiesto pasan integridad.
- [ ] La plataforma coincide con el destino.
- [ ] El adaptador apunta a la ruta real de esta sesión.
- [ ] La prueba funcional declarada ha pasado.
- [ ] La integración requerida se ha probado, si aplica.
- [ ] El recibo y los logs se han conservado.

Si falta una casilla, informar el estado real y el bloqueo.

## 5. Solicitud breve para una futura tarea

Puedes describir la necesidad en lenguaje natural:

> Necesito utilizar [herramienta o resultado] para [objetivo]. Comprueba primero si ya está disponible en el catálogo. Si falta, identifica una fuente oficial, prepara una adquisición candidata y verifica integridad, compatibilidad y funcionamiento antes de proponer su admisión.

No es necesario que quien solicita el trabajo conozca el nombre del motor interno o el comando de recuperación.