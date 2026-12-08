# Obtención de herramientas mediante GitHub Actions

## 1. Qué hace Actions y qué no hace

GitHub Actions proporciona un runner temporal donde ejecutar el proceso de adquisición. Puede descargar originales, verificar paquetes, crear un ZIP y publicarlo como artefacto de una ejecución.

Actions **no** instala por sí mismo el motor en el Workbench, no demuestra que el paquete funcione en el host consumidor y no convierte un artefacto en una incorporación aprobada.

Flujo:

`workflow → runner aislado → adquisición → verificaciones → artefacto temporal → descarga → copia persistente autorizada → lectura de vuelta por hash → restauración local → pruebas → aprobación`

## 2. Diseño recomendado

1. Usar `workflow_dispatch` para adquisiciones deliberadas o una rama de adquisición aislada.
2. Ejecutar en una imagen conocida, por ejemplo `ubuntu-24.04`, si coincide con el destino real.
3. Fijar Node, Python y lockfiles.
4. Dar solo los permisos imprescindibles. Para descargar paquetes públicos y subir artefactos de la ejecución, empezar con `contents: read`; no conceder escritura del repositorio si no se necesita.
5. No almacenar credenciales npm para paquetes públicos.
6. Limitar tiempo, concurrencia, tamaño y workers.
7. No ejecutar lifecycle scripts arbitrarios.
8. Subir manifiesto, checksums, lockfiles y originales como artefacto separado. Identificar run, intento, ID del artefacto y caducidad; conservar antes de esta fecha según el [protocolo persistente](07-conservacion-persistente.md).
9. No crear releases, publicar paquetes, actualizar `main` ni aprobar el catálogo desde el job de adquisición.
10. En workflows de producción, fijar las acciones de terceros a un SHA completo revisado; las etiquetas `@v4` de los ejemplos son más legibles, pero menos estrictas.

Documentación oficial:

- Sintaxis de workflows: https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions
- `setup-node`: https://github.com/actions/setup-node
- `upload-artifact`: https://github.com/actions/upload-artifact

## 3. Ejecución de referencia observada

El Workbench tiene una adquisición real de referencia ejecutada en GitHub Actions:

| Dato | Resultado observado |
|---|---|
| Workflow | `PHOENIX JS TS offline asset acquisition` |
| Runner | `ubuntu-24.04` |
| Node | `22.16.0` |
| Evento | Push en una rama aislada de adquisición |
| Estado | `completed / success`, intento 2 |
| Fecha del intento exitoso | 5 de diciembre de 2026 |
| Paquetes npm adquiridos | 524 |
| Errores de adquisición | 0 |
| Archivos subidos en el artefacto npm | 540 |
| ZIP de fuentes npm subido | 187,720,266 bytes |
| ZIP de Chromium subido | 106,503,647 bytes |

El job resolvió cinco perfiles, descargó originales públicos, preparó el entorno de Playwright y subió dos artefactos. El log registró los SHA-256 de los ZIP generados por el servicio de artefactos.

**Retención:** el intento 2 del run de referencia utilizó `retention-days: 1` y sus artefactos históricos ya no estaban disponibles en la fotografía inicial. El 8 de diciembre se observó un intento 3 exitoso del mismo run con dos artefactos nuevos, recuperados sin repetir la adquisición durante esta revisión. Su caducidad no cambia por descargarlos. Un intento posterior no recupera los bytes exactos de un intento anterior; mantener sus evidencias separadas. El log no sustituye al archivo. Ver [estado y evidencias](04-estado-y-evidencias.md).

Los ZIP generados por Actions y los activos aprobados del catálogo pueden tener tamaños y hashes distintos porque son objetos empaquetados en momentos o etapas diferentes. No comparar sus hashes como si fueran el mismo archivo.

## 4. Plantilla documental de workflow

La siguiente plantilla **no está instalada ni activada** en este repositorio. Es una referencia para una futura incorporación. Presupone que `scripts/acquire.py` existe en el repositorio, que procede de una versión revisada del Workbench y que el equipo ha aprobado su uso. No se debe copiar a `.github/workflows/` hasta satisfacer esas condiciones.

