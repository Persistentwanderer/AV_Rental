terraform {
  required_version = ">= 1.6"

  required_providers {
    ovh = {
      source  = "ovh/ovh"
      version = "~> 2.0"
    }
  }
}

provider "ovh" {
  # Configure OVH_ENDPOINT, OVH_APPLICATION_KEY, OVH_APPLICATION_SECRET,
  # and OVH_CONSUMER_KEY via environment variables (never commit credentials).
}
