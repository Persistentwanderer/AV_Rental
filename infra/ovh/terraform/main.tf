resource "ovh_cloud_project_kube" "trial" {
  service_name = var.ovh_service_name
  name         = var.cluster_name
  region       = var.region
  version      = var.kubernetes_version
}

resource "ovh_cloud_project_kube_nodepool" "default" {
  service_name  = var.ovh_service_name
  kube_id       = ovh_cloud_project_kube.trial.id
  name          = "trial-pool"
  flavor_name   = var.node_flavor
  desired_nodes = var.desired_nodes
  min_nodes     = var.min_nodes
  max_nodes     = var.max_nodes
  autoscale     = true
  anti_affinity = true
  monthly_billed = false
}

data "ovh_cloud_project_capabilities_containerregistry_filter" "plan" {
  count        = var.enable_private_registry ? 1 : 0
  service_name = var.ovh_service_name
  plan_name    = var.registry_plan
  region       = var.region
}

resource "ovh_cloud_project_containerregistry" "trial" {
  count        = var.enable_private_registry ? 1 : 0
  service_name = var.ovh_service_name
  plan_id      = data.ovh_cloud_project_capabilities_containerregistry_filter.plan[0].id
  region       = var.region
  name         = "${var.cluster_name}-registry"
}
