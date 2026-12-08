# Protocolo de adquisición gobernada

## 1. Propósito

Obtener herramientas de desarrollo de forma reproducible y controlada, conservando su origen, versión, dependencias, integridad y evidencia de funcionamiento. El protocolo se basa en el ciclo de crecimiento del PHOENIX JavaScript & TypeScript Tools Workbench.

No se debe adquirir una herramienta solo porque sea popular o esté disponible. Primero se identifica una necesidad concreta y se comprueba si el catálogo ya la cubre.

## 2. Principios

- **Identidad y ámbito:** el Workbench sigue siendo un instrumento especializado; no se convierte en otro agente ni queda subordinado a un proyecto consumidor.
- **Selección mínima:** incorporar solo la capacidad necesaria.
- **Modularidad:** conservar perfiles y paquetes independientes cuando sea posible.
- **Ejecución real:** una ficha o un ZIP no prueban funcionamiento.
- **Reproducibilidad:** fijar versiones, plataforma, lockfile y dependencias.
- **Integridad:** verificar procedencia, SRI y SHA-256.
- **Evolución conservadora:** no sustituir versiones anteriores ni romper contratos sin decisión explícita.
- **Continuidad:** recuperar catálogo, política, versión e inventario antes de ampliar.

## 3. Flujo completo

### Paso 0 — Recuperar el estado existente

Antes de buscar o descargar:

1. Leer identidad, constitución, política de admisión, catálogo, fuentes dinámicas y changelog.
2. Consultar el inventario real de activos y versiones ya adquiridas.
3. Comprobar la versión instalada y la plataforma de destino.
4. Identificar las pruebas que ya existen y los contratos que no deben cambiar.

Resultado: necesidad confirmada o resuelta reutilizando una capacidad existente.

### Paso 1 — Definir la necesidad

Especificar el resultado, proyecto o perfil, plataforma, versión permitida, dependencias, restricciones de red/licencia/tamaño y pruebas positivas y negativas. Si no hay una necesidad concreta, no se abre una adquisición.

### Paso 2 — Descubrir una fuente válida

Priorizar documentación y repositorios oficiales. Para npm, el kit de adquisición de referencia solo acepta archivos `.tgz` servidos por `https://registry.npmjs.org/`.

Registrar fuente original, versión, licencia declarada, requisitos de Node, plataforma, dependencias y scripts de ciclo de vida. Una búsqueda externa produce un **candidato**, no una capacidad aprobada.

Fuentes oficiales:

- Node.js: https://nodejs.org/en/download/releases
- npm: https://docs.npmjs.com/
- Registro npm: https://registry.npmjs.org/
- TypeScript: https://www.typescriptlang.org/docs/
- Playwright: https://playwright.dev/docs/browsers

### Paso 3 — Fijar el cierre de dependencias

Para el flujo npm:

1. El proyecto debe tener `package.json` y `package-lock.json`.
2. El kit admite lockfile versión 2 o 3.
3. Se utilizan `resolved` e `integrity` del lockfile; no se sustituyen por una versión aproximada.
4. Se omiten dependencias opcionales incompatibles con Linux x64 glibc.
5. Si un paquete no tiene URL pública aprobada o integridad fijada, se bloquea la adquisición.
6. Paquetes privados, dependencias Git y otros registros requieren un procedimiento separado; no se deben resolver introduciendo credenciales en este flujo.

No convertir rangos como `^5` o `~2` en una garantía de reproducibilidad. La resolución concreta queda fijada en el lockfile.

### Paso 4 — Adquirir en un entorno aislado

La adquisición puede ejecutarse en GitHub Actions sobre un runner temporal. El job debe utilizar una rama de trabajo o ejecución manual, declarar permisos mínimos, fijar Node y Python, descargar solo de fuentes permitidas, limitar concurrencia/tamaño/tiempo, evitar scripts arbitrarios, producir manifiesto y artefacto candidato y no publicar releases ni modificar el catálogo automáticamente.

El kit `scripts/acquire.py` del Workbench limita cada paquete a 130 MiB, el conjunto descargado a 3 GiB y la concurrencia a 1–8 workers. Comprueba SRI, calcula SHA-256, valida nombre y versión del manifiesto interno del paquete y rechaza rutas o tipos de entrada no admitidos.

### Paso 5 — Verificar el candidato

| Control | Evidencia esperada |
|---|---|
| Origen | URL HTTPS permitida y metadatos de procedencia. |
| Resolución | Nombre y versión coinciden con el lockfile. |
| SRI | El contenido coincide con el `integrity` del lockfile. |
| SHA-256 | Hash calculado y registrado para cada archivo y el ZIP. |
| Tamaño | Bytes reales coinciden con el manifiesto. |
| Archivo | Sin rutas absolutas, traversal ni entradas especiales inesperadas. |
| Scripts | Scripts de ciclo de vida inventariados; no ejecutados durante la adquisición. |
| Dependencias | Cierre consistente con el lockfile. |

