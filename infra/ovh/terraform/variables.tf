variable "ovh_service_name" {
  description = "OVH Public Cloud project ID (service name)."
  type        = string
}

variable "region" {
  description = "OVH Public Cloud region for the MKS cluster."
  type        = string
  default     = "GRA11"
}

variable "cluster_name" {
  description = "Name of the OVH Managed Kubernetes cluster."
  type        = string
  default     = "av-rental-trial-mks"
}

variable "kubernetes_version" {
  description = "OVH MKS Kubernetes minor version."
  type        = string
  default     = "1.32"
}

variable "node_flavor" {
  description = "OVH Public Cloud instance flavor for worker nodes."
  type        = string
  default     = "b3-8"
}

variable "desired_nodes" {
  description = "Initial node count for the default pool."
  type        = number
  default     = 2
}

variable "min_nodes" {
  description = "Minimum autoscaled node count."
  type        = number
  default     = 2
}

variable "max_nodes" {
  description = "Maximum autoscaled node count."
  type        = number
  default     = 3
}

variable "enable_private_registry" {
  description = "Set true to provision an OVH Managed Private Registry (Harbor)."
  type        = bool
  default     = false
}

variable "registry_plan" {
  description = "OVH Managed Private Registry plan name (e.g. SMALL, MEDIUM, LARGE)."
  type        = string
  default     = "SMALL"
}
