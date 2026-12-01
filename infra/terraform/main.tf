# Punto de entrada raíz.
# Construye nombres consistentes y pasa datos mínimos entre módulos.

data "azurerm_client_config" "actual" {}

locals {
  nombre_base = "${var.proyecto}-${var.entorno}"
  tags_comunes = merge(var.tags, {
    proyecto = var.proyecto
    entorno  = var.entorno
  })
}

resource "azurerm_resource_group" "principal" {
  name     = "rg-${local.nombre_base}"
  location = var.location
  tags     = local.tags_comunes
}

module "identidad" {
  source              = "./modules/identidad"
  nombre              = "id-${local.nombre_base}"
  location            = azurerm_resource_group.principal.location
  resource_group_name = azurerm_resource_group.principal.name
  tags                = local.tags_comunes
}

module "monitorizacion" {
  source              = "./modules/monitorizacion"
  nombre              = "log-${local.nombre_base}"
  location            = azurerm_resource_group.principal.location
  resource_group_name = azurerm_resource_group.principal.name
  sku                 = var.sku_log_analytics
  retencion_dias      = var.retencion_logs_dias
  tags                = local.tags_comunes
}

module "key_vault" {
  source                = "./modules/key_vault"
  nombre                = "kv-${var.proyecto}-${var.entorno}-${var.kv_suffix}"
  location              = azurerm_resource_group.principal.location
  resource_group_name   = azurerm_resource_group.principal.name
  tenant_id             = data.azurerm_client_config.actual.tenant_id
  identity_principal_id = module.identidad.principal_id
  tags                  = local.tags_comunes
}

module "container_app" {
  source                          = "./modules/container_app"
  nombre_base                     = local.nombre_base
  location                        = azurerm_resource_group.principal.location
  resource_group_name             = azurerm_resource_group.principal.name
  identity_id                     = module.identidad.id
  log_analytics_workspace_id      = module.monitorizacion.workspace_id
  log_analytics_shared_key        = module.monitorizacion.shared_key
  application_insights_connection = module.monitorizacion.connection_string
  key_vault_secret_id             = "${module.key_vault.uri}secrets/AZURE-OPENAI-API-KEY"
  container_image                 = var.container_image
  llm_proveedor                   = var.llm_proveedor
  ruta_bd                         = var.ruta_bd
  min_replicas                    = var.min_replicas
  tags                            = local.tags_comunes
}
