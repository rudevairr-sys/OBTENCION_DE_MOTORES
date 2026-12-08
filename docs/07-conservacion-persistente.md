# Conservación persistente de motores

Protocolo complementario a [01](01-protocolo-de-adquisicion.md) y [02](02-github-actions.md). No cambia el catálogo, los motores, los perfiles, las pruebas ni la politica de admisión. Aplica a cualquier ecosistema.

## 1. Contrato de cierre

Actions es transporte temporal. `retention-days: 7` no es una copia persistente. Antes de adquirir, comprobar el destino autorizado, su visibilidad, la capacidad, el coste y el mecanismo de recuperación. Si falta, no iniciar la adquisición. No repetir un workflow por una caducidad sin autorización expresa.

Mantener dos ejes independientes: admisión (`CANDIDATE`, `APPROVED_REFERENCE`, estados del catálogo original) y conservación:

| Estado | Evidencia |
|---|---|
| `ARCHIVE_PENDING` | Hay un original o candidato temporal; falta copia persistente comprobada. |
| `INTEGRITY_VERIFIED_LOCAL` | Bytes, tamaños y hashes coinciden con una referencia fijada. No implica instalación. |
| `ARCHIVE_BLOCKED` | Destino, permiso, integridad o recuperación no disponible. |
| `PERSISTED_VERIFIED` | Objeto en destino duradero identificado, descargado de vuelta a un directorio nuevo y comprobado contra el manifiesto fijado independientemente. |

Un recibo histórico no prueba disponibilidad actual. `PERSISTED_VERIFIED` describe el momento de la comprobación, no una garantía de existencia futura. La adquisición no se cierra sin conservación; la admisión sigue requiriendo las pruebas originales. Conservar candidatos validos antes de su caducidad no los convierte en activos aprobados.

## 2. Destino y coste

El destino de los activos redistribuibles de este proyecto es `rudevairr-sys/OBTENCION_DE_MOTORES`, repositorio público. Otros usuarios pueden aplicar el mismo procedimiento a su propio repositorio. La ubicación lógica es `MOTORES/<ECOSISTEMA>/<MOTOR>/<VERSION>/<PLATAFORMA>/`, con inventario y manifiestos versionados; los archivos de gran tamaño se guardan preferentemente en Releases del mismo repositorio y se enlazan desde el inventario. Si la transferencia a Releases no está disponible, puede utilizarse la alternativa de fragmentos Git descrita en la sección 8, tras comprobar su coste y viabilidad. No crear otro repositorio para este proyecto. El índice público `MOTORES/INVENTARIO.json` comienza vacío; añadir una entrada solo tras lectura de vuelta correcta, con `bundle_id`, `ecosystem`, `target`, `version`, `manifest_sha256`, `admission`, `archive` (tipo de almacenamiento, etiqueta o commit, ruta o nombres de assets) y fecha UTC de verificación. El índice no sustituye al catálogo aprobado.

Antes de cualquier publicación, comprobar que **todo** el contenido, incluidos archivos internos, logs, manifiestos y nombres de rutas, está autorizado para hacerse público y que las licencias permiten la redistribución con sus avisos y demás obligaciones. Una URL pública o un hash correcto no bastan. Excluir secretos, identificadores privados, datos personales, rutas internas y material no redistribuible. Si hay un archivo dudoso, mantenerlo fuera del repositorio público hasta resolverlo. No alterar en silencio los bytes de un activo aprobado; una versión saneada es un objeto nuevo con hash y procedencia propios.

GitHub documenta hasta 1000 assets por release y menos de 2 GiB por archivo, sin límite total de tamaño o ancho de banda de la release. Fuente: https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases#storage-and-bandwidth-quotas . No usar Git LFS, Packages, servicios de pago o nuevos runners para este paso sin autorización. No prometer retención infinita: borrado, cierre de cuenta o pérdida de acceso siguen siendo posibles. Si existe una segunda copia autorizada sin coste, conservarla y comprobarla.

Una release de archivo no es una release funcional del Workbench. Usar etiqueta unica por conjunto/version/intento y digest del manifiesto; no reutilizar etiquetas, no sobrescribir assets, no usar `--clobber`. Si el conjunto ya esta archivado, verificarlo y reutilizarlo. Si existe una etiqueta parcialmente escrita, reconciliar su inventario antes de decidir cualquier cambio. No borrar candidatos ni versiones anteriores. Usar inmutabilidad cuando ya este habilitada; no cambiar ajustes por defecto.

## 3. Manifiesto y referencia de confianza

