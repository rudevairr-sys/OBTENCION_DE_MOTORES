# Utilizar motores con agentes de IA y complementos (ChatGPT y Codex)

## 1. Objetivo

Convertir originales ya adquiridos, verificables y recuperables en instrumental que un agente pueda seleccionar y ejecutar para un trabajo real: compilar, probar, analizar, depurar, generar artefactos o automatizar tareas. No requiere entrenar un modelo ni modificar sus pesos. El motor es un programa externo al modelo, no una nueva facultad interna de la red neuronal.

El repositorio proporciona el protocolo y, cuando estén publicados, los archivos de los motores. El complemento aporta el catálogo, las instrucciones de selección, la recuperación, los adaptadores y las pruebas. El entorno anfitrión aporta los permisos y la capacidad efectiva para ejecutar procesos. No se debe obligar al usuario a volver a buscar o descargar los motores ya conservados ni a conocer los comandos de cada motor.

## 2. Elegir el modo de ejecución

| Modalidad | Dónde funciona el motor | Qué hace falta |
|---|---|---|
| Entorno de trabajo del agente | Contenedor o entorno de ejecución autorizado de la sesión | Acceso a los bytes del archivo, sistema y arquitectura compatibles, permisos de ejecución y espacio. |
| Entorno local de Codex | Máquina o entorno de desarrollo autorizado | Acceso al repo, runtime y sandbox apropiados. No implica permiso para tocar cualquier carpeta del usuario. |
| Complemento con MCP | Servidor MCP conectado, en infraestructura autorizada | Servidor operativo, herramientas declaradas, conexión y permisos. El servidor ejecuta el motor; no se instala automáticamente dentro del contenedor de ChatGPT. |

Preferir el primer modo cuando el objetivo es trabajar dentro del entorno del propio agente y éste dispone de shell o ejecución de procesos. MCP es opcional, útil cuando la ejecución se realiza en otra infraestructura. No contratar alojamiento, habilitar nuevos conectores ni usar el ordenador personal como alternativa implícita. Si el entorno no admite un motor concreto, registrar la causa y usar otra ruta ya autorizada si existe.

## 3. Recuperar originales sin repetir adquisiciones

1. Leer [el inventario](../MOTORES/INVENTARIO.json), el catálogo aprobado del Workbench, la [guía de conservación](07-conservacion-persistente.md) y el estado de los activos. Buscar el ID, versión, destino, hash y fuente duradera exactos. El inventario puede estar vacío o contener versiones candidatas: no inventar assets, rutas ni URLs. Un hash de catálogo sin archivo no acredita disponibilidad.
2. Comprobar si ya existe una copia local o montada en la sesión. En caso afirmativo, verificarla antes de cualquier descarga. Si falta, recuperar la copia publicada usando una vía autorizada que entregue bytes: GitHub CLI o Git si el host tiene red; un conector que materialice los archivos en el mismo entorno si no tiene red directa; una copia ya disponible en la Biblioteca o un archivo aportado por el usuario si está autorizado. Una respuesta textual del conector o un enlace no prueba materialización.
3. Verificar los bytes contra un SHA-256 fijado en un commit o fuente aprobada independiente. Si se usan fragmentos, comprobar el manifiesto, cada fragmento y el ZIP completo. No sustituir hashes ni promover un candidato automáticamente.

Ejemplo de recuperación por Releases para un agente que dispone de shell y red autorizada (los valores de TAG, PIN y destino se resuelven desde el inventario real; no son promesas de que exista una release):

```bash
# Ejecutar solo después de comprobar el destino y el acceso; DIRECTORIO debe ser nuevo.
mkdir "$DIRECTORIO"
gh release download "$TAG" --repo rudevairr-sys/OBTENCION_DE_MOTORES \
  --pattern '*' --dir "$DIRECTORIO"
python3 scripts/conservar_activos.py verify --directory "$DIRECTORIO" \
  --manifest-sha256 "$PIN"
```

