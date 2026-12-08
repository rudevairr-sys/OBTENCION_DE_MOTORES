# Ejemplos y perfiles de motores

Los perfiles siguientes proceden del catálogo y de las pruebas de referencia del PHOENIX JavaScript & TypeScript Tools Workbench. Son combinaciones de ejemplo, no una obligación de instalar todos sus paquetes.

## 1. Mapa de perfiles

| Etapa | Perfil o motor | Herramientas de referencia | Cuándo seleccionarlo |
|---|---|---|---|
| T0 | Runtime | Node.js, npm, `node:test` | Ejecutar JavaScript y comprobar el runtime. |
| T1 | Frontend | TypeScript, React, Next.js, Vite, SWC, esbuild, Sharp, tsx | Compilar o construir aplicaciones web. |
| T2 | Calidad | Vitest, fast-check, Testing Library, jsdom, ESLint, Prettier, ts-morph, Knip | Tests, propiedades, lint, formato y análisis de código. |
| T2 | Supply chain | npm SBOM | Generar inventario de componentes de software. |
| T3 | Backend | Fastify, Express, NestJS | Crear y probar APIs HTTP. |
| T3 | Contratos | Zod, Ajv, `@fastify/swagger` | Validar datos y documentar contratos. |
| T3 | Rendimiento | autocannon | Medir carga HTTP local de forma acotada. |
| T4 | Navegador | Playwright, Chromium, axe-core | Pruebas E2E, interacción, viewport y accesibilidad. |
| T5 | Crecimiento | `acquire.py`, pack npm delta | Proponer y verificar dependencias nuevas. |

## 2. Ejemplo: seleccionar el motor adecuado

Necesidad: validar entradas y probar una API HTTP.

```bash
python3 scripts/workbench.py plan "validar contratos y probar una API HTTP"
```

La selección esperada se orienta a T3: backend y contratos. No hace falta restaurar Chromium ni el perfil frontend para esta tarea.

## 3. Ejemplo: comprobar cobertura de un proyecto

```bash
python3 scripts/workbench.py --base BASE coverage PROYECTO
```

El resultado lista dependencias exactas que faltan. Si no hay ausencias, el inventario cubre el lockfile para la plataforma admitida. Si hay ausencias, no se debe cambiar la versión del proyecto silenciosamente: identificar el paquete y preparar una adquisición candidata.

## 4. Ejemplo: localizar una versión exacta

```bash
python3 scripts/workbench.py --base BASE find-package typescript --version 5.9.3
```

La búsqueda se realiza sobre los packs restaurados. Un resultado indica que la versión figura en el inventario; todavía debe comprobarse que el pack está íntegro y que el proyecto concreto la necesita.

## 5. Ejemplo: restaurar Node y el pack npm

```bash
python3 scripts/workbench.py --base BASE restore node-runtime ARCHIVO_NODE
python3 scripts/workbench.py --base BASE restore npm-acquisition ARCHIVO_NPM
python3 scripts/workbench.py --base BASE verify
python3 scripts/workbench.py --base BASE status
```

Los archivos `ARCHIVO_NODE` y `ARCHIVO_NPM` deben ser los originales exactos indicados por el catálogo aprobado. La restauración verifica tamaño y SHA-256; no se debe sustituir un archivo por otro que tenga el mismo nombre.

## 6. Ejemplo: comprobar un proyecto sin cambiar su lockfile

```bash
python3 scripts/workbench.py --base BASE check-project PROYECTO test
python3 scripts/workbench.py --base BASE check-project PROYECTO typecheck
```

El Workbench crea una copia dentro de su base, excluye archivos sensibles como `.env`, instala offline con `npm ci --ignore-scripts` y ejecuta el script solicitado. El proyecto debe declarar `test` o `typecheck` en `package.json`. La ejecución no modifica el proyecto original.

## 7. Ejemplo: pruebas de navegador

```bash
python3 scripts/workbench.py --base BASE restore browser ARCHIVO_BROWSER
python3 scripts/workbench.py --base BASE check-engine browser
```

El perfil T4 utiliza Playwright y Chromium. La prueba funcional de referencia abrió un servidor local, interactuó con la página, comprobó un viewport móvil y ejecutó un análisis axe sobre un fixture. Esto no equivale a una auditoría completa de accesibilidad de cualquier aplicación.

## 8. Ejemplo: proponer una herramienta nueva

Si una dependencia no está en el catálogo, el kit de adquisición separado puede preparar un candidato a partir del lockfile:

```bash
python3 scripts/acquire.py --project PROYECTO --output CANDIDATO.zip --workers 6
```

El resultado tiene estado `CANDIDATE_NOT_ADMITTED`. El ZIP no se debe restaurar como si ya fuera un activo aprobado. Primero se revisan el manifiesto, origen, licencia declarada, scripts, hashes, tamaño, compatibilidad y pruebas. Después se decide si se actualiza el catálogo.

## 9. Ejemplo: crecimiento T5

La aceptación del Workbench registra un pack delta de 170 entradas, 135 adicionales y 657 versiones únicas en el inventario agregado. También registra preservación de hashes anteriores y adquisición de TypeScript 5.8.3, instalado y ejecutado offline.

Este ejemplo demuestra una ampliación controlada del inventario. No significa que todas las versiones futuras de TypeScript o de otros paquetes estén adquiridas.

## 10. Reglas para reutilizar los ejemplos

- Comprobar primero el catálogo actual; los ejemplos son una referencia histórica.
- Respetar el lockfile del proyecto consumidor.
- No copiar una versión de ejemplo si el proyecto exige otra.
- No descargar perfiles completos si solo se necesita una herramienta.
- Repetir las comprobaciones en una sesión nueva; no heredar disponibilidad de otro host.
- Registrar comando, resultado, versión, hashes y recibo de la ejecución.