# Entradas tipadas del módulo de Key Vault.

variable "nombre" { type = string }
variable "location" { type = string }
variable "resource_group_name" { type = string }
variable "tenant_id" { type = string }
variable "identity_principal_id" { type = string }
variable "tags" { type = map(string) }
