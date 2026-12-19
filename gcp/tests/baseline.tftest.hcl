mock_provider "google" {}

variables {
  project_id = "synthetic-lab-12345"
}

run "private_default" {
  command = plan

  assert {
    condition     = length(google_compute_instance.desktop.network_interface[0].access_config) == 0 && google_compute_instance.desktop.network_interface[0].stack_type == "IPV4_ONLY"
    error_message = "The desktop must not have an external IPv4 or IPv6 address."
  }

  assert {
    condition     = length(google_compute_instance.desktop.service_account) == 0
    error_message = "The desktop must not attach a cloud service account."
  }

  assert {
    condition     = contains(google_compute_firewall.iap_rdp.source_ranges, "35.235.240.0/20") && length(google_compute_firewall.iap_rdp.source_ranges) == 1 && toset(one(google_compute_firewall.iap_rdp.allow).ports) == toset(["3389"]) && one(google_compute_firewall.iap_rdp.allow).protocol == "tcp"
    error_message = "The only ingress exception must be TCP 3389 from Google's IAP range."
  }

  assert {
    condition     = google_compute_instance.desktop.shielded_instance_config[0].enable_secure_boot && google_compute_instance.desktop.shielded_instance_config[0].enable_vtpm && google_compute_instance.desktop.shielded_instance_config[0].enable_integrity_monitoring
    error_message = "The Windows VM must enable Shielded VM controls."
  }

  assert {
    condition     = google_compute_subnetwork.desktop.private_ip_google_access && length(google_compute_router_nat.desktop) == 0
    error_message = "Private Google Access must be enabled and outbound NAT must remain opt-in."
  }
}

run "explicit_nat" {
  command = plan

  variables {
    enable_nat = true
  }

  assert {
    condition     = length(google_compute_router_nat.desktop) == 1 && google_compute_router_nat.desktop[0].source_subnetwork_ip_ranges_to_nat == "LIST_OF_SUBNETWORKS" && length(google_compute_instance.desktop.network_interface[0].access_config) == 0
    error_message = "Opt-in NAT must stay subnet-scoped and must not expose the VM directly."
  }
}

run "reject_mismatched_zone" {
  command = plan

  variables {
    zone = "us-east1-b"
  }

  expect_failures = [google_compute_instance.desktop]
}
