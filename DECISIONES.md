# DECISIONES

<!-- Se completará en la fase 8 con las decisiones técnicas y supuestos del proyecto. -->

# Decisiones técnicas

## SQLite en lugar de Databricks

Se usa SQLite porque ofrece cero infraestructura externa, datos reproducibles y pruebas rápidas. La base ficticia es suficiente para una prueba técnica y permite ejecutar todo con Python estándar. Si se necesita Databricks, se implementaría otra clase que cumpla `Repositorio` sin modificar reglas, herramientas ni agente.

## Reglas deterministas separadas del LLM

El umbral, fraccionamiento, contratos y lista negra viven en `reglas.py` como funciones puras. El LLM solo recibe el resultado y redacta texto. Esta separación hace que el texto libre no pueda cambiar una decisión ni evitar un bloqueo.

## Orquestación fija

El agente ejecuta una secuencia explícita: empleado, proveedor, bloqueos, contratos, compras, parámetros, reglas y borrador. Se evita function-calling libre porque sería más difícil de auditar y aumentaría el riesgo de que el modelo elija una herramienta inesperada.

## Permisos en código

La unidad sale del empleado cargado por identificador. Todos los proveedores, contratos y compras sensibles reciben esa unidad como filtro obligatorio, y SQLite la aplica dentro de la consulta SQL. El LLM nunca obtiene ni puede modificar la unidad.

## Fail-closed

Si falta el proveedor, el NIF o los parámetros, la decisión es `REVISION_MANUAL`. Cuando no hay datos suficientes no se estima ni se aplica una ruta menor por conveniencia.

## Supuestos

- El fraccionamiento suma compras del mismo proveedor y categoría dentro de la unidad.
- La ventana de 60 días es inclusiva; exactamente 60 días cuenta.
- Se considera proveedor conocido si tiene compras previas, aunque estén fuera de ventana.
- Los importes se representan con `float` para mantener el ejemplo sencillo.
- `usuario_id` viene del body solo en esta prueba; producción debe obtenerlo del token de Entra ID.

## Terraform

La infraestructura usa un módulo raíz reutilizable por entornos `dev` y `pre`. Key Vault usa autorización RBAC y la identidad tiene el rol mínimo `Key Vault Secrets User`. Los secretos se crean fuera de Terraform con `az keyvault secret set` para no guardarlos en el state. Container App recibe la clave mediante referencia Key Vault.

## Próximos pasos con más tiempo

- Sustituir el body de usuario por autenticación Entra ID.
- Migrar SQLite a Databricks mediante otra implementación de `Repositorio`.
- Cambiar importes a `Decimal` para cálculos financieros exactos.
- Añadir ACR privado y permiso `AcrPull` a la identidad.
- Incorporar CI de pruebas y validación Terraform con GitHub Actions.
- Añadir casos de concurrencia, contratos vencidos y proveedores cruzados entre unidades.
