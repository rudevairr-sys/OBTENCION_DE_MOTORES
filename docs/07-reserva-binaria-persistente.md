# Protocolo de reserva binaria persistente y transporte — 1.0.0

Fecha: 2026-12-09. Estado: contrato documental, pendiente de primera migracion y prueba de recuperacion desde Release Assets. Extiende los pasos 0, 4 y 7 del [protocolo de adquisicion](01-protocolo-de-adquisicion.md) y la seccion 6 de [GitHub Actions](02-github-actions.md). No modifica aprobaciones ni el catalogo tecnico de los Workbenches.

## 1. Objetivo y responsabilidades

Conservar los paquetes originales ya adquiridos como binarios reutilizables, sin depender de la caducidad de Actions, repetir adquisiciones ni obligar al usuario a trasladar archivos. **Repositorio designado para la reserva y su protocolo: `rudevairr-sys/OBTENCION_DE_MOTORES`.** Esta designacion corrige la propuesta inicial de usar el repositorio historico de adquisicion. `rudevairr-sys/PHOENIX_SKILLS_REGISTRY` sigue siendo origen historico de los activos ya obtenidos y del puente de checkpoints existente; no es el destino designado de la nueva reserva. La visibilidad de `OBTENCION_DE_MOTORES` se ha comprobado como publica. Antes de subir binarios, resolver expresamente la visibilidad y comprobar las licencias y autorizaciones de redistribucion de cada activo. No cambiar la visibilidad ni publicar activos sin autorizacion. Los snapshots privados, datos de proyectos, credenciales y materiales no autorizados para distribucion publica quedan fuera de cualquier reserva publica.

- **Reserva:** Release Assets de GitHub, con etiqueta/version explicita; binarios intactos, no blobs base64 en Git. No tienen una retencion temporal propia de Actions, pero siguen dependiendo de la conservacion del repositorio, la cuenta y sus permisos.
- **Catalogo:** manifiesto versionado en Git, con referencias exactas, procedencia, identidad, bytes y SHA-256. No introducir grandes binarios en commits.
- **Adquisicion:** workflows existentes, solo para originales ausentes o recuperacion necesaria.
- **Transporte:** descarga directa autorizada o Actions como puente temporal; nunca como unica copia duradera.
- **Consumidor:** Workbench/HAIPE restaura y prueba lo necesario en su entorno actual. El Memorista conserva snapshots evolutivos, no duplica toda la reserva instrumental.

Cada asset de una release debe ser menor de 2 GiB; GitHub documenta hasta 1000 assets por release y no fija un tope agregado de tamano o ancho de banda de la release. No usarlo para datos ajenos al proyecto o usos contrarios a las condiciones del servicio. No contratar almacenamiento, minutos u otros recursos por iniciativa del agente.

## 2. Contrato de identidad

Para cada activo registrar: `asset_id`, nombre exacto de archivo, version de motor o pack, plataforma/arquitectura/ABI, SHA-256, bytes, fuente original y licencia, inventario/lockfile y sus hashes, repositorio, tag explicito, release_id y release_asset_id cuando existan, commit de referencia, run_id/artifact_id de origen cuando corresponda, adaptador de restauracion, pruebas observadas, alcance y fecha de evidencia. Distinguir hash del wrapper de Actions, hash del asset duradero y hashes de miembros internos. Si se conserva el wrapper exacto, su digest coincide con el asset de release; si se conserva un miembro interno, verificar el contrato de ese miembro y registrar el nuevo objeto sin alterar su identidad.

Los IDs de una release o asset se anotan solo despues de observarlos. Una URL firmada temporal, un nombre, un log o un digest sin archivo no acreditan custodia. No cambiar versiones, lockfiles, hashes ni aprobaciones para hacer encajar una descarga.

## 3. Conservar un original existente

