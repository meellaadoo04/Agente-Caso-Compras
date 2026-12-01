# Datos públicos producidos por el módulo de Container App.

output "fqdn" {
  description = "FQDN público de la aplicación."
  value       = azurerm_container_app.principal.latest_revision_fqdn
}
