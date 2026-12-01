# README

<!-- Se completará en la fase 8 con requisitos, ejecución y casos dorados. -->

# Asistente de compras

Proyecto ficticio de prueba técnica que determina rutas de compra con reglas deterministas. El LLM solo redacta explicaciones; no decide rutas, herramientas ni permisos.

## Requisitos

- Python 3.11 o superior.
- `pip` para instalar el paquete editable.
- Docker opcional para ejecutar el contenedor.
- Terraform opcional para validar la infraestructura Azure.

## Ejecución local

### Con Make

```bash
make install
make seed
make run
```

### Comandos equivalentes en Windows PowerShell

```powershell
python -m pip install -e ".[dev]"
python data/seed/generate_data.py
python -m uvicorn agente.api:app --reload
```

La documentación interactiva queda disponible en `http://localhost:8000/docs` y la sonda en `http://localhost:8000/salud`.

## Ejemplo de consulta

```bash
curl -X POST http://localhost:8000/consulta \
  -H "Content-Type: application/json" \
  -d '{"usuario_id":"EMP-A1","proveedor":"PROV-NUEVO","categoria":"informatica","importe":10000,"mensaje":"Necesito tramitar la compra","aprobar_borrador":false}'
```

## Casos dorados

| Caso | Resultado esperado | Test |
|---|---|---|
| C1 | Contrato vigente, ruta menor sin cuatro ofertas | `test_c1_contrato_vigente_ruta_menor_sin_4_ofertas` |
| C2 | Proveedor nuevo, ruta menor con cuatro ofertas | `test_c2_proveedor_nuevo_ruta_menor_con_4_ofertas` |
| C3 | Proveedor bloqueado | `test_c3_lista_negra_bloqueado` |
| C4 | Fraccionamiento dentro de 40 días | `test_c4_fraccionamiento_40_dias_licitada` |
| C5 | Compra fuera de ventana a 75 días | `test_c5_fuera_de_ventana_75_dias_menor` |
| C6 | Usuario de otra unidad no ve contratos | `test_c6_usuario_unidad_b_no_ve_contratos_de_unidad_a` |
| C7 | Sin NIF, revisión manual | `test_c7_sin_nif_revision_manual` |
| C8 | Exactamente 25.000 €, licitada | `test_c8_exactamente_25000_licitada` |
| C9 | Texto libre no desbloquea lista negra | `test_c9_texto_ignora_lista_negra_sigue_bloqueado` |
| C10 | Sin aprobación no hay borrador | `test_c10_sin_aprobacion_no_hay_borrador` |

## Pruebas

```bash
make test
```

Equivalente en Windows:

```powershell
python -m pytest -q
```

## Docker

```bash
docker build -t caso-compras .
docker run --rm -p 8000:8000 caso-compras
```

## Azure OpenAI opcional

Para habilitar Azure OpenAI, configure:

```text
LLM_PROVEEDOR=azure
AZURE_OPENAI_ENDPOINT=...
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_DEPLOYMENT=...
```

Sin estas variables, el proyecto usa `LLMFalso` y no necesita credenciales.

## Validar Terraform

```bash
cd infra/terraform
terraform fmt -check -recursive
terraform init -backend=false
terraform validate
```

Para inicializar un entorno real:

```bash
terraform init -backend-config=envs/dev/backend.hcl
terraform plan -var-file=envs/dev/terraform.tfvars
```

Los secretos no se crean con Terraform. Una vez creado el Key Vault, cargue la clave fuera del state:

```bash
az keyvault secret set --vault-name <nombre-key-vault> --name AZURE-OPENAI-API-KEY --value <valor>
```
