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
5. Ejecutar adquisición autorizada, verificar integridad y conservar una copia persistente con lectura de vuelta según [el protocolo de conservación](07-conservacion-persistente.md).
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
| El artefacto de Actions ha caducado | Buscar primero una copia archivada con hash exacto; considerar otros intentos solo como candidatos distintos. Solicitar autorización para adquirir de nuevo si no hay copia utilizable. | Repetir automáticamente o tratar el log como si fuera el ZIP. |
| El ZIP sigue disponible, pero no tiene copia persistente | Recuperar, verificar y conservar en un destino autorizado con revisión de publicación si es público; verificar la lectura de vuelta. | Esperar a que caduque o declarar `PERSISTED_VERIFIED` solo por una subida. |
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
- [ ] El activo tiene una copia persistente verificable; si falta, registrar el bloqueo de conservación por separado del estado funcional.

Si falta una casilla, informar el estado real y el bloqueo.

## 5. Solicitud breve para una futura tarea

Puedes describir la necesidad en lenguaje natural:

> Necesito utilizar [herramienta o resultado] para [objetivo]. Comprueba primero si ya está disponible en el catálogo. Si falta, identifica una fuente oficial, prepara una adquisición candidata y verifica integridad, compatibilidad y funcionamiento antes de proponer su admisión.

No es necesario que quien solicita el trabajo conozca el nombre del motor interno o el comando de recuperación.

## 6. Uso por agentes y complementos

Para recuperar y ejecutar motores desde ChatGPT, Codex u otro agente, seguir la [guía de agentes y Workbenches](08-agentes-y-workbenches.md) y consultar primero el [inventario](../MOTORES/INVENTARIO.json). El complemento selecciona y restaura el motor según la tarea; el host debe permitir materializar sus archivos y ejecutar las pruebas.
