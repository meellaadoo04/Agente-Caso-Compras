# Valores útiles para operaciones posteriores sin exponer secretos.

output "resource_group_name" {
  description = "Nombre del grupo de recursos creado."
  value       = azurerm_resource_group.principal.name
}

output "container_app_fqdn" {
  description = "FQDN público asignado a la aplicación, si ingress externo está habilitado."
  value       = module.container_app.fqdn
}

output "key_vault_name" {
  description = "Nombre del Key Vault creado."
  value       = module.key_vault.name
}
