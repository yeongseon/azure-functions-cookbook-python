terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = ">= 3.85, < 4.0"
    }
  }
}

provider "azurerm" {
  features {}
}

variable "base_name" {
  type = string
}

variable "location" {
  type    = string
  default = "eastus"
}

variable "aad_client_id" {
  type        = string
  description = "Application (client) ID of the Entra ID app registration that protects the API"
}

variable "allowed_tenant_ids" {
  type        = string
  description = "Entra ID tenant IDs allowed to call the API, comma-separated (read as ALLOWED_TENANT_IDS)"
}

variable "tenant_auth_endpoint" {
  type        = string
  default     = "https://login.microsoftonline.com/organizations/v2.0"
  description = "Token issuer EasyAuth accepts; the organizations endpoint accepts work and school accounts from any tenant"
}

locals {
  storage_account_name = substr("${replace(lower(var.base_name), "-", "")}store", 0, 24)
}

resource "azurerm_resource_group" "rg" {
  name     = "${var.base_name}-rg"
  location = var.location
}

resource "azurerm_storage_account" "sa" {
  name                     = local.storage_account_name
  resource_group_name      = azurerm_resource_group.rg.name
  location                 = azurerm_resource_group.rg.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  min_tls_version          = "TLS1_2"
  allow_nested_items_to_be_public = false
}

resource "azurerm_service_plan" "plan" {
  name                = "${var.base_name}-plan"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  os_type             = "Linux"
  sku_name            = "Y1"
}

resource "azurerm_linux_function_app" "func" {
  name                       = var.base_name
  resource_group_name        = azurerm_resource_group.rg.name
  location                   = azurerm_resource_group.rg.location
  service_plan_id            = azurerm_service_plan.plan.id
  storage_account_name       = azurerm_storage_account.sa.name
  storage_account_access_key = azurerm_storage_account.sa.primary_access_key
  https_only                 = true

  site_config {
    application_stack {
      python_version = "3.11"
    }
  }

  auth_settings_v2 {
    auth_enabled           = true
    require_authentication = true
    unauthenticated_action = "Return401"
    default_provider       = "azureactivedirectory"

    login {
      token_store_enabled = false
    }

    active_directory_v2 {
      client_id            = var.aad_client_id
      tenant_auth_endpoint = var.tenant_auth_endpoint
      allowed_audiences    = [var.aad_client_id, "api://${var.aad_client_id}"]
    }
  }

  app_settings = {
    FUNCTIONS_EXTENSION_VERSION   = "~4"
    FUNCTIONS_WORKER_RUNTIME      = "python"
    SCM_DO_BUILD_DURING_DEPLOYMENT = "1"
    ALLOWED_TENANT_IDS             = var.allowed_tenant_ids
  }
}
