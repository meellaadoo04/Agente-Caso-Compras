# Entradas tipadas del módulo de monitorización.

variable "nombre" { type = string }
variable "location" { type = string }
variable "resource_group_name" { type = string }
variable "sku" { type = string }
variable "retencion_dias" { type = number }
variable "tags" { type = map(string) }
