# Entorno de Container Apps conectado a Log Analytics y aplicación HTTP.
resource "azurerm_container_app_environment" "principal" {
  name                = "cae-${var.nombre_base}"
  location            = var.location
  resource_group_name = var.resource_group_name
  logs_destination    = "log-analytics"

  log_analytics_workspace_id = var.log_analytics_workspace_id

  tags = var.tags
}

resource "azurerm_container_app" "principal" {
  name                         = "ca-${var.nombre_base}"
  container_app_environment_id = azurerm_container_app_environment.principal.id
  resource_group_name          = var.resource_group_name
  revision_mode                = "Single"
  tags                         = var.tags

  identity {
    type         = "UserAssigned"
    identity_ids = [var.identity_id]
  }

  secret {
    name                = "azure-openai-api-key"
    key_vault_secret_id = var.key_vault_secret_id
    identity            = var.identity_id
  }

  template {
    min_replicas = var.min_replicas

    container {
      name   = "agente-compras"
      image  = var.container_image
      cpu    = 0.25
      memory = "0.5Gi"

      env {
        name  = "LLM_PROVEEDOR"
        value = var.llm_proveedor
      }

      env {
        name  = "RUTA_BD"
        value = var.ruta_bd
      }

      env {
        name        = "AZURE_OPENAI_API_KEY"
        secret_name = "azure-openai-api-key"
      }

      env {
        name  = "APPLICATIONINSIGHTS_CONNECTION_STRING"
        value = var.application_insights_connection
      }
    }
  }

  ingress {
    external_enabled = true
    target_port      = 8000
    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }
}