1. Leer catalogo y registro de recuperacion; identificar el activo exacto. Buscar copia local verificada, reserva existente y artifact original vigente en ese orden. No adquirir de nuevo mientras exista una copia autentica recuperable.
2. Verificar bytes y SHA-256 contra la fuente previa independiente. Revisar procedencia, licencia, formato y ausencia de credenciales/datos privados no autorizados. No ejecutar el binario durante el archivado.
3. Elegir un tag nuevo e inmutable por version de reserva, no por sesion (ejemplo propuesto: `haipe-engine-reserve-0.2.0-r1`). Comprobar el repositorio de custodia designado y la visibilidad autorizada; si no se ha resuelto la visibilidad o los derechos de redistribucion, no subir activos. Crear release en borrador dirigida a un commit comprobado y adjuntar originales, manifiesto, SHA256SUMS y referencias a evidencias. No usar `--clobber` ni sobrescribir una identidad publicada. Si el mismo asset ya existe y su digest coincide, reutilizarlo; si difiere, detener y resolver la discrepancia.
4. Descargar cada asset del borrador mediante acceso autenticado y verificar independientemente nombre, bytes y SHA-256 frente al original. Consultar metadatos de release y assets; verificar que todos los requeridos existen. La creacion/subida de un borrador no es atomica; no publicar un conjunto incompleto.
5. Con autorizacion explicita para publicar, publicar la release dentro del repositorio de custodia designado, con la visibilidad expresamente autorizada y sin modificarla por iniciativa del agente. Releer IDs, estado publicado y metadatos; volver a descargar y verificar los originales. Cuando la inmutabilidad de releases ya este habilitada, aprovecharla; no cambiar esa configuracion sin autorizacion. Sin esta configuracion, aplicar una regla de no sustitucion por contrato.
6. Actualizar el catalogo mediante commit revisable en rama aislada. Registrar el tag, IDs y hashes observados. No borrar archivos, activos o versiones previas. Mantener la referencia anterior hasta comprobar la recuperacion desde la nueva reserva.

### Referencia de comandos (solo ejecutor autenticado y autorizado)

No son comandos que deba ejecutar el usuario; el agente los usa en un ejecutor autorizado con GitHub CLI. Las variables representan valores observados, no nombres inventados. Las operaciones de escritura y publicacion requieren su autorizacion correspondiente. Ejemplo documental para un activo, ampliable con una lista cerrada de nombres del manifiesto:

```bash
gh release view "$TAG" --repo "$REPO" --json isDraft,tagName,assets
# Solo si se ha confirmado que el tag/reserva no existe:
gh release create "$TAG" --repo "$REPO" --target "$COMMIT" \
  --draft --latest=false --title "$TITLE" --notes-file "$NOTES"
gh release upload "$TAG" "$ORIGINAL" "$MANIFEST" "$SUMS" --repo "$REPO"
# En directorio nuevo y con acceso al borrador:
gh release download "$TAG" --repo "$REPO" --pattern "$ASSET_NAME" --dir "$VERIFY_DIR"
# Verificar tamano y SHA-256 con los valores fijados antes de subir.
# Tras aprobar publicacion y verificar TODOS los assets:
gh release edit "$TAG" --repo "$REPO" --draft=false --latest=false
```

Distinguir error 404 confirmado de permisos insuficientes; un fallo de lectura no autoriza a crear una release duplicada. No registrar tokens ni usar enlaces de descarga privados como fuentes publicas. `gh release download --archive` descarga codigo fuente del tag, no el binario adjunto.

### Cuando solo exista el artifact temporal original

El ejecutor autorizado puede obtener el ZIP exterior exacto de la API de Actions (`GET /repos/{owner}/{repo}/actions/artifacts/{artifact_id}/zip`), con autenticacion y seguimiento de la redireccion temporal, antes de que expire. No confundirlo con `gh run download`, que extrae el contenido. Comparar hash y bytes del wrapper original antes de archivarlo. Si el artifact expiro, priorizar la copia local verificada o la reserva existente. Solo si ambas faltan, recuperar originales del workflow fijado, con autorizacion y cuota aplicables; los wrappers reempaquetados pueden diferir, por lo que hay que verificar los miembros originales y reconciliar contratos.

## 4. Recuperacion en una conversacion nueva

