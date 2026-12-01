# Configuración parcial del backend Azure Storage para el entorno dev.

# Valores ficticios sustituidos por la infraestructura real antes de inicializar.
resource_group_name  = "rg-tfstate-compras-dev"
storage_account_name = "stcomprasdev001"
container_name       = "tfstate"
key                  = "compras/dev.tfstate"
use_azuread_auth     = true
