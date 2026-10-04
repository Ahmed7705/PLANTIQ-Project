# 06. Database Plan & Relational Schema

## 1. Database Overview
- **RDBMS**: MariaDB / MySQL 11+
- **Database Name**: `plantiq_db`
- **Charset & Collation**: `utf8mb4` / `utf8mb4_unicode_ci` (Full bilingual English/Arabic support)

## 2. Table Specifications & Relationships

```mermaid
erDiagram
    USERS ||--o{ DEVICES : owns
    DEVICES ||--o{ SENSOR_DATA : logs
    DEVICES ||--o{ IMAGES : captures
    DEVICES ||--o{ ALERTS : generates
    IMAGES ||--o{ ALERTS : associates
    USERS ||--o{ AUDIT_LOGS : records
    USERS ||--o{ NOTIFICATIONS : receives
```

### Table 1: `users`
- `user_id`: INT AUTO_INCREMENT PRIMARY KEY
- `username`: VARCHAR(50) NOT NULL UNIQUE
- `name`: VARCHAR(100) NOT NULL
- `email`: VARCHAR(120) NOT NULL UNIQUE
- `password_hash`: VARCHAR(255) NOT NULL
- `role`: ENUM('ADMIN', 'USER') DEFAULT 'USER'
- `phone`: VARCHAR(20) NULL
- `status`: ENUM('ACTIVE', 'SUSPENDED', 'PENDING') DEFAULT 'ACTIVE'
- `preferred_language`: VARCHAR(5) DEFAULT 'en'
- `preferred_theme`: VARCHAR(10) DEFAULT 'dark'
- `last_login_at`: DATETIME NULL
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP
- `updated_at`: DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP

### Table 2: `devices`
- `device_id`: VARCHAR(50) PRIMARY KEY (e.g., 'DEV-01', 'SN-101')
- `user_id`: INT NOT NULL, FOREIGN KEY REFERENCES users(user_id) ON DELETE CASCADE
- `device_name`: VARCHAR(100) NOT NULL
- `zone`: VARCHAR(50) NOT NULL (e.g., 'Zone A - North')
- `location_desc`: VARCHAR(255) NULL
- `firmware_version`: VARCHAR(20) DEFAULT 'v1.0.4'
- `status`: ENUM('ONLINE', 'WARNING', 'OFFLINE', 'MAINTENANCE') DEFAULT 'ONLINE'
- `is_simulated`: TINYINT(1) DEFAULT 0
- `battery_level`: INT DEFAULT 100
- `last_heartbeat_at`: DATETIME DEFAULT CURRENT_TIMESTAMP
- `installed_at`: DATE DEFAULT (CURRENT_DATE)
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### Table 3: `sensor_data`
- `record_id`: BIGINT AUTO_INCREMENT PRIMARY KEY
- `device_id`: VARCHAR(50) NOT NULL, FOREIGN KEY REFERENCES devices(device_id) ON DELETE CASCADE
- `moisture_value`: DECIMAL(5,2) NOT NULL (0 - 100%)
- `temperature`: DECIMAL(5,2) NOT NULL (°C)
- `ph_level`: DECIMAL(4,2) DEFAULT 6.50 (0 - 14)
- `nitrogen`: DECIMAL(6,2) NOT NULL (mg/kg)
- `phosphorus`: DECIMAL(6,2) NOT NULL (mg/kg)
- `potassium`: DECIMAL(6,2) NOT NULL (mg/kg)
- `is_simulated`: TINYINT(1) DEFAULT 0
- `timestamp`: DATETIME DEFAULT CURRENT_TIMESTAMP, INDEX(timestamp)

### Table 4: `images`
- `image_id`: BIGINT AUTO_INCREMENT PRIMARY KEY
- `device_id`: VARCHAR(50) NOT NULL, FOREIGN KEY REFERENCES devices(device_id) ON DELETE CASCADE
- `image_url`: VARCHAR(255) NOT NULL
- `category`: ENUM('PLANT_LEAF', 'FIELD_PEST', 'SURVEILLANCE') NOT NULL
- `ai_status`: ENUM('PENDING', 'PROCESSED', 'FAILED') DEFAULT 'PENDING'
- `detected_label`: VARCHAR(100) NULL (e.g., 'Early Blight', 'Bird', 'Healthy')
- `confidence_score`: DECIMAL(5,2) NULL (e.g., 94.20)
- `bounding_box`: JSON NULL
- `recommendation`: TEXT NULL
- `timestamp`: DATETIME DEFAULT CURRENT_TIMESTAMP

