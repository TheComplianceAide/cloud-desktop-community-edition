locals {
  desktop_tag = "${var.prefix}-iap-rdp"
}

resource "google_compute_network" "desktop" {
  name                    = "${var.prefix}-vpc"
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "desktop" {
  name                     = "${var.prefix}-subnet"
  network                  = google_compute_network.desktop.id
  region                   = var.region
  ip_cidr_range            = var.subnet_cidr
  private_ip_google_access = true

  log_config {
    aggregation_interval = "INTERVAL_30_SEC"
    flow_sampling        = 0.5
    metadata             = "EXCLUDE_ALL_METADATA"
  }
}

resource "google_compute_firewall" "iap_rdp" {
  name          = "${var.prefix}-allow-iap-rdp"
  network       = google_compute_network.desktop.name
  direction     = "INGRESS"
  priority      = 1000
  source_ranges = ["35.235.240.0/20"]
  target_tags   = [local.desktop_tag]

  allow {
    protocol = "tcp"
    ports    = ["3389"]
  }

  log_config {
    metadata = "EXCLUDE_ALL_METADATA"
  }
}

resource "google_compute_router" "desktop" {
  count   = var.enable_nat ? 1 : 0
  name    = "${var.prefix}-router"
  region  = var.region
  network = google_compute_network.desktop.id
}

resource "google_compute_router_nat" "desktop" {
  count                              = var.enable_nat ? 1 : 0
  name                               = "${var.prefix}-nat"
  region                             = var.region
  router                             = google_compute_router.desktop[0].name
  nat_ip_allocate_option             = "AUTO_ONLY"
  source_subnetwork_ip_ranges_to_nat = "LIST_OF_SUBNETWORKS"

  subnetwork {
    name                    = google_compute_subnetwork.desktop.id
    source_ip_ranges_to_nat = ["PRIMARY_IP_RANGE"]
  }

  log_config {
    enable = true
    filter = "ERRORS_ONLY"
  }
}

resource "google_compute_instance" "desktop" {
  name         = "${var.prefix}-win"
  machine_type = var.machine_type
  zone         = var.zone
  tags         = [local.desktop_tag]

  boot_disk {
    auto_delete = true
    initialize_params {
      image = var.windows_image
      size  = 80
      type  = "pd-balanced"
    }
  }

  network_interface {
    subnetwork = google_compute_subnetwork.desktop.id
    stack_type = "IPV4_ONLY"
    # No access_config: this VM has no external IP.
  }

  # No service_account block: the VM gets no attached identity.
  metadata = {
    block-project-ssh-keys = "true"
    serial-port-enable     = "false"
  }

  shielded_instance_config {
    enable_secure_boot          = true
    enable_vtpm                 = true
    enable_integrity_monitoring = true
  }

  lifecycle {
    precondition {
      condition     = startswith(var.zone, "${var.region}-")
      error_message = "The zone must belong to the selected subnet region."
    }

    postcondition {
      condition     = length(self.service_account) == 0 && length(self.network_interface[0].access_config) == 0
      error_message = "A VM service account or external IPv4 address was present; do not use the desktop."
    }
  }
}
