output "cluster_id" {
  description = "OVH MKS cluster ID."
  value       = ovh_cloud_project_kube.trial.id
}

output "kubeconfig" {
  description = "Raw kubeconfig content for accessing the MKS cluster."
  value       = ovh_cloud_project_kube.trial.kubeconfig
  sensitive   = true
}

output "registry_url" {
  description = "OVH Managed Private Registry URL (null if disabled)."
  value       = var.enable_private_registry ? ovh_cloud_project_containerregistry.trial[0].url : null
}