`MANIFEST.json` (UTF-8) usa `phoenix.asset-bundle/1`: `bundle_id`, `ecosystem`, `target` y `assets` (lista de objetos con `name`, `bytes`, `sha256`, `origin`, `admission`). Registrar tambien version exacta, run, intento, artifact ID, commit, licencia y hashes nativos del ecosistema cuando apliquen. En el pack incluir originales, cierres de dependencias, manifiestos, checksums y recibos relevantes, sin tokens, secretos ni configuraciones privadas ajenas. No extraer ni ejecutar archivos de terceros en el conservador. La verificación de contenido y procedencia sigue siendo responsabilidad del adaptador de adquisición.

El SHA-256 de los bytes exactos del manifiesto debe fijarse antes de subir en un registro Git versionado de confianza o una referencia aprobada independiente. No confiar solo en un hash obtenido del mismo almacen junto al manifiesto. El verificador admite hasta 999 archivos mas el manifiesto, nombres simples, archivos regulares y tamaño inferior a 2 GiB. Si un conjunto excede esos limites, dividirlo en conjuntos identificados con un indice de sus manifiestos fijados, sin alterar los originales en silencio.

## 4. Preparación y lectura local (sin red)

Requiere Python 3, una carpeta de trabajo autorizada y `scripts/conservar_activos.py`. Sustituir `MANIFEST`, `SOURCE`, `STAGE` y `PIN` por rutas reales y el hash de referencia; `STAGE` debe ser nuevo y su padre existir.

```bash
python3 scripts/conservar_activos.py stage --manifest "$MANIFEST" \
  --manifest-sha256 "$PIN" --source "$SOURCE" --destination "$STAGE"
python3 scripts/conservar_activos.py verify --directory "$STAGE" \
  --manifest-sha256 "$PIN"
```

La herramienta comprueba el manifiesto, nombres, archivos esperados, tamaños y SHA-256, copia sin sobrescribir y relee el destino. Un error bloquea el conjunto. No cambia admisión, no descarga ni publica nada, y devuelve `remote_persistence: NOT_CHECKED` incluso cuando la comprobación local pasa. Requiere un directorio controlado sin escritores concurrentes. No es un sandbox de codigo ni una prueba funcional.

## 5. Transferencia autorizada a Releases

Antes de cualquier escritura, fijar repositorio autorizado, su visibilidad, SHA objetivo, etiqueta, archivos y digest; confirmar acceso de escritura, licencia/derecho de conservación, ausencia de secretos y ausencia de workflows que puedan dispararse por creacion de release/tag o push de tag. Si no se puede descartar un disparo no autorizado, bloquear la escritura y elegir un destino sin dichos triggers. Comprobar la herramienta autenticada antes de actuar. No publicar fuera del ámbito aprobado. Para este repositorio público aplicar antes los controles de la sección 2. La creacion de borrador, publicación y registro son operaciones separadas de la adquisición y requieren autorización explicita.

Con GitHub CLI autenticado, tras autorización y comprobar que la etiqueta y release no existen (distinguir 404 de fallo de acceso), crear borrador con todos los archivos del `STAGE` ya verificado:

```bash
gh release create "$TAG" "$STAGE"/* --repo "$ARCHIVE_REPO" \
  --target "$TARGET_SHA" --draft --prerelease --latest=false \
  --title "$TAG" --notes "Archivo de motores; no implica admision funcional."
```

Listar los assets del borrador y descargar cada ID a un directorio nuevo (nombre exacto, validado contra el manifiesto), mediante `gh api -H 'Accept: application/octet-stream' repos/OWNER/REPO/releases/assets/ASSET_ID`. Verificar todos con `conservar_activos.py verify`, usando el PIN previo, antes de publicar. No publicar un borrador incompleto. Si hay autorización de publicación y no hay triggers no autorizados:

```bash
gh release edit "$TAG" --repo "$ARCHIVE_REPO" --draft=false --latest=false
# READBACK debe ser un directorio nuevo, no el STAGE.
mkdir "$READBACK"
gh release download "$TAG" --repo "$ARCHIVE_REPO" --pattern '*' --dir "$READBACK"
python3 scripts/conservar_activos.py verify --directory "$READBACK" --manifest-sha256 "$PIN"
```

Verificar tambien metadatos de release (visibilidad, tag, SHA, estado no draft y lista de IDs), anotar el resultado, y persistir en el registro versionado: repo, release ID, tag, target SHA, asset IDs, pin, hashes, bytes, hora UTC y resultado de lectura de vuelta. Releer el registro. Solo entonces `PERSISTED_VERIFIED`. Los comandos requieren una ruta autenticada real; si no existe, la copia local no equivale a persistencia remota. Referencias: https://cli.github.com/manual/gh_release_create , https://cli.github.com/manual/gh_release_download .

## 6. Recuperación y rollback

