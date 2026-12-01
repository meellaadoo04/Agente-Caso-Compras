# Identificadores producidos por el módulo de Key Vault.

output "name" {
  description = "Nombre del Key Vault."
  value       = azurerm_key_vault.principal.name
}

output "uri" {
  description = "URI del Key Vault usado para construir el secret_id."
  value       = azurerm_key_vault.principal.vault_uri
}
