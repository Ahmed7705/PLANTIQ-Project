-- PLANTIQ Smart Agriculture System - Relational Database Schema
-- Charset: utf8mb4, Collation: utf8mb4_unicode_ci

SET FOREIGN_KEY_CHECKS = 0;

-- 1. Users Table
DROP TABLE IF EXISTS audit_logs;
DROP TABLE IF EXISTS notifications;
DROP TABLE IF EXISTS alerts;
DROP TABLE IF EXISTS plant_health;
DROP TABLE IF EXISTS pest_detections;
DROP TABLE IF EXISTS images;
DROP TABLE IF EXISTS sensor_data;
DROP TABLE IF EXISTS sensors;
DROP TABLE IF EXISTS devices;
DROP TABLE IF EXISTS crops;
DROP TABLE IF EXISTS zones;
DROP TABLE IF EXISTS system_settings;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    university_id VARCHAR(20) NULL,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('ADMIN', 'USER') NOT NULL DEFAULT 'USER',
    job_title VARCHAR(100) NULL,
    phone VARCHAR(30) NULL,
    status ENUM('ACTIVE', 'SUSPENDED', 'PENDING') NOT NULL DEFAULT 'ACTIVE',
    preferred_language VARCHAR(5) NOT NULL DEFAULT 'en',
    preferred_theme VARCHAR(10) NOT NULL DEFAULT 'dark',
    avatar_url VARCHAR(255) NULL,
    is_verified TINYINT(1) NOT NULL DEFAULT 1,
    verification_code VARCHAR(10) NULL,
    verification_expires_at DATETIME NULL,
    reset_code VARCHAR(10) NULL,
    reset_expires_at DATETIME NULL,
    last_login_at DATETIME NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_user_role (role),
    INDEX idx_user_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Farm Zones Table
