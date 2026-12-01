# Entradas tipadas del módulo de Container App.

variable "nombre_base" { type = string }
variable "location" { type = string }
variable "resource_group_name" { type = string }
variable "identity_id" { type = string }
variable "log_analytics_workspace_id" { type = string }
variable "log_analytics_shared_key" {
  type      = string
  sensitive = true
}
variable "application_insights_connection" {
  type      = string
  sensitive = true
}
variable "key_vault_secret_id" { type = string }
variable "container_image" { type = string }
variable "llm_proveedor" { type = string }
variable "ruta_bd" { type = string }
variable "min_replicas" { type = number }
variable "tags" { type = map(string) }