1. Resolver la identidad del motor y el snapshot de trabajo vigentes. Consultar primero el catalogo y los fallos conocidos. Verificar plataforma y lo que ya este materializado; no reinstalar por rutina.
2. Si el archivo local exacto no existe, obtener la release por tag y asset_id explicitos, no por `latest`. Con acceso autenticado de lectura, descargar el binario con `gh release download` o API oficial de Release Assets (Accept: application/octet-stream; seguir redireccion autorizada). Verificar SHA-256 y bytes antes de extraer.
3. Si el conector no admite descarga material de Release Assets, utilizar un workflow puente en el **mismo repositorio de custodia designado**, una vez autorizadas su visibilidad y la distribucion de los activos, con entrada de catalogo fijada (tag, asset ID, nombre, SHA-256, bytes), permisos `contents: read`, presupuesto/timeout acotado y sin ejecutar el asset. El job descarga solo ese archivo, verifica digest/tamano y lo empaqueta mediante `actions/upload-artifact` fijada a un SHA revisado. Conservar un manifiesto de transporte que relacione el ZIP temporal con el asset original. No subir secretos. Este puente de releases es una variante candidata: el puente de checkpoints ya funciona, pero la variante de Release Assets exige una primera prueba real. Reutilizar un artifact temporal vigente y coincidente antes de regenerarlo. Si caduca, volver a transportarlo desde la release sin readquirir el motor.
4. Consultar el run real, verificar conclusion, commit y metadatos del artifact, usar `download_workflow_artifact` del conector GitHub, obtener su referencia de archivo y localizar el ZIP fisico montado o materializarlo con la funcion oficial admitida por el anfitrion. Validar digest del wrapper de transporte; extraer solo el miembro declarado, comprobar digest y bytes originales. No transcribir binarios o base64 voluminosos como comandos ni inventar rutas.
5. Usar el adaptador original en directorio propio; verificar inventario, version, plataforma, prueba funcional e integracion pertinente. Recuperar por componentes si se interrumpe una instalacion y existe un estado verificado reutilizable; no reiniciar el proceso completo. En HAIPE comprobar `RESTORED_PATH` en los recibos de motores nativos y distinguirlo de fallback del host.
6. Registrar recibo de recuperacion y, si hay conocimiento nuevo, conservarlo en el registro operativo/continuidad. No generar un snapshot por una consulta sin cambios ni duplicar los binarios en Memorista.

## 5. Estados y cierre

`LOCATED -> LOCAL_BYTES_VERIFIED -> RELEASE_DRAFT_UPLOADED -> RELEASE_READBACK_VERIFIED -> ARCHIVED_RELEASE_VERIFIED -> MATERIALIZED_CURRENT_HOST -> INTEGRITY_VERIFIED -> RESTORED -> FUNCTIONAL -> INTEGRATED`.

`ARCHIVED_RELEASE_VERIFIED` requiere release publicada, referencia catalogada y lectura independiente de los bytes. `MATERIALIZED_CURRENT_HOST` requiere archivo fisico. `FUNCTIONAL` requiere prueba del consumidor actual. `BLOCKED`, `EXPIRED_TRANSPORT`, `HASH_MISMATCH`, `PERMISSION_DENIED` o `SAVE_PENDING` no son estados de exito. Un transportador temporal caducado no implica perder la reserva. Una release no garantiza que el motor se instale en cualquier host. Si no hay herramienta, permiso, original o cuota, indicar el impedimento exacto y reutilizar las alternativas autorizadas antes de declarar bloqueo.

Aceptacion terminal: para los assets requeridos, hashes independientes coincidentes tras subida y descarga; referencias persistentes; puente material probado cuando haga falta; restauracion funcional desde la reserva en directorio nuevo. Probar recuperacion sin recurrir al artifact de adquisicion ni al archivo local anterior. No afirmar prueba entre conversaciones si solo se ha aislado un directorio. Rollback: reusar tag/asset previo aprobado y restaurar mediante su contrato; nunca borrar el original para resolver una discrepancia.

## 6. Primera aplicacion: HAIPE

Fuente: complemento privado PHOENIX HAIPE rc.7, release `pluginrel_6b199f8301d08191a3703c347b0811eb`, `RECOVERY_REGISTRY.json` y `REENTRY_OBSERVATIONS.json`. Nucleo rc.5, restauracion conjunta historica comprobada. Destino designado para las Releases: `rudevairr-sys/OBTENCION_DE_MOTORES`. Los siguientes son **origenes temporales historicos en PHOENIX_SKILLS_REGISTRY**, no assets de release ya existentes en OBTENCION_DE_MOTORES. Verificar vigencia antes de descargar.

| Activo | Run ID | Artifact ID | SHA-256 del wrapper original | Contrato |
|---|---:|---:|---|---|
| rust-runtime | 48321069493 | 16293298693 | `fdbcac6288f167497e7c4cba8b8ce3da6024afab6628097d9fcf5bfa4c7a696d` | wrapper |
| rust-t1 | 48321159322 | 16292783521 | `e0497e5b50c9b7f168e47a52d401e5d430cd3b5f14e131bf057f80d7adcd27e3` | wrapper |
| rust-t2 | 48321498269 | 16294173453 | `f3cbc11011a79313a15f6b88d30db7b3e4f06e89e56b0672f949bb90c13526ab` | wrapper |
| simulation | 48321069493 | 16293318592 | `0838ad6dca9dfcfce47dbfebf69d3114fd9b6e9c114e6241ce8caf15bcfb29f4` | wrapper |
| javascript-node | 48151258647 | 16210327784 | `c8e08f14074e5493a08906fe685ee10df45f4926ffb792378c808aca435749bb` | member |
| javascript-npm | 48161239736 | 16214458685 | `8819c69017229e3e170b85e9ba2c050e9b011f774233ae9d2d32bb6ee044d841` | member |
| javascript-npm-recovered | 48159501020 | 16212404847 | `f507530c0eab3e96a86e572e1e8e8dc1edc153841a68caabe515263cfb37312d` | member |
| javascript-chromium | 46800526132 | 16210967308 | `a990312c6fe72ce6678dc899f98a00107a929f68081658087ca028ed63736932` | member |

