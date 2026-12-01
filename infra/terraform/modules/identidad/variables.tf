# Entradas tipadas del módulo de identidad.

variable "nombre" {
  description = "Nombre de la identidad administrada."
  type        = string
}

variable "location" {
  description = "Región Azure."
  type        = string
}

variable "resource_group_name" {
  description = "Grupo de recursos donde se crea la identidad."
  type        = string
}

variable "tags" {
  description = "Etiquetas comunes."
  type        = map(string)
}
