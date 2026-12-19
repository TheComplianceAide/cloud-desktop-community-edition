output "instance_name" {
  description = "Name used by the operator for a scoped IAP tunnel and password bootstrap."
  value       = google_compute_instance.desktop.name
}

output "instance_zone" {
  description = "Zone used by the operator; the instance has no external IP."
  value       = var.zone
}
