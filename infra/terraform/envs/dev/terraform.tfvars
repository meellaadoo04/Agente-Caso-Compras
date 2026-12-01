# Valores del entorno de desarrollo.
proyecto            = "compras"
entorno             = "dev"
location            = "westeurope"
container_image     = "compras:dev"
llm_proveedor       = "falso"
ruta_bd             = "data/compras.db"
min_replicas        = 1
retencion_logs_dias = 30
kv_suffix           = "dev01"
sku_log_analytics   = "PerGB2018"
tags = {
  ambiente = "desarrollo"
  proyecto = "caso-compras"
}
