# Variables compartidas por los entornos dev y pre.

variable "proyecto" {
  description = "Nombre corto del proyecto usado para nombrar recursos."
  type        = string
}

variable "entorno" {
  description = "Nombre del entorno, por ejemplo dev o pre."
  type        = string
}

variable "location" {
  description = "Región Azure donde se crean los recursos."
  type        = string
}

variable "tags" {
  description = "Etiquetas comunes aplicadas a los recursos."
  type        = map(string)
  default     = {}
}

variable "sku_log_analytics" {
  description = "SKU de Log Analytics Workspace."
  type        = string
  default     = "PerGB2018"
}

variable "retencion_logs_dias" {
  description = "Retención diaria de registros."
  type        = number
  default     = 30
}

variable "min_replicas" {
  description = "Número mínimo de réplicas de Container App."
  type        = number
  default     = 1
}

variable "kv_suffix" {
  description = "Sufijo único para el nombre globalmente único del Key Vault."
  type        = string
}

variable "container_image" {
  description = "Imagen que ejecutará la API de compras."
  type        = string
}

variable "llm_proveedor" {
  description = "Proveedor seleccionado por el agente: falso o azure."
  type        = string
  default     = "falso"
}

variable "ruta_bd" {
  description = "Ruta de la base SQLite accesible por la aplicación."
  type        = string
  default     = "data/compras.db"
}