Conservar exactamente los cuatro wrappers Rust/Simulation cuando el adaptador native_recovery los exige. Para JS/TS, conservar los miembros originales verificados (Node, npm reconciliado, npm recuperado, Chromium) con los hashes internos de `config/workbenches/js_recovery.json`; alternativamente conservar el bundle exacto ya verificado, compuesto por cinco partes binarias. No duplicar ambos formatos sin necesidad. En caso de reutilizar un wrapper de transporte nuevo, verificar los originales internos y conservar el contrato del consumidor.

Copias locales registradas en evidencia rc.7 (existencia en otra sesion no garantizada):

| Archivo | Bytes | SHA-256 |
|---|---:|---|
| `HAIPE_RUST_RUNTIME_ORIGINAL_ARTIFACT.zip` | 210515936 | `fdbcac6288f167497e7c4cba8b8ce3da6024afab6628097d9fcf5bfa4c7a696d` |
| `HAIPE_SIMULATION_ORIGINALS_ARTIFACT.zip` | 70768458 | `0838ad6dca9dfcfce47dbfebf69d3114fd9b6e9c114e6241ce8caf15bcfb29f4` |
| `HAIPE_RUST_T1_ORIGINALS_ARTIFACT.zip` | 266956270 | `e0497e5b50c9b7f168e47a52d401e5d430cd3b5f14e131bf057f80d7adcd27e3` |
| `HAIPE_RUST_T2_ORIGINALS_ARTIFACT.zip` | 277283668 | `f3cbc11011a79313a15f6b88d30db7b3e4f06e89e56b0672f949bb90c13526ab` |
| `HAIPE_JS_ASSETS_0.2.0-rc.2.part01.bin` | 80000000 | `2d8c198d912537cf41fb943f456508209f351591d3e853f442f64ae5513b22e7` |
| `HAIPE_JS_ASSETS_0.2.0-rc.2.part02.bin` | 80000000 | `c0cf2cae13f7d307f6bd625d26d4bd02707036601801fd254d1d19149c1cdb4b` |
| `HAIPE_JS_ASSETS_0.2.0-rc.2.part03.bin` | 80000000 | `3be6ce7689e460e081062544135ca8fd5730e23c64a1aad366e845e8a7539c33` |
| `HAIPE_JS_ASSETS_0.2.0-rc.2.part04.bin` | 80000000 | `8643f73a4dba6f795d8e68e34b210a3eaeffc33af19afff7ca92277783deaee8` |
| `HAIPE_JS_ASSETS_0.2.0-rc.2.part05.bin` | 73350426 | `b92fb41e4fc77721d77dd40e0e81effc1aec0d96cad139dd9ea6cbcb5a7028d5` |

La reserva candidata no contiene el estado evolutivo de HAIPE: Memorista conserva su checkpoint, las referencias a los motores y el recibo. La ruta de transporte ya observada para checkpoints usa `rudevairr-sys/PHOENIX_SKILLS_REGISTRY`, rama `transport/haipe-verified-checkpoints`, workflow `.github/workflows/haipe-checkpoint-transport.yml`, run `48370438131`, artifact `16317726013`, y cargador `transport_restore.py`. No es todavia un workflow de Release Assets. Adoptar la reserva de binarios sin reemplazar esa ruta.

Una vez archivados y comprobados los activos, incorporar tag/IDs/hashes reales y el procedimiento en `RECOVERY_REGISTRY.json` de HAIPE. No marcar archivado por haber redactado este documento.

## 7. Fuentes oficiales

- GitHub Releases y sus limites: https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases
- Creacion y borradores: https://cli.github.com/manual/gh_release_create
- Subida sin reemplazo: https://cli.github.com/manual/gh_release_upload
- Descarga por tag: https://cli.github.com/manual/gh_release_download
- Gestion y publicacion: https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository
- API de assets: https://docs.github.com/en/rest/releases/assets
- API de artifacts: https://docs.github.com/en/rest/actions/artifacts

La presente extension no instala workflows, no adquiere nuevos motores, no crea una release de reserva, no modifica main ni concede permisos. Las instrucciones de adquisicion y promocion vigentes conservan autoridad.
