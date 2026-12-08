# OBTENCION_DE_MOTORES

Guía práctica para descubrir, adquirir, verificar y preparar motores y herramientas reutilizables. La primera aplicación documentada es **PHOENIX JavaScript & TypeScript Tools Workbench 0.1.0-rc.1**.

Este repositorio es una **base de conocimiento operativa y archivo reutilizable de motores**. Su documentación y herramientas están orientadas a cualquier persona que quiera adquirir, verificar y recuperar dependencias sin repetir descargas. No es el Workbench, no instala herramientas por sí solo y no sustituye su catálogo aprobado.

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
5. **Verificar y conservar el candidato.** Contrastar SRI, SHA-256, tamaño, identidad del paquete y contenido del archivo; verificar una copia persistente antes de cerrar la adquisición.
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
| [Conservación persistente](docs/07-conservacion-persistente.md) | Archivo por versión, clasificación de publicación, manifiesto, recuperación y lectura de vuelta. |
| [Agentes y complementos](docs/08-agentes-y-workbenches.md) | Recuperar, instalar y ejecutar motores en el entorno de un agente, con ChatGPT/Codex como ejemplo. |
| [Inventario público](MOTORES/INVENTARIO.json) | Índice de activos publicados y comprobados; comienza vacío hasta completar el archivo remoto. |

## Regla de aceptación

**Encontrar o descargar un archivo no demuestra que una herramienta esté disponible ni que funcione.** Se deben distinguir adquisición, restauración, binding, disponibilidad, verificación funcional e integración. Una capacidad solo se declara lista en el host actual cuando la evidencia de esa sesión lo demuestra.

## Alcance de esta documentación

- Dominio inicial: JavaScript y TypeScript, gestor npm y objetivo Linux x86_64 con glibc.
- El catálogo y los activos aprobados del Workbench siguen siendo la fuente de verdad técnica.
- Los ejemplos de versiones y hashes son una fotografía de referencia, no una recomendación para actualizar automáticamente.
- Los binarios solo se incorporan a este repositorio público si se comprueban su procedencia pública, ausencia de información privada y condiciones de redistribución. No se incluyen credenciales ni datos privados. Los activos pendientes de revisión no se publican.
- La plantilla de workflow de la documentación no está instalada ni activada en este repositorio. La conservación es una fase separada; no publica ni ejecuta workflows automáticamente.

## Empezar sin disponer de un Workbench

1. Consulta la [guía rápida](docs/06-guia-rapida.md) y el [protocolo de conservación](docs/07-conservacion-persistente.md).
2. Identifica el ecosistema, la versión y la plataforma que necesitas. Busca primero un conjunto ya archivado; no ejecutes una adquisición si existe una copia válida.
3. Para verificar un conjunto, descarga su manifiesto y archivos, consulta el SHA-256 del manifiesto fijado en un commit de confianza y usa `python3 scripts/conservar_activos.py verify --directory DIRECTORIO --manifest-sha256 HASH`.
4. Si el conjunto se almacena por fragmentos, usa `scripts/fragmentar_activo.py join` según la guía. Después verifica la integridad y aplica las pruebas de restauración propias de tu ecosistema.

Los scripts de conservación y fragmentación usan Python 3 (biblioteca estándar); no necesitan instalar dependencias, ejecutar Actions ni disponer de una cuenta de pago. La descarga de activos públicos depende de que estén efectivamente publicados y disponibles. Para redistribuir motores de terceros, se mantienen sus licencias originales; no se presume una licencia de redistribución para el código propio del repositorio hasta que su titular la establezca expresamente.

## Utilizar motores desde un agente de IA

La [guía de agentes y Workbenches](docs/08-agentes-y-workbenches.md) explica cómo construir un complemento instrumental, recuperar los originales verificados desde el repositorio, restaurarlos en un entorno compatible y exponer capacidades para tareas reales. Sirve de punto de partida para Go, Rust, Python y otros ecosistemas; no implica que esos motores estén ya adquiridos o instalados.

## Referencia

Protocolo consultado: PHOENIX JavaScript & TypeScript Tools Workbench `0.1.0-rc.1`; documentación de referencia preparada el 8 de diciembre de 2026. Antes de repetir una adquisición, comprobar el catálogo y las fuentes oficiales vigentes.