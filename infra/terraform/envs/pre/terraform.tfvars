# Valores del entorno de preproducción.
proyecto            = "compras"
entorno             = "pre"
location            = "westeurope"
container_image     = "compras:pre"
llm_proveedor       = "azure"
ruta_bd             = "data/compras.db"
min_replicas        = 2
retencion_logs_dias = 60
kv_suffix           = "pre01"
sku_log_analytics   = "PerGB2018"
tags = {
  ambiente = "preproduccion"
  proyecto = "caso-compras"
}
