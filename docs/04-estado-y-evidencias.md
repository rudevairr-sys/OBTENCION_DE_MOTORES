# Estado de referencia y evidencias

## 1. Identificación

- Instrumento: PHOENIX JavaScript & TypeScript Tools Workbench.
- Versión consultada: `0.1.0-rc.1`.
- Estado: release candidata con pruebas documentadas; no certificación universal.
- Fecha de la aceptación de referencia: 2 de diciembre de 2026.
- Fecha de esta fotografía documental: 8 de diciembre de 2026.

Los hashes siguientes identifican los activos aprobados del catálogo del Workbench. Solo son útiles si se dispone exactamente de esos archivos.

## 2. Activos aprobados de referencia

| ID | Archivo | Versión | Tamaño (bytes) | SHA-256 |
|---|---|---:|---:|---|
| `node-runtime` | `node-v22.16.0-linux-x64.tar.gz` | 22.16.0 | 54,799,832 | `fb870226119d47378fa9c92c4535389c72dae14fcc7b47e6fdcc82c43de5a547` |
| `npm-acquisition` | `PHOENIX_JS_TS_NPM_ACQUISITION_20261202.zip` | 1.0.0 | 187,454,032 | `4c4c31f3cb1217689ef6bf0f01fc51f26bc0e21c2612075b31a1e005f28f2048` |
| `browser` | `PHOENIX_JS_TS_CHROMIUM_ACQUISITION_20261202.zip` | 1.57.0 | 106,517,281 | `b351599aec0f09a8a6143026c1c601702d355bf834935696dc435b02aba06437` |
| `npm-recovered` | `PHOENIX_JS_TS_NPM_RECOVERED_1.0.0.zip` | 1.0.0 | 45,455,786 | `9f8bb50ce55bcaf3d0ac06915b4b206e6cb96f8d46a2f2a6d45deacacd2faf79` |

El runtime restaurado corresponde a Node `22.16.0` y npm `10.9.2`. El destino aprobado es Linux x86_64 con glibc compatible.

**Recuperabilidad de los cuatro activos:** el catálogo `CATALOG.json` del Workbench fija sus rutas en la Biblioteca y `evidence/library-readback.json` registra una lectura histórica correcta de sus bytes y hashes. En esta revisión se han contrastado los cuatro registros con la tabla; no se ha podido enumerar la Biblioteca global ni revalidar sus bytes actuales. Estado: `APPROVED_REFERENCE`, disponibilidad actual pendiente. Buscar esas copias antes de cualquier nueva adquisición. El manifiesto de recuperación detallado se conserva en el expediente privado de la revisión.

## 3. Evidencia de GitHub Actions

En la ejecución de adquisición de referencia, el log del job registró:

- 524 paquetes npm adquiridos;
- cero errores de adquisición;
- cinco perfiles resueltos;
- 540 archivos incluidos en el artefacto de fuentes npm;
- artefacto npm de 187,720,266 bytes;
- artefacto Chromium de 106,503,647 bytes;
- ambos artefactos finalizaron su subida correctamente.

El run de referencia fue `46800526132`, con intento exitoso 2. Los ZIP creados por Actions son artefactos de ejecución; sus tamaños no deben confundirse con los activos catalogados en la tabla anterior.

**Disponibilidad histórica (intento 2):** `retention-days: 1`; sus dos ZIP no estaban disponibles en la fotografía documental inicial. No se ha recuperado una copia exacta de esos ZIP de Actions.

**Nueva observación del 8 de diciembre de 2026:** el mismo run tiene un intento 3 exitoso que ya existía antes de esta revisión. Se recuperaron sus dos artefactos en una base temporal, sin iniciar workflows ni repetir adquisiciones. Ambos ZIP coincidieron con los SHA-256 del servicio; se verificaron 524 entradas npm, sus SRI y hashes, los cinco lockfiles y 294 archivos de Chromium. Son candidatos distintos de los activos aprobados anteriores. La evidencia detallada de la adquisición se conserva en el expediente de revisión; el índice público solo recogerá datos expresamente revisados y publicables.

Estado de conservación de esos candidatos en esta revisión: `INTEGRITY_VERIFIED_LOCAL`; `ARCHIVE_PENDING` hasta superar la revisión de privacidad y redistribución, recibir autorización de publicación en el destino persistente y verificar una descarga de vuelta. No afirmar que los ZIP aprobados originales han sido recuperados ni que la nueva copia constituye aprobación funcional.

La corrección es conservar los originales antes de que caduquen y recuperar copias ya existentes por hash. Solo proponer repetir una adquisición si se ha agotado la recuperación y existe autorización expresa. Ver [protocolo de conservación](07-conservacion-persistente.md).

## 4. Aceptación T0–T5

| Etapa | Alcance comprobado |
|---|---|
| T0 | Restauración de Node 22.16.0, npm 10.9.2 y prueba con Node Test Runner. |
| T1 | Instalación offline con lock exacto, TypeScript, SWC y Sharp; build de Next.js y Vite, incluyendo esbuild y tsx. |
| T2 | Vitest, fast-check, Testing Library/jsdom, ESLint, Prettier, ts-morph, Knip en comprobación de versión y SBOM CycloneDX npm. |
| T3 | Fastify/Swagger, Express y NestJS con HTTP local; Zod/Ajv y autocannon con 10 solicitudes. |
| T4 | Chromium y Playwright reales contra un servidor local; interacción, viewport móvil, análisis axe de fixture y captura. |
| T5 | Pack delta: 170 entradas, 135 adicionales y 657 versiones únicas en el inventario agregado; preservación de hashes previos y TypeScript 5.8.3 ejecutado offline. |

La aceptación registra también cuatro activos recuperados con tamaño y hash exactos y una reentrada en otra base del mismo host con T0–T5 verificados. No demuestra disponibilidad automática en un chat o host distinto.

## 5. Restricciones conocidas

- Host de referencia: Linux x86_64, glibc `>= 2.28`, Python `>= 3.12` y permisos para ejecutar procesos y, cuando aplique, acceder a HTTP local.
- La restauración inicial está orientada a npm. Workspaces locales, gestores alternativos, dependencias Git y paquetes privados necesitan adaptación explícita.
- La instalación offline con `--ignore-scripts` no ejecuta lifecycle scripts de npm, pero no constituye un sandbox de red para código de terceros.
- Knip fue comprobado solo a nivel de versión en esta aceptación.
- ESLint 9 emitió un aviso de fin de soporte; se conserva como baseline exacta hasta una evolución gobernada.
- No se declara una auditoría completa de vulnerabilidades ni una evaluación jurídica de licencias.
- No se corrigió DNS y no se probaron ni incorporaron todos los candidatos futuros.
- Las pruebas cubren los fixtures y escenarios indicados; no certifican cualquier aplicación ni preparación para producción.

## 6. Cómo interpretar esta evidencia

La evidencia es histórica y de alcance definido. Antes de usar el Workbench en una sesión nueva: comprobar host y plataforma; verificar hashes; comprobar Node y npm reales; ejecutar `status`, `verify` y `discover`; ejecutar el bloque de aceptación pertinente; comunicar cualquier capacidad ausente, degradada o bloqueada.

No afirmar `READY_CURRENT_HOST` por el hecho de que esta documentación exista o porque una prueba histórica terminara correctamente.