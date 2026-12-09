# OBTENCION_DE_MOTORES

Guía práctica para descubrir, adquirir, verificar y preparar motores y herramientas reutilizables. La primera aplicación documentada es **PHOENIX JavaScript & TypeScript Tools Workbench 0.1.0-rc.1**.

Este repositorio es una **base de conocimiento operativa**: explica el proceso y conserva ejemplos para futuras recuperaciones. No es el Workbench, no instala herramientas por sí solo y no sustituye su catálogo aprobado.

## Objetivo

Que una futura tarea pueda responder, sin improvisar, a estas preguntas:

1. ¿La herramienta ya existe en el catálogo o en un activo recuperable?
2. ¿Qué versión, plataforma y dependencias necesita?
3. ¿Cómo se obtiene el original desde una fuente permitida?
4. ¿Cómo se comprueba su integridad y procedencia?
5. ¿Cómo se prueba sin ejecutar scripts arbitrarios?
6. ¿Qué evidencia permite aprobarla y volver a utilizarla?

## Ruta de trabajo

1. **Buscar antes de adquirir.** Consultar catálogo, inventario y versiones existentes.
2. **Definir el resultado.** Elegir solo el motor/capacidad necesario; no descargar un stack completo por rutina.
3. **Preparar la adquisición.** Fijar plataforma, versiones, lockfile y fuentes oficiales.
4. **Adquirir en un entorno aislado.** Usar GitHub Actions como runner temporal cuando sea necesario.
5. **Verificar.** Contrastar SRI, SHA-256, tamaño, identidad del paquete y contenido del archivo.
6. **Probar.** Restaurar en una base propia y ejecutar pruebas positivas y negativas.
7. **Aprobar y conservar.** Versionar catálogo, recibos, hashes y procedimiento de rollback.

## Documentación

| Documento | Para qué sirve |
|---|---|
| [Protocolo de adquisición](docs/01-protocolo-de-adquisicion.md) | Procedimiento completo y estados de aceptación. |
| [GitHub Actions](docs/02-github-actions.md) | Diseño del workflow, ejecución, artefactos y plantilla. |
| [Ejemplos y perfiles](docs/03-ejemplos-y-perfiles.md) | Casos T0–T5 y comandos de referencia. |
| [Estado y evidencias](docs/04-estado-y-evidencias.md) | Versiones, hashes, pruebas observadas y límites conocidos. |
| [Plantilla de alta](docs/05-plantilla-alta-motor.md) | Ficha para proponer un motor nuevo sin perder trazabilidad. |
| [Guía rápida](docs/06-guia-rapida.md) | Qué consultar según la necesidad y cómo actuar ante fallos. |
| [Reserva binaria persistente y transporte](docs/07-reserva-binaria-persistente.md) | Custodia de originales en Release Assets, transporte temporal y recuperación verificada sin repetir adquisiciones. |

## Regla de aceptación

**Encontrar o descargar un archivo no demuestra que una herramienta esté disponible ni que funcione.** Se deben distinguir adquisición, restauración, binding, disponibilidad, verificación funcional e integración. Una capacidad solo se declara lista en el host actual cuando la evidencia de esa sesión lo demuestra.

## Alcance de esta documentación

- Dominio inicial: JavaScript y TypeScript, gestor npm y objetivo Linux x86_64 con glibc.
- El catálogo y los activos aprobados del Workbench siguen siendo la fuente de verdad técnica.
- Los ejemplos de versiones y hashes son una fotografía de referencia, no una recomendación para actualizar automáticamente.
- No se incluyen binarios, ZIP de dependencias, credenciales ni artefactos de Actions.
- La plantilla de workflow de la documentación no está instalada ni activada en este repositorio.

## Referencia

Protocolo consultado: PHOENIX JavaScript & TypeScript Tools Workbench `0.1.0-rc.1`; documentación de referencia preparada el 8 de diciembre de 2026. Antes de repetir una adquisición, comprobar el catálogo y las fuentes oficiales vigentes.