El comando de verificación devuelve `INTEGRITY_VERIFIED_LOCAL`, no una prueba funcional ni un recibo remoto. Si se utiliza una rama con fragmentos Git, obtener los archivos de un commit concreto revisado (preferir checkout selectivo/sparse cuando el repositorio crezca), no confiar en HEAD mutable:

```bash
# DIRECTORIO_FRAGMENTOS contiene MANIFEST.json y todos sus fragmentos binarios.
python3 scripts/fragmentar_activo.py verify "$DIRECTORIO_FRAGMENTOS" \
  --manifest-sha256 "$PIN_FRAGMENTOS"
python3 scripts/fragmentar_activo.py join "$DIRECTORIO_FRAGMENTOS" \
  --manifest-sha256 "$PIN_FRAGMENTOS" --out "$ARCHIVO_NUEVO"
```

Si un conector permite leer/escribir blobs en Base64, la codificación es de transporte: decodificar los bytes fuera del texto conversacional y escribirlos como binarios. La vía debe transferir efectivamente entre el conector y el runtime, soportar el tamaño de cada parte y poder releerla completa. No volcar cientos de megabytes de Base64 a través del modelo ni emplear un método de escritura de texto UTF-8 que vuelva a codificar los bytes. La prueba local de fragmentación no demuestra transferencia por el conector. Si no hay acceso a bytes, comunicarlo; no repetir una adquisición para resolver un fallo de transporte.

## 4. Restaurar en el entorno del agente

Antes de ejecutar, identificar el entorno real: por ejemplo, en Linux `uname -sm`, `python3 --version`, `ldd --version`, espacio libre del directorio de trabajo y permiso de ejecutar procesos. Para la referencia JS/TS se exige Linux x86_64, glibc >= 2.28 y Python >= 3.12. Go y otros ecosistemas tienen sus propios requisitos. Comprobar que los archivos y los scripts están físicamente presentes; no asumir rutas de otro chat.

Crear una base aislada y autorizada para el Workbench. Inspeccionar rutas de los archivos comprimidos (traversal, enlaces, tipos especiales, tamaños), validar manifiestos y scripts del adaptador, preservar las licencias y extraer/restaurar únicamente mediante el adaptador revisado. No usar `sudo`, instalar globalmente, alterar proyectos originales ni ejecutar scripts de terceros por mera disponibilidad. Deshabilitar descargas implícitas y usar versiones fijadas; no confundir modo offline del gestor de dependencias con aislamiento de red del código ejecutado.

Restaurar runtime, dependencias y binarios requeridos. Vincular rutas reales a cada capacidad (binding) y ejecutar una comprobación de versión y una prueba positiva y negativa representativas. Guardar comandos, salidas, código de retorno y hashes del conjunto utilizado. Solo afirmar disponibilidad del motor en la sesión actual después de observarla.

## 5. Construir un complemento instrumental reutilizable

OpenAI documenta complementos para ChatGPT y Codex que agrupan instrucciones, recursos y, opcionalmente, servidores MCP. La Skill enseña al agente el flujo; los scripts y adaptadores realizan las operaciones cuando el host permite ejecutarlos. Una Skill no otorga por sí sola acceso a shell, red, archivos, permisos o persistencia. Instalar el complemento tampoco instala automáticamente sus motores.

La estructura portable recomendada para un Workbench es la siguiente (ejemplo de diseño, no paquete instalado):

```text
motor-workbench/
  plugin.json
  skills/
    motor-workbench/
      SKILL.md
      references/
        CATALOG.json
        CAPABILITIES.json
        ACCEPTANCE.md
      scripts/
        workbench.py
        conservar_activos.py
        fragmentar_activo.py
      tests/
  mcp.json                         # opcional, solo si hay servidor real
```

Mantener dentro del paquete las instrucciones y el código propio revisado. No meter obligatoriamente los binarios grandes en el complemento: el catálogo referencia los activos duraderos por ID, versión, destino, hash y ubicación. Recuperarlos por demanda, antes de la primera operación que los necesite. Mantener el manifiesto del complemento y el de activos por separado. El adaptador de restauración y sus pruebas son específicos de cada ecosistema; conservar_activos y fragmentar_activo son comunes. Para un motor nuevo no inventar funciones del adaptador que no se hayan implementado.

