variable "project_id" {
  type        = string
  description = "Billing-enabled sandbox project ID; this module does not create or enable a project."

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{4,28}[a-z0-9]$", var.project_id))
    error_message = "Provide a valid Google Cloud project ID (not its display name or project number)."
  }
}

variable "prefix" {
  type        = string
  description = "Short name prefix unique within the project."
  default     = "desktop-lab"

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,18}[a-z0-9]$", var.prefix))
    error_message = "Use 3–20 lowercase letters, digits or hyphens, starting with a letter and ending with a letter or digit."
  }
}

variable "region" {
  type        = string
  description = "Commercial Google Cloud region."
  default     = "us-central1"
}

variable "zone" {
  type        = string
  description = "Zone within the selected region."
  default     = "us-central1-a"
}

variable "subnet_cidr" {
  type        = string
  description = "IPv4 address range for the dedicated private subnet."
  default     = "10.83.20.0/24"

  validation {
    condition     = can(cidrnetmask(var.subnet_cidr))
    error_message = "Use a valid IPv4 CIDR."
  }
}

variable "machine_type" {
  type        = string
  description = "Compute Engine machine type available in the selected zone."
  default     = "e2-standard-2"
}

variable "windows_image" {
  type        = string
  description = "Official Windows Server image family or exact Shielded-compatible image; pin an approved image version for shared use."
  default     = "projects/windows-cloud/global/images/family/windows-2022"

  validation {
    condition     = can(regex("^projects/windows-cloud/global/images/(family/)?windows-[a-z0-9-]+$", var.windows_image))
    error_message = "Use a Windows Server image or image family from the windows-cloud project."
  }
}

variable "enable_nat" {
  type        = bool
  description = "Enable Cloud NAT for outbound internet, e.g. a reviewed Windows Update window. Does not attach a public address to the VM."
  default     = false
}
