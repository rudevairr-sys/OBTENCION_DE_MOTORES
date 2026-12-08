# Plantilla para dar de alta un motor

Copiar esta ficha para cada nuevo motor, herramienta o capacidad candidata. No dejar campos críticos vacíos: utilizar `PENDIENTE` y explicar qué falta.

## 1. Identidad

- **ID namespaced:** `dominio.capacidad.operacion`
- **Nombre humano:**
- **Dominio:**
- **Versión candidata:**
- **Responsable de la propuesta:**
- **Fecha:**
- **Estado:** `DISCOVERED | CANDIDATE | ACQUIRED | VERIFIED_LOCAL | APPROVED | READY_CURRENT_HOST | BLOCKED | REJECTED`

## 2. Necesidad

- **Resultado que habilita:**
- **Intenciones naturales que resuelve:**
- **Cuándo seleccionarlo:**
- **Cuándo NO seleccionarlo:**
- **Alternativa ya disponible en el catálogo:**
- **Motivo por el que la alternativa no basta:**

## 3. Contrato de capacidad

- **Entradas y esquema:**
- **Salidas y esquema:**
- **Errores esperados:**
- **Forma de invocación:** CLI / API / MCP / adaptador local
- **Efectos:** lectura / escritura / proceso / red
- **Timeout y límites:**
- **Idempotencia o riesgo de duplicación:**

## 4. Procedencia y compatibilidad

- **Fuente oficial:**
- **URL exacta del original:**
- **Licencia declarada y fuente donde se comprobó:**
- **Versión exacta:**
- **Sistema operativo y arquitectura:**
- **Requisitos de runtime:**
- **Dependencias directas y transitivas:**
- **Lockfile y versión del lockfile:**
- **Scripts de ciclo de vida detectados:**

## 5. Integridad y adquisición

- **Nombre del archivo:**
- **Tamaño en bytes:**
- **SRI:**
- **SHA-256:**
- **Manifiesto:**
- **Límites aplicados:**
- **Resultado de validación del archivo:**
- **ID del workflow / run / artefacto, si aplica:**
- **Caducidad del artefacto:**

## 6. Verificación

- **Prueba de integridad:**
- **Prueba de versión:**
- **Prueba positiva:**
- **Prueba negativa:**
- **Prueba de integración:**
- **Plataforma y host observados:**
- **Comandos ejecutados:**
- **Logs y recibos:**
- **Resultado:** PASS / FAIL / BLOCKED

## 7. Riesgos y operación

- **Riesgos de seguridad y cadena de suministro:**
- **Datos o secretos que toca:**
- **Scripts que no deben ejecutarse automáticamente:**
- **Fallback legítimo:**
- **Rollback:**
- **Pruebas de no regresión:**

## 8. Decisión de admisión

- **Decisión:** APROBAR / RECHAZAR / MANTENER CANDIDATO
- **Justificación basada en evidencia:**
- **Versión del catálogo que se actualizará:**
- **Archivos que se modificarán:**
- **Aprobación del propietario:**
- **Fecha de revisión siguiente:**

## 9. Regla

Una ficha completada no es una aprobación. Una adquisición correcta no es una prueba funcional. Una prueba funcional no demuestra integración en todos los proyectos. El estado final debe corresponder al último nivel de evidencia realmente alcanzado.