```yaml
name: PHOENIX - adquisicion controlada (plantilla)

on:
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: phoenix-acquisition-${{ github.ref }}
  cancel-in-progress: false

jobs:
  acquire:
    runs-on: ubuntu-24.04
    timeout-minutes: 20
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Preparar Node
        uses: actions/setup-node@v4
        with:
          node-version: "22.16.0"

      - name: Preparar Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Comprobar entradas y versiones
        shell: bash
        run: |
          set -euo pipefail
          test -f package.json
          test -f package-lock.json
          node --version
          npm --version
          python3 --version

      - name: Adquirir candidato
        shell: bash
        run: |
          set -euo pipefail
          python3 scripts/acquire.py --project . --output "$RUNNER_TEMP/phoenix-candidate.zip" --workers 6

      - name: Verificar y calcular SHA-256
        shell: bash
        run: |
          set -euo pipefail
          test -s "$RUNNER_TEMP/phoenix-candidate.zip"
          cd "$RUNNER_TEMP"
          sha256sum phoenix-candidate.zip | tee SHA256SUMS

      - name: Publicar artefacto candidato
        uses: actions/upload-artifact@v4
        with:
          name: phoenix-candidate-${{ github.run_id }}-${{ github.run_attempt }}
          path: |
            ${{ runner.temp }}/phoenix-candidate.zip
            ${{ runner.temp }}/SHA256SUMS
          if-no-files-found: error
          retention-days: 7
          compression-level: 0
```

Antes de activar esta plantilla:

- incorporar y revisar el script de adquisición; este repositorio todavía no lo contiene;
- confirmar que el proyecto usa `package-lock.json` v2 o v3 y solo fuentes admitidas;
- fijar las acciones a SHAs completos revisados;
- comprobar los límites de retención configurados en GitHub; los siete días son una ventana de transferencia, no conservación persistente; acordar antes de adquirir el destino autorizado, su clasificación de privacidad y la lectura de vuelta;
- revisar el manifiesto y el log antes de descargar el candidato;
- mantener la aprobación y la promoción fuera del job automático.

## 5. Cómo iniciar y revisar una ejecución

Cuando exista un workflow real bajo `.github/workflows/`: abrir **Actions**, seleccionar el workflow aprobado, elegir la rama de adquisición, pulsar **Run workflow** si el evento es `workflow_dispatch`, revisar todos los pasos y logs, descargar el artefacto, calcular SHA-256 y compararlo con el manifiesto o checksum. Después restaurar en una base aislada y ejecutar pruebas funcionales.

Comandos útiles con GitHub CLI:

```bash
gh workflow list --repo OWNER/REPO
gh workflow run WORKFLOW.yml --repo OWNER/REPO --ref BRANCH
gh run list --repo OWNER/REPO --workflow WORKFLOW.yml
gh run view RUN_ID --repo OWNER/REPO --log
gh run download RUN_ID --repo OWNER/REPO --name ARTIFACT_NAME
```

Los comandos necesitan GitHub CLI autenticado y permisos de lectura adecuados. Si el artefacto expiró, no se puede recuperar ese ZIP desde Actions. Buscar primero en el catálogo y los archivos persistentes, después en otros intentos existentes (como candidatos distintos si no coincide el hash). Solo si no existe una copia utilizable se puede proponer una nueva adquisición, con autorización expresa; no repetir automáticamente.

## 6. Retención y almacenamiento

- Los artefactos de Actions son temporales y caducan según `retention-days` y la política del repositorio.
- Un log que registra una subida no garantiza que el artefacto siga existiendo.
- Conservar cada conjunto en el repositorio de adquisición autorizado (Releases preferentemente; fragmentos Git binarios solo si son necesarios). Si el repositorio es público, publicar exclusivamente originales redistribuibles y metadatos revisados, sin información privada. Si no supera esta revisión, no publicar el conjunto. No confundir una release de archivo con aprobación funcional.
- Fijar el SHA-256 del manifiesto en un registro versionado separado de los binarios, descargar de vuelta todos los activos y verificar tamaño y hash. Solo entonces registrar `PERSISTED_VERIFIED`.
- Si falta destino, permiso, lectura de vuelta o espacio, registrar `ARCHIVE_PENDING` o `ARCHIVE_BLOCKED`; no dar por cerrada la adquisición. Conservar la copia temporal mientras sea posible.
- No sobrescribir ni borrar versiones para corregirlas; usar un identificador nuevo. La publicación de la release es una operación separada y requiere autorización y comprobación de que no dispara workflows.
- Procedimiento, comandos y límites: [07-conservacion-persistente.md](07-conservacion-persistente.md).
- Evitar almacenar ZIP grandes directamente en Git. Si se usa la alternativa de fragmentos binarios, limitar cada fragmento, deduplicar por SHA-256 y evaluar el crecimiento del historial. Base64 es solo codificación de transporte; no elimina límites ni protege secretos.
- No guardar tokens, `.npmrc`, credenciales o datos privados dentro de los artefactos.

## 7. Seguridad del workflow

El runner debe tratar lockfiles, proyectos y archivos de entrada como datos que necesitan revisión. No ejecutar código de terceros solo porque se descargó correctamente. `npm ci --ignore-scripts` evita lifecycle scripts de npm, pero no convierte el proceso en un sandbox de red ni demuestra que el código de la aplicación sea seguro.

Si se necesita escribir en el repositorio, crear una rama o abrir un PR, esa fase debe ser independiente, revisable y autorizada. El job de adquisición de referencia solo genera artefactos.