Si falla una comprobación, el candidato queda `BLOCKED` o `REJECTED` con su causa. No se corrige un hash manualmente para forzar aceptación.

### Paso 6 — Restaurar y probar

Restaurar el activo en una base propia y aislada del Workbench. Comprobar integridad y versión, y ejecutar las pruebas declaradas para la capacidad.

Para un proyecto npm, la instalación de referencia es `npm ci --offline --ignore-scripts`. El Workbench exige un lockfile compatible y conserva el lockfile original. Después ejecuta únicamente el script solicitado (`typecheck`, `build`, `test` o `lint`) si el proyecto lo declara.

La prueba debe distinguir:

- **positiva:** la operación válida funciona;
- **negativa:** una entrada, archivo o estado inválido se rechaza;
- **integración:** el motor funciona con el adaptador o proyecto real previsto.

### Paso 7 — Aprobar y conservar

Después de la verificación local: revisar la ficha y los resultados; aprobar explícitamente; actualizar catálogo e índice de capacidades; conservar original, hashes, manifiesto, recibos y pruebas; mantener versiones anteriores y rollback; actualizar changelog y versión SemVer.

Criterio SemVer de referencia: ampliación compatible = minor; reparación compatible = patch; cambio incompatible = major. Mantener prerelease mientras la release siga siendo candidata.

## 4. Estados: adquisición y capacidad operativa

### Estados del crecimiento

`DISCOVERED → CANDIDATE → ACQUIRED → VERIFIED_LOCAL → APPROVED → READY_CURRENT_HOST`

- `DISCOVERED`: herramienta localizada.
- `CANDIDATE`: necesidad, fuente y versión propuestas.
- `ACQUIRED`: original archivado con metadatos.
- `VERIFIED_LOCAL`: integridad y pruebas locales superadas.
- `APPROVED`: incorporación autorizada en el catálogo.
- `READY_CURRENT_HOST`: disponible y comprobada en el host actual.

`REJECTED` y `BLOCKED` conservan la razón. No hay descargas ni aprendizaje de fondo.

### Estados de una capacidad (PWCC)

| Estado | Qué demuestra |
|---|---|
| `DECLARED` | Hay una ficha en el catálogo. |
| `ACQUIRED` | El original está archivado con procedencia y hash. |
| `RESTORED` | Se recuperó en una base del Workbench. |
| `BOUND` | El adaptador conoce la ruta y versión reales de esta sesión. |
| `AVAILABLE` | El host puede invocar la capacidad y pasa el probe. |
| `VERIFIED` | Pasó el nivel de prueba declarado. |
| `USED` | Se ejecutó una operación concreta; es un evento, no un estado permanente. |

Excepciones: `MISSING`, `STALE`, `DEGRADED`, `BLOCKED` y `FAILED_VERIFICATION`. Niveles de verificación: `INTEGRITY`, `VERSION`, `FUNCTIONAL` e `INTEGRATION`. No elevar un nivel al siguiente sin evidencia.

## 5. Rollback y no regresión

- No borrar activos anteriores durante una ampliación.
- No sobrescribir una versión con otra bajo el mismo identificador.
- Mantener catálogo y manifiestos versionados.
- Si el nuevo motor falla, retirar la referencia candidata y volver al último activo aprobado.
- Repetir pruebas de regresión de las capacidades que comparten dependencias.
- Registrar qué se revirtió y qué evidencia motivó la decisión.

## 6. Comandos de referencia

`BASE`, `ARCHIVO` y `PROYECTO` deben sustituirse por rutas observadas y autorizadas; no son rutas garantizadas en todos los chats.

```bash
python3 scripts/workbench.py plan "necesito pruebas de API y validación de contratos"
python3 scripts/workbench.py --base BASE status
python3 scripts/workbench.py --base BASE verify
python3 scripts/workbench.py --base BASE coverage PROYECTO
python3 scripts/workbench.py --base BASE find-package zod --version VERSION
python3 scripts/workbench.py --base BASE check-project PROYECTO test
python3 scripts/workbench.py --base BASE check-engine backend
python3 scripts/workbench.py --base BASE cycle --assets DIRECTORIO_ACTIVOS
```

La recuperación utiliza `restore ASSET_ID ARCHIVO`; solo se restauran activos aprobados por el catálogo. Un ZIP candidato nuevo no se convierte automáticamente en activo aprobado.

## 7. Cuándo detenerse

Detener la promoción si falta fuente verificable, licencia declarada, versión exacta, integridad, compatibilidad de plataforma, prueba funcional, autorización o evidencia de no regresión. Informar el bloqueo concreto en lugar de declarar la herramienta disponible.