### Preparar, instalar y comprobar

- Definir tareas concretas y criterios de aceptación (por ejemplo, compilar un proyecto, ejecutar tests o analizar un archivo). Mapear cada tarea al mínimo conjunto de motores; ofrecer todas las capacidades aprobadas sin restaurarlas todas por defecto.
- Crear catálogo, índice de capacidades, restaurador, adaptador y pruebas; fijar versiones, plataformas, entradas, salidas, límites y permisos. Cada capacidad debe tener una ruta de ejecución y un probe real.
- Usar las herramientas de creación de complementos disponibles en el host, por ejemplo `@plugin-creator` en ChatGPT o Codex si está habilitado, para empaquetar el contenido y validarlo contra el formato de manifiesto vigente. La documentación oficial también distingue el layout portable con `plugin.json` del layout de compatibilidad `.codex-plugin/plugin.json`. No basta con renombrar un manifiesto. Consultar la referencia oficial de empaquetado antes de publicar o instalar.
- Instalar en el ámbito autorizado del usuario o workspace con la acción explícita que requiera el host; abrir una sesión de prueba con el complemento disponible. Verificar que sus instrucciones y archivos de apoyo se resuelven y que existe una vía efectiva a los bytes y a la ejecución. Si el host solo presenta instrucciones y no puede materializar scripts o ejecutar programas, no declarar el motor instalado.
- Pedir al agente una tarea real en lenguaje natural. Confirmar que selecciona la capacidad, recupera/reutiliza el activo exacto, comprueba el host, lo restaura y ejecuta la prueba/operación, y entrega el resultado. Probar también el fallo de hash, archivo ausente y plataforma incompatible. No usar una simulación textual como prueba de ejecución.

Si se elige MCP, registrar un servidor operativo con herramientas acotadas (por ejemplo `status`, `verify`, `restore` o `build`, con parámetros validados), no un shell remoto irrestricto. En este modo el servidor y no la Skill aporta la ejecución. No requiere MCP si el entorno ya puede ejecutar los adaptadores locales.

### Instrucción de ejemplo para solicitar la construcción de un complemento

> Crea un complemento instrumental para [ecosistema] que utilice el protocolo de OBTENCION_DE_MOTORES. Reutiliza el catálogo y los activos publicados/aprobados existentes; no repitas adquisiciones. Selecciona por objetivo la capacidad necesaria, recupera los bytes verificando SHA-256, comprueba compatibilidad, restaura en una base aislada, comprueba versión y funcionamiento y ejecuta la tarea real. Define catálogo, adaptadores, pruebas y recibos de continuidad. No alteres los motores originales ni el proyecto del usuario. No publiques, instales ni ejecutes operaciones externas sin el permiso correspondiente. Entrega el paquete y separa empaquetado, instalación, funcionamiento e integración observados.

Este texto es una solicitud de ejemplo, no un complemento ya creado. La disponibilidad de las herramientas de creación, instalación y ejecución depende del producto, workspace y permisos reales. No se promete acceso gratuito a infraestructura adicional; la ruta descrita reutiliza el entorno y los recursos ya autorizados, sin contratar servicios.

## 6. Ejemplo real de referencia: JS/TS

El PHOENIX JavaScript & TypeScript Tools Workbench `0.1.0-rc.1` documenta un patrón de recuperación desde cuatro activos aprobados y restauración en una base propia. Su catálogo fija versiones, tamaños y SHA-256. Sus comandos reales incluyen:

