# Configuración parcial del backend Azure Storage para el entorno pre.

# Valores ficticios sustituidos por la infraestructura real antes de inicializar.
resource_group_name  = "rg-tfstate-compras-pre"
storage_account_name = "stcompraspre001"
container_name       = "tfstate"
key                  = "compras/pre.tfstate"
use_azuread_auth     = true
