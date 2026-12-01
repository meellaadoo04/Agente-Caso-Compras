# Datos producidos por el módulo de monitorización.

output "workspace_id" {
  description = "Resource ID del workspace Log Analytics."
  value       = azurerm_log_analytics_workspace.principal.id
}

output "shared_key" {
  description = "Clave compartida para conectar Container Apps."
  value       = azurerm_log_analytics_workspace.principal.primary_shared_key
  sensitive   = true
}

output "connection_string" {
  description = "Connection string de Application Insights."
  value       = azurerm_application_insights.principal.connection_string
  sensitive   = true
}