```bash
# Solo si scripts/workbench.py y los activos aprobados exactos se han materializado.
python3 scripts/workbench.py plan "compilar y probar una API TypeScript"
python3 scripts/workbench.py --base BASE restore node-runtime ARCHIVO_NODE
python3 scripts/workbench.py --base BASE restore npm-acquisition ARCHIVO_NPM
python3 scripts/workbench.py --base BASE discover
python3 scripts/workbench.py --base BASE verify
python3 scripts/workbench.py --base BASE coverage PROYECTO
python3 scripts/workbench.py --base BASE check-project PROYECTO build
python3 scripts/workbench.py --base BASE check-project PROYECTO test
```

Los valores BASE, ARCHIVO_NODE, ARCHIVO_NPM y PROYECTO se sustituyen por rutas observadas. No se necesita Chromium salvo para el perfil de navegador; el pack delta solo cuando la cobertura lo requiera. El Workbench de referencia posee pruebas T0-T5, incluida restauración offline, frontend, calidad, backend y navegador real; ver [evidencias](04-estado-y-evidencias.md). Su adaptador no forma parte del repo documental de partida y no se debe confundir con los dos scripts genéricos de conservación. Para reproducir la aceptación histórica se requiere recuperar el complemento y los cuatro activos exactos o admitir una versión nueva con sus pruebas. Los dos ZIP recuperados del tercer intento son candidatos, no reemplazos de los aprobados.

## 7. Aplicarlo a Go

Un futuro Workbench Go conservará una distribución oficial de Go para una versión y plataforma definidas, además de los módulos originales y sus hashes, `go.mod`, `go.sum`, cierre de dependencias y configuración reproducible del caché/proxy de archivos. Véase [adaptación por ecosistema](07-conservacion-persistente.md#7-adaptaci%C3%B3n-por-ecosistema).

El adaptador podrá ofrecer capacidades como `go version`, `go build`, `go test`, `go vet` y herramientas adicionales admitidas por catálogo. Estas son candidatas de diseño hasta localizar y probar los binarios exactos. Restaurar el toolchain en la base aislada, fijar `GOTOOLCHAIN=local`, impedir fallback no autorizado a red, verificar el cierre y respetar los hashes de autenticación de módulos. No desactivar la autenticación para resolver un fallo. Probar al menos un proyecto con dependencias ya conservadas y otro con módulo ausente o corrupto. Registrar la versión y los recibos de las operaciones; no es necesario adquirir Go para redactar este protocolo.

## 8. Reentrada y criterio de éxito

Cada sesión debe reconciliar catálogo, manifiestos, hashes y estado real de la base antes de usar un motor. Si la base temporal se pierde, recuperar los originales persistentes y restaurar el subconjunto requerido; no resolver otra vez las dependencias ni repetir Actions por defecto. Los recibos históricos son reutilizables como evidencia de alcance, no como prueba de que los procesos sigan disponibles.

Separar `DECLARED`, `ACQUIRED`, `RESTORED`, `BOUND`, `AVAILABLE`, `VERIFIED` y `USED` como en el protocolo original. `PERSISTED_VERIFIED` solo acredita conservación con lectura de vuelta y es independiente de la capacidad operativa. Una prueba fallida no debe impedir el uso de otras capacidades independientes verificadas.

## 9. Documentación oficial

Referencias consultadas el 8 de diciembre de 2026:

- OpenAI, [Plugins](https://developers.openai.com/plugins), [empaquetado de complementos](https://developers.openai.com/plugins/build/plugins), [Skills](https://developers.openai.com/plugins/concepts/skills), [servidores MCP](https://developers.openai.com/plugins/concepts/mcp-server) y [conexión de un servidor](https://developers.openai.com/plugins/quickstart).
- GitHub, [Git Database / blobs](https://docs.github.com/en/rest/git/blobs), [Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases), [GitHub CLI / release download](https://cli.github.com/manual/gh_release_download).
- Go, [referencia de módulos](https://go.dev/ref/mod) y [toolchains](https://go.dev/doc/toolchain).

Las interfaces de creación y los permisos de host pueden evolucionar; consultar las fuentes oficiales cuando se instale un complemento. El proceso de conservación y verificación de bytes no depende de la interfaz del modelo.