CREATE TABLE zones (
    zone_id INT AUTO_INCREMENT PRIMARY KEY,
    zone_name VARCHAR(100) NOT NULL UNIQUE,
    zone_code VARCHAR(30) NOT NULL UNIQUE,
    description VARCHAR(255) NULL,
    area_hectares DECIMAL(6,2) DEFAULT 1.5,
    crop_type VARCHAR(100) DEFAULT 'Tomatoes',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Crops / Plant Profiles Table
CREATE TABLE crops (
    crop_id INT AUTO_INCREMENT PRIMARY KEY,
    crop_name VARCHAR(100) NOT NULL,
    scientific_name VARCHAR(120) NULL,
    optimal_moisture_min DECIMAL(5,2) DEFAULT 40.0,
    optimal_moisture_max DECIMAL(5,2) DEFAULT 70.0,
    optimal_temp_min DECIMAL(5,2) DEFAULT 20.0,
    optimal_temp_max DECIMAL(5,2) DEFAULT 30.0,
    optimal_ph_min DECIMAL(4,2) DEFAULT 6.0,
    optimal_ph_max DECIMAL(4,2) DEFAULT 7.2,
    target_nitrogen DECIMAL(6,2) DEFAULT 70.0,
    target_phosphorus DECIMAL(6,2) DEFAULT 50.0,
    target_potassium DECIMAL(6,2) DEFAULT 80.0,
    description TEXT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Hardware Devices / Field Nodes Table
CREATE TABLE devices (
    device_id VARCHAR(50) PRIMARY KEY,
    device_name VARCHAR(100) NOT NULL,
    zone_id INT NULL,
    user_id INT NULL,
    microcontroller_type VARCHAR(50) DEFAULT 'Arduino Mega / ESP32',
    firmware_version VARCHAR(20) DEFAULT 'v1.2.0',
    ip_address VARCHAR(45) NULL,
    mac_address VARCHAR(30) NULL,
    status ENUM('ONLINE', 'WARNING', 'OFFLINE', 'MAINTENANCE') NOT NULL DEFAULT 'ONLINE',
    is_simulated TINYINT(1) NOT NULL DEFAULT 0,
    battery_level INT NOT NULL DEFAULT 100,
    solar_charging TINYINT(1) NOT NULL DEFAULT 1,
    signal_rssi INT NOT NULL DEFAULT -65,
    last_heartbeat_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    installed_at DATE NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (zone_id) REFERENCES zones(zone_id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    INDEX idx_device_status (status),
    INDEX idx_device_simulated (is_simulated)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Individual Sensors on Nodes
CREATE TABLE sensors (
    sensor_id INT AUTO_INCREMENT PRIMARY KEY,
    device_id VARCHAR(50) NOT NULL,
    sensor_type ENUM('SOIL_MOISTURE', 'SOIL_NPK', 'SOIL_PH', 'TEMPERATURE_DHT22', 'SOIL_EC', 'RADAR_MMWAVE', 'PIR_MOTION', 'CAMERA_HD', 'SPEAKER_ACOUSTIC') NOT NULL,
    sensor_name VARCHAR(100) NOT NULL,
    pin_assignment VARCHAR(30) NULL,
    calibration_offset DECIMAL(6,2) DEFAULT 0.00,
    warning_threshold_min DECIMAL(6,2) NULL,
    warning_threshold_max DECIMAL(6,2) NULL,
    status ENUM('OPERATIONAL', 'CALIBRATING', 'FAULTY', 'DISCONNECTED') NOT NULL DEFAULT 'OPERATIONAL',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(device_id) ON DELETE CASCADE,
    INDEX idx_sensor_type (sensor_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Sensor Telemetry Data
CREATE TABLE sensor_data (
    record_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    device_id VARCHAR(50) NOT NULL,
    moisture_value DECIMAL(5,2) NOT NULL,
    temperature DECIMAL(5,2) NOT NULL,
    humidity DECIMAL(5,2) NOT NULL DEFAULT 60.00,
    ph_level DECIMAL(4,2) NOT NULL DEFAULT 6.50,
    ec_salinity DECIMAL(5,2) NOT NULL DEFAULT 1.80,
    nitrogen DECIMAL(6,2) NOT NULL,
    phosphorus DECIMAL(6,2) NOT NULL,
    potassium DECIMAL(6,2) NOT NULL,
    battery_level INT DEFAULT 100,
    is_simulated TINYINT(1) NOT NULL DEFAULT 0,
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(device_id) ON DELETE CASCADE,
    INDEX idx_sensor_device_time (device_id, timestamp),
    INDEX idx_sensor_timestamp (timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Images (Leaf and Pest Captures)
CREATE TABLE images (
    image_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    device_id VARCHAR(50) NULL,
    user_id INT NULL,
    image_url VARCHAR(255) NOT NULL,
    original_filename VARCHAR(150) NULL,
    file_size_bytes INT NULL,
    category ENUM('PLANT_LEAF', 'FIELD_PEST', 'SURVEILLANCE') NOT NULL DEFAULT 'PLANT_LEAF',
    source_type ENUM('CAMERA_AUTO', 'MANUAL_UPLOAD') NOT NULL DEFAULT 'MANUAL_UPLOAD',
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(device_id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. Plant Health & Disease Inferences
CREATE TABLE plant_health (
    health_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    image_id BIGINT NULL,
    device_id VARCHAR(50) NULL,
    user_id INT NULL,
    plant_type VARCHAR(100) DEFAULT 'Tomato',
    disease_name VARCHAR(120) NOT NULL,
    scientific_name VARCHAR(150) NULL,
    confidence DECIMAL(5,2) NOT NULL,
    health_status ENUM('HEALTHY', 'AT_RISK', 'DISEASED') NOT NULL DEFAULT 'HEALTHY',
    affected_region JSON NULL,
    recommendation TEXT NULL,
    status ENUM('PENDING_REVIEW', 'ACTION_TAKEN', 'RESOLVED') DEFAULT 'PENDING_REVIEW',
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (image_id) REFERENCES images(image_id) ON DELETE SET NULL,
    FOREIGN KEY (device_id) REFERENCES devices(device_id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    INDEX idx_health_status (health_status),
    INDEX idx_health_timestamp (timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 9. Pest & Animal Detections & Acoustic Deterrent Events
CREATE TABLE pest_detections (
    detection_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    image_id BIGINT NULL,
    device_id VARCHAR(50) NOT NULL,
    camera_name VARCHAR(50) NOT NULL DEFAULT 'Cam 01 - Zone C',
    pest_type VARCHAR(80) NOT NULL,
    confidence DECIMAL(5,2) NOT NULL,
    threat_level ENUM('LOW', 'MEDIUM', 'HIGH', 'CRITICAL') NOT NULL DEFAULT 'MEDIUM',
    bounding_box JSON NULL,
    acoustic_deterrent_triggered TINYINT(1) NOT NULL DEFAULT 1,
    sound_pattern VARCHAR(50) DEFAULT 'Pattern B (Dynamic Frequency Modulation)',
    duration_seconds INT DEFAULT 15,
    deterrent_status ENUM('ACTIVE', 'COMPLETED', 'SILENCED_BY_USER', 'STANDBY', 'FAILED') DEFAULT 'COMPLETED',
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (image_id) REFERENCES images(image_id) ON DELETE SET NULL,
    FOREIGN KEY (device_id) REFERENCES devices(device_id) ON DELETE CASCADE,
    INDEX idx_pest_threat (threat_level),
    INDEX idx_pest_timestamp (timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 10. System Alerts
CREATE TABLE alerts (
    alert_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    device_id VARCHAR(50) NULL,
    zone_id INT NULL,
    alert_type ENUM('PEST_DETECTED', 'DISEASE_DETECTED', 'LOW_MOISTURE', 'HIGH_SALINITY', 'SOIL_DEGRADATION', 'DEVICE_OFFLINE', 'SENSOR_ERROR') NOT NULL,
    severity ENUM('CRITICAL', 'WARNING', 'INFO') NOT NULL DEFAULT 'INFO',
    title VARCHAR(150) NOT NULL,
    description TEXT NOT NULL,
    status ENUM('ACTIVE', 'RESOLVED', 'DISMISSED') NOT NULL DEFAULT 'ACTIVE',
    resolved_by INT NULL,
    resolved_at DATETIME NULL,
    timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (device_id) REFERENCES devices(device_id) ON DELETE SET NULL,
    FOREIGN KEY (zone_id) REFERENCES zones(zone_id) ON DELETE SET NULL,
    FOREIGN KEY (resolved_by) REFERENCES users(user_id) ON DELETE SET NULL,
    INDEX idx_alert_status (status),
    INDEX idx_alert_severity (severity),
    INDEX idx_alert_timestamp (timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 11. User Notifications
CREATE TABLE notifications (
    notification_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(150) NOT NULL,
    message TEXT NOT NULL,
    category ENUM('ALERT', 'DETECTION', 'SYSTEM', 'HEALTH') NOT NULL DEFAULT 'ALERT',
    severity ENUM('CRITICAL', 'WARNING', 'INFO') NOT NULL DEFAULT 'INFO',
    is_read TINYINT(1) NOT NULL DEFAULT 0,
    action_url VARCHAR(255) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_notif_user_read (user_id, is_read)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 12. Audit Logs (Tamper-evident Admin Tracking)
CREATE TABLE audit_logs (
    log_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    username VARCHAR(50) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'ADMIN',
    action VARCHAR(60) NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_id VARCHAR(50) NULL,
    details JSON NULL,
    ip_address VARCHAR(45) NULL,
    user_agent VARCHAR(255) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    INDEX idx_audit_created (created_at),
    INDEX idx_audit_action (action)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 13. System Settings & Runtime Configuration
CREATE TABLE system_settings (
    setting_key VARCHAR(50) PRIMARY KEY,
    setting_value TEXT NOT NULL,
    setting_group VARCHAR(50) NOT NULL DEFAULT 'GENERAL',
    description VARCHAR(255) NULL,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

SET FOREIGN_KEY_CHECKS = 1;
