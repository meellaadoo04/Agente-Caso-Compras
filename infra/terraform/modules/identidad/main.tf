# Identidad administrada usada por Container App y por el rol de Key Vault.
resource "azurerm_user_assigned_identity" "principal" {
  name                = var.nombre
  location            = var.location
  resource_group_name = var.resource_group_name
  tags                = var.tags
}