### Table 5: `pest_detections`
- `detection_id`: BIGINT AUTO_INCREMENT PRIMARY KEY
- `device_id`: VARCHAR(50) NOT NULL, FOREIGN KEY REFERENCES devices(device_id) ON DELETE CASCADE
- `camera_name`: VARCHAR(50) DEFAULT 'Cam 01 - Zone C'
- `pest_type`: VARCHAR(50) NOT NULL (e.g., 'Bird', 'Wild Boar', 'Rodent', 'Locust')
- `confidence`: DECIMAL(5,2) NOT NULL
- `threat_level`: ENUM('LOW', 'MEDIUM', 'HIGH', 'CRITICAL') DEFAULT 'MEDIUM'
- `deterrent_action_taken`: VARCHAR(100) DEFAULT 'Pattern B Acoustic Triggered'
- `deterrent_status`: ENUM('TRIGGERED', 'STANDBY', 'FAILED', 'MANUAL_OVERRIDE') DEFAULT 'TRIGGERED'
- `image_url`: VARCHAR(255) NULL
- `timestamp`: DATETIME DEFAULT CURRENT_TIMESTAMP

### Table 6: `alerts`
- `alert_id`: BIGINT AUTO_INCREMENT PRIMARY KEY
- `device_id`: VARCHAR(50) NOT NULL, FOREIGN KEY REFERENCES devices(device_id) ON DELETE CASCADE
- `image_id`: BIGINT NULL, FOREIGN KEY REFERENCES images(image_id) ON DELETE SET NULL
- `alert_type`: ENUM('PEST_DETECTED', 'DISEASE_DETECTED', 'LOW_MOISTURE', 'SOIL_DEGRADATION', 'DEVICE_OFFLINE', 'SENSOR_ERROR') NOT NULL
- `severity`: ENUM('CRITICAL', 'WARNING', 'INFO') NOT NULL
- `title`: VARCHAR(150) NOT NULL
- `description`: TEXT NOT NULL
- `status`: ENUM('ACTIVE', 'RESOLVED', 'DISMISSED') DEFAULT 'ACTIVE'
- `resolved_by`: INT NULL, FOREIGN KEY REFERENCES users(user_id) ON DELETE SET NULL
- `resolved_at`: DATETIME NULL
- `timestamp`: DATETIME DEFAULT CURRENT_TIMESTAMP, INDEX(timestamp)

### Table 7: `notifications`
- `notification_id`: BIGINT AUTO_INCREMENT PRIMARY KEY
- `user_id`: INT NOT NULL, FOREIGN KEY REFERENCES users(user_id) ON DELETE CASCADE
- `title`: VARCHAR(150) NOT NULL
- `message`: TEXT NOT NULL
- `type`: ENUM('ALERT', 'SYSTEM', 'DETECTION') DEFAULT 'ALERT'
- `is_read`: TINYINT(1) DEFAULT 0
- `link`: VARCHAR(255) NULL
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### Table 8: `audit_logs`
- `log_id`: BIGINT AUTO_INCREMENT PRIMARY KEY
- `user_id`: INT NULL, FOREIGN KEY REFERENCES users(user_id) ON DELETE SET NULL
- `action`: VARCHAR(50) NOT NULL (e.g., 'USER_CREATED', 'DEVICE_UPDATED', 'ALERT_RESOLVED')
- `entity_type`: VARCHAR(50) NOT NULL
- `entity_id`: VARCHAR(50) NULL
- `details`: JSON NULL
- `ip_address`: VARCHAR(45) NULL
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP, INDEX(created_at)

### Table 9: `system_settings`
- `setting_key`: VARCHAR(50) PRIMARY KEY
- `setting_value`: TEXT NOT NULL
- `description`: VARCHAR(255) NULL
- `updated_at`: DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
