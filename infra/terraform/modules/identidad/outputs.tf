# Identificadores producidos por el módulo de identidad.

output "id" {
  description = "Resource ID de la identidad."
  value       = azurerm_user_assigned_identity.principal.id
}

output "principal_id" {
  description = "Object ID de la identidad para RBAC."
  value       = azurerm_user_assigned_identity.principal.principal_id
}