Buscar primero el catálogo aprobado, luego las copias duraderas exactas y finalmente los artefactos temporales existentes. Un hash diferente es otro candidato aunque tenga el mismo nombre/version. Resolver un `APPROVED_REFERENCE` con el hash y tamaño del catálogo, no sustituyendo su entrada. Si no hay archivo exacto, conservar la evidencia, registrar bloqueo y solicitar autorización antes de una nueva adquisición. En reentrada verificar los hashes y las pruebas originales del host. Para rollback seleccionar la etiqueta y pin de la version previa; nunca eliminar la anterior. Si falta acceso, un archivo o un hash no coincide, bloquear la recuperación y utilizar una copia independiente previamente verificada si existe.

## 7. Adaptación por ecosistema

La capa de conservación es la misma; no resuelve dependencias ni modifica los adaptadores. Para Go: conservar distribución oficial fijada por SHA-256 y plataforma, `go.mod`, `go.sum`, cierre de módulos exacto, archivos `.info`, `.mod`, `.zip` y `.ziphash` de `GOMODCACHE/cache/download` (y pruebas/recibos de autenticación). Registrar toolchain, GOOS, GOARCH y CGO. Un proxy de archivos local puede usar ese arbol; verificar previamente los hashes confiables de `go.sum`, evitar fallback a red y usar `GOTOOLCHAIN=local` para impedir descargas implicitas. Si falta un hash o modulo, bloquear, no desactivar la autenticación para forzar el resultado. La prueba `go mod verify` comprueba la integridad del cache, no sustituye la autenticación inicial. Validar build/test offline en base aislada antes de admitir. Fuentes: https://go.dev/ref/mod y https://go.dev/doc/toolchain .

Para Rust: toolchain objetivo, `Cargo.lock`, originales `.crate`, checksums y cierre vendor/caches necesario. Para Python: wheels originales, hashes, lock y tags de plataforma/ABI. Para npm: mantener SRI, `.tgz`, lockfiles y las pruebas T0-T5. En todos los casos, ningun motor es adquirido o ejecutado por este documento.


## 8. Alternativa: fragmentos binarios en Git (transporte Base64)

Usar esta alternativa únicamente si el almacenamiento por Releases no es accesible y el tamaño y crecimiento del repositorio son aceptables. GitHub impone un máximo de 100 MiB por archivo Git y recomienda mantener los repositorios pequeños: https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github . El tamaño del fragmento se elige también según el límite real del conector y de la petición Base64, que añade aproximadamente un tercio al volumen transmitido.

`fragmentar_activo.py` divide archivos opacos sin extraerlos ni modificarlos, produce un manifiesto de fragmentos y reconstruye el original verificando cada tamaño y hash y el SHA-256 completo. No instala motores ni escribe en GitHub. Requiere Python 3.

```bash
# OUT debe ser un directorio nuevo. PIN_ORIGINAL viene de una fuente de confianza.
python3 scripts/fragmentar_activo.py split ARCHIVO --sha256 PIN_ORIGINAL --out OUT --chunk-mib 16
# PIN_FRAGMENTOS es el SHA-256 del MANIFEST.json fijado en un commit de confianza.
python3 scripts/fragmentar_activo.py join OUT --manifest-sha256 PIN_FRAGMENTOS --out ARCHIVO_RESTAURADO
```

Para transferencia vía API Git Database, utilizar `create_blob` con `encoding: base64` y el Base64 de cada fragmento binario, no `create_file` que codifica texto UTF-8. Los objetos Git deben quedar referenciados por un árbol y commit en una rama autorizada; un blob aislado no es una copia persistente. Referencia: https://docs.github.com/en/rest/git/blobs#create-a-blob . La API recibe Base64 pero Git conserva los bytes decodificados. Verificar los bytes de vuelta; reconstruir en un directorio nuevo con el manifiesto fijado y comparar el hash completo. No subir Base64 como texto salvo que el formato de almacenamiento lo declare explícitamente.

No sobrescribir versiones ni conservar varias copias idénticas. Si el conector no puede transportar bytes o devolverlos de forma íntegra, declarar `ARCHIVE_BLOCKED`; no afirmar que la API permite una transferencia completa solo porque acepta `encoding: base64`. La fragmentación local no prueba la transferencia remota. La [guía de agentes y Workbenches](08-agentes-y-workbenches.md) explica la materialización de bytes y los requisitos de ejecución.

## 9. Participación de terceros

Para proponer un motor nuevo, aportar la ficha de [alta](05-plantilla-alta-motor.md), fuentes públicas, versión y plataforma exactas, cierre de dependencias, hashes y pruebas reproducibles. Para un archivo redistribuible, aportar sus condiciones y avisos de licencia. No adjuntar secretos, archivos de un proyecto privado ni credenciales. Cualquier aportación debe revisarse antes de publicarse; no ejecutar workflows por una propuesta ni aprobar automáticamente un motor. Mantener el código y los archivos originales de terceros bajo sus condiciones respectivas.
