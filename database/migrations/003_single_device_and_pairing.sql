-- Migration 003: Single Unified PlantIQ Device (PIQ-2026-001) & User-Device Pairing Security
ALTER TABLE devices
  ADD COLUMN pairing_password_hash VARCHAR(255) NULL AFTER firmware_version,
  ADD COLUMN qr_pairing_code VARCHAR(120) NULL AFTER pairing_password_hash;

CREATE TABLE IF NOT EXISTS user_devices (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    device_id VARCHAR(50) NOT NULL,
    paired_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_user_device (user_id, device_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (device_id) REFERENCES devices(device_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
