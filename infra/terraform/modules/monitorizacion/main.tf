# Workspace de logs y Application Insights asociado al mismo workspace.
resource "azurerm_log_analytics_workspace" "principal" {
  name                = var.nombre
  location            = var.location
  resource_group_name = var.resource_group_name
  sku                 = var.sku
  retention_in_days   = var.retencion_dias
  tags                = var.tags
}

resource "azurerm_application_insights" "principal" {
  name                = "appi-${var.nombre}"
  location            = var.location
  resource_group_name = var.resource_group_name
  workspace_id        = azurerm_log_analytics_workspace.principal.id
  application_type    = "web"
  tags                = var.tags
}
