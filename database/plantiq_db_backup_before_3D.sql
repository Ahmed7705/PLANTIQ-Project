/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.19-11.8.3-MariaDB, for debian-linux-gnu (x86_64)
--
-- Host: localhost    Database: plantiq_db
-- ------------------------------------------------------
-- Server version	11.8.3-MariaDB-1+b1 from Debian

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*M!100616 SET @OLD_NOTE_VERBOSITY=@@NOTE_VERBOSITY, NOTE_VERBOSITY=0 */;

--
-- Table structure for table `alerts`
--

DROP TABLE IF EXISTS `alerts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `alerts` (
  `alert_id` bigint(20) NOT NULL AUTO_INCREMENT,
  `device_id` varchar(50) DEFAULT NULL,
  `zone_id` int(11) DEFAULT NULL,
  `alert_type` enum('PEST_DETECTED','DISEASE_DETECTED','LOW_MOISTURE','SOIL_DEGRADATION','DEVICE_OFFLINE','SENSOR_ERROR') NOT NULL,
  `severity` enum('CRITICAL','WARNING','INFO') NOT NULL DEFAULT 'INFO',
  `title` varchar(150) NOT NULL,
  `description` text NOT NULL,
  `status` enum('ACTIVE','RESOLVED','DISMISSED') NOT NULL DEFAULT 'ACTIVE',
  `resolved_by` int(11) DEFAULT NULL,
  `resolved_at` datetime DEFAULT NULL,
  `timestamp` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`alert_id`),
  KEY `device_id` (`device_id`),
  KEY `zone_id` (`zone_id`),
  KEY `resolved_by` (`resolved_by`),
  KEY `idx_alert_status` (`status`),
  KEY `idx_alert_severity` (`severity`),
  KEY `idx_alert_timestamp` (`timestamp`),
  CONSTRAINT `alerts_ibfk_1` FOREIGN KEY (`device_id`) REFERENCES `devices` (`device_id`) ON DELETE SET NULL,
  CONSTRAINT `alerts_ibfk_2` FOREIGN KEY (`zone_id`) REFERENCES `zones` (`zone_id`) ON DELETE SET NULL,
  CONSTRAINT `alerts_ibfk_3` FOREIGN KEY (`resolved_by`) REFERENCES `users` (`user_id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `alerts`
--

LOCK TABLES `alerts` WRITE;
/*!40000 ALTER TABLE `alerts` DISABLE KEYS */;
set autocommit=0;
INSERT INTO `alerts` VALUES
(1,'SN-305',4,'PEST_DETECTED','CRITICAL','Bird Detected in Zone C','Acoustic deterrent system triggered automatically (Pattern B active). Immediate action taken to safeguard ripening crop.','ACTIVE',NULL,NULL,'2026-10-04 03:40:52'),
(2,'SN-102',2,'LOW_MOISTURE','WARNING','Low Moisture in Zone A','Soil moisture dropped to 28% (threshold: 30%). Recommended automated irrigation cycle for Zone A South.','ACTIVE',NULL,NULL,'2026-10-04 03:05:52'),
(3,'SN-101',1,'DISEASE_DETECTED','INFO','Scan Completed','Daily plant health scan completed across Zone A. 1 potential disease spot identified (Early Blight 94%).','ACTIVE',NULL,NULL,'2026-10-04 01:50:52'),
(4,'SN-305',4,'DEVICE_OFFLINE','WARNING','Device Offline: SN-305','Node SN-305 in Zone C stopped transmitting heartbeats. Battery level depleted to 12%. Check solar power connector.','ACTIVE',NULL,NULL,'2026-10-03 15:50:52');
/*!40000 ALTER TABLE `alerts` ENABLE KEYS */;
UNLOCK TABLES;
commit;

--
-- Table structure for table `audit_logs`
--

DROP TABLE IF EXISTS `audit_logs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `audit_logs` (
  `log_id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) DEFAULT NULL,
  `username` varchar(50) NOT NULL,
  `role` varchar(20) NOT NULL DEFAULT 'ADMIN',
  `action` varchar(60) NOT NULL,
  `entity_type` varchar(50) NOT NULL,
  `entity_id` varchar(50) DEFAULT NULL,
  `details` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`details`)),
  `ip_address` varchar(45) DEFAULT NULL,
  `user_agent` varchar(255) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`log_id`),
  KEY `user_id` (`user_id`),
  KEY `idx_audit_created` (`created_at`),
  KEY `idx_audit_action` (`action`),
  CONSTRAINT `audit_logs_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `audit_logs`
--

LOCK TABLES `audit_logs` WRITE;
/*!40000 ALTER TABLE `audit_logs` DISABLE KEYS */;
set autocommit=0;
INSERT INTO `audit_logs` VALUES
(1,1,'kali','ADMIN','SYSTEM_INIT','SYSTEM','1','{\"version\": \"1.0.0\", \"db\": \"plantiq_db\"}','127.0.0.1','CLI Setup Script','2026-10-03 03:50:52'),
(2,1,'kali','ADMIN','NODE_REGISTERED','DEVICE','SN-305','{\"zone\": \"Zone C - West\", \"type\": \"Sentinel\"}','127.0.0.1','Admin Console','2026-10-03 03:50:52'),
(3,2,'yara','USER','ACOUSTIC_OVERRIDE','DETERRENT','SN-305','{\"action\": \"PATTERN_TEST\", \"duration\": 5}','192.168.1.45','Chrome / Linux','2026-10-03 21:50:52'),
(4,2,'yara','USER','ACOUSTIC_TEST_TRIGGERED','DETERRENT','SN-201','{\"pattern\": \"Pattern B\", \"duration\": 5}','127.0.0.1','Python-urllib/3.13','2026-10-04 04:12:28'),
(5,2,'yara','USER','ACOUSTIC_TEST_TRIGGERED','DETERRENT','SN-201','{\"pattern\": \"Pattern B\", \"duration\": 5}','127.0.0.1','Python-urllib/3.13','2026-10-04 04:13:11'),
(6,1,'kali','ADMIN','USER_CREATED','USER','3','{\"username\": \"sami_agri\", \"role\": \"USER\"}','127.0.0.1','Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36','2026-10-04 05:01:57'),
(7,1,'kali','ADMIN','USER_DELETED','USER','3',NULL,'127.0.0.1','Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36','2026-10-04 05:04:59'),
(8,2,'yara','USER','ACOUSTIC_TEST_TRIGGERED','DETERRENT','SN-201','{\"pattern\": \"Pattern B\", \"duration\": 5}','127.0.0.1','Python-urllib/3.13','2026-10-04 05:11:44'),
(9,2,'yara','USER','ACOUSTIC_TEST_TRIGGERED','DETERRENT','SN-201','{\"pattern\": \"Pattern B\", \"duration\": 5}','127.0.0.1','Python-urllib/3.13','2026-10-04 05:14:05'),
(10,2,'yara','USER','ACOUSTIC_TEST_TRIGGERED','DETERRENT','SN-201','{\"pattern\": \"Pattern B\", \"duration\": 5}','127.0.0.1','Python-urllib/3.13','2026-10-04 08:09:26'),
(11,2,'yara','USER','ACOUSTIC_TEST_TRIGGERED','DETERRENT','SN-201','{\"pattern\": \"Pattern B\", \"duration\": 5}','127.0.0.1','Python-urllib/3.13','2026-10-04 08:56:04'),
(12,2,'yara','USER','ACOUSTIC_TEST_TRIGGERED','DETERRENT','SN-201','{\"pattern\": \"Pattern B\", \"duration\": 5}','127.0.0.1','Python-urllib/3.13','2026-10-04 09:36:57'),
(13,1,'kali','ADMIN','SENSOR_CREATED','SENSOR','10','{\"device_id\": \"SN-101\", \"name\": \"Test Soil pH Verification Probe\"}','127.0.0.1','python-requests/2.32.4','2026-10-04 09:38:32'),
(14,1,'kali','ADMIN','SENSOR_CALIBRATED','SENSOR','10','{\"offset\": 0.75}','127.0.0.1','python-requests/2.32.4','2026-10-04 09:38:32'),
(15,1,'kali','ADMIN','SENSOR_DELETED','SENSOR','10',NULL,'127.0.0.1','python-requests/2.32.4','2026-10-04 09:38:33'),
(16,2,'yara','USER','ACOUSTIC_TEST_TRIGGERED','DETERRENT','SN-201','{\"pattern\": \"Pattern B\", \"duration\": 5}','127.0.0.1','Python-urllib/3.13','2026-10-04 09:40:08'),
(17,1,'kali','ADMIN','SENSOR_CREATED','SENSOR','11','{\"device_id\": \"SN-101\", \"name\": \"Test Soil pH Automated Verification Probe\"}','127.0.0.1','Python-urllib/3.13','2026-10-04 09:40:08'),
(18,1,'kali','ADMIN','SENSOR_DELETED','SENSOR','11',NULL,'127.0.0.1','Python-urllib/3.13','2026-10-04 09:40:08'),
(19,NULL,'system','SYSTEM','PASSWORD_RESET_REQUESTED','USER','1','{\"email\": \"admin@plantiq.com\"}','127.0.0.1','python-requests/2.32.4','2026-10-04 10:13:09'),
(20,2,'yara','USER','ACOUSTIC_TEST_TRIGGERED','DETERRENT','SN-201','{\"pattern\": \"Pattern B\", \"duration\": 5}','127.0.0.1','Python-urllib/3.13','2026-10-04 10:30:53'),
(21,1,'kali','ADMIN','SENSOR_CREATED','SENSOR','12','{\"device_id\": \"SN-101\", \"name\": \"Test Soil pH Automated Verification Probe\"}','127.0.0.1','Python-urllib/3.13','2026-10-04 10:30:53'),
(22,1,'kali','ADMIN','SENSOR_DELETED','SENSOR','12',NULL,'127.0.0.1','Python-urllib/3.13','2026-10-04 10:30:54'),
(23,2,'yara','USER','ACOUSTIC_TEST_TRIGGERED','DETERRENT','SN-201','{\"pattern\": \"Pattern B\", \"duration\": 5}','127.0.0.1','Python-urllib/3.13','2026-10-04 10:34:28'),
(24,1,'kali','ADMIN','SENSOR_CREATED','SENSOR','13','{\"device_id\": \"SN-101\", \"name\": \"Test Soil pH Automated Verification Probe\"}','127.0.0.1','Python-urllib/3.13','2026-10-04 10:34:29'),
(25,1,'kali','ADMIN','SENSOR_DELETED','SENSOR','13',NULL,'127.0.0.1','Python-urllib/3.13','2026-10-04 10:34:29');
/*!40000 ALTER TABLE `audit_logs` ENABLE KEYS */;
UNLOCK TABLES;
commit;

--
-- Table structure for table `crops`
--

DROP TABLE IF EXISTS `crops`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `crops` (
  `crop_id` int(11) NOT NULL AUTO_INCREMENT,
  `crop_name` varchar(100) NOT NULL,
  `scientific_name` varchar(120) DEFAULT NULL,
  `optimal_moisture_min` decimal(5,2) DEFAULT 40.00,
  `optimal_moisture_max` decimal(5,2) DEFAULT 70.00,
  `optimal_temp_min` decimal(5,2) DEFAULT 20.00,
  `optimal_temp_max` decimal(5,2) DEFAULT 30.00,
  `optimal_ph_min` decimal(4,2) DEFAULT 6.00,
  `optimal_ph_max` decimal(4,2) DEFAULT 7.20,
  `target_nitrogen` decimal(6,2) DEFAULT 70.00,
  `target_phosphorus` decimal(6,2) DEFAULT 50.00,
  `target_potassium` decimal(6,2) DEFAULT 80.00,
  `description` text DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`crop_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `crops`
--

LOCK TABLES `crops` WRITE;
/*!40000 ALTER TABLE `crops` DISABLE KEYS */;
set autocommit=0;
INSERT INTO `crops` VALUES
(1,'Tomato','Solanum lycopersicum',45.00,70.00,20.00,29.00,6.00,6.80,72.00,58.00,85.00,'Requires consistent moisture and nitrogen management.','2026-10-04 03:50:52'),
(2,'Cucumber','Cucumis sativus',50.00,75.00,22.00,30.00,6.20,7.00,65.00,50.00,75.00,'Fast-growing vine crop sensitive to powdery mildew.','2026-10-04 03:50:52'),
(3,'Wheat','Triticum aestivum',35.00,60.00,15.00,26.00,6.00,7.50,80.00,45.00,60.00,'Cereal grain prone to bird intrusions during harvest season.','2026-10-04 03:50:52');
/*!40000 ALTER TABLE `crops` ENABLE KEYS */;
UNLOCK TABLES;
commit;

--
-- Table structure for table `devices`
--

DROP TABLE IF EXISTS `devices`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `devices` (
  `device_id` varchar(50) NOT NULL,
  `device_name` varchar(100) NOT NULL,
  `zone_id` int(11) DEFAULT NULL,
  `user_id` int(11) DEFAULT NULL,
  `microcontroller_type` varchar(50) DEFAULT 'Arduino Mega / ESP32',
  `firmware_version` varchar(20) DEFAULT 'v1.2.0',
  `ip_address` varchar(45) DEFAULT NULL,
  `mac_address` varchar(30) DEFAULT NULL,
  `status` enum('ONLINE','WARNING','OFFLINE','MAINTENANCE') NOT NULL DEFAULT 'ONLINE',
  `is_simulated` tinyint(1) NOT NULL DEFAULT 0,
  `battery_level` int(11) NOT NULL DEFAULT 100,
  `solar_charging` tinyint(1) NOT NULL DEFAULT 1,
  `signal_rssi` int(11) NOT NULL DEFAULT -65,
  `last_heartbeat_at` datetime NOT NULL DEFAULT current_timestamp(),
  `installed_at` date NOT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`device_id`),
  KEY `zone_id` (`zone_id`),
  KEY `user_id` (`user_id`),
  KEY `idx_device_status` (`status`),
  KEY `idx_device_simulated` (`is_simulated`),
  CONSTRAINT `devices_ibfk_1` FOREIGN KEY (`zone_id`) REFERENCES `zones` (`zone_id`) ON DELETE SET NULL,
  CONSTRAINT `devices_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `devices`
--

LOCK TABLES `devices` WRITE;
/*!40000 ALTER TABLE `devices` DISABLE KEYS */;
set autocommit=0;
INSERT INTO `devices` VALUES
('DEV-01','Central Hub & Weather Gateway',1,1,'Raspberry Pi 4 / ESP32 Gateway','v2.1.0','192.168.1.10','B8:27:EB:01:A2:33','ONLINE',0,100,1,-52,'2026-10-04 03:50:52','2026-01-15','2026-10-04 03:50:52'),
('SN-101','Zone A North Sensory Node',1,2,'Arduino Mega + MAX485 + ESP8266','v1.4.2','192.168.1.101','5C:CF:7F:10:11:A1','ONLINE',0,96,1,-61,'2026-10-04 03:48:52','2026-02-01','2026-10-04 03:50:52'),
('SN-102','Zone A South Irrigation Probe',2,2,'Arduino Uno + Capacitive Probe','v1.4.2','192.168.1.102','5C:CF:7F:10:11:A2','WARNING',0,78,1,-73,'2026-10-04 03:48:52','2026-02-01','2026-10-04 03:50:52'),
('SN-201','Zone B East Soil & Canopy Node',3,2,'ESP32-WROOM-32 7-in-1 NPK Node','v1.5.0','192.168.1.201','24:0A:C4:20:11:B1','ONLINE',0,88,1,-64,'2026-10-04 03:45:52','2026-02-10','2026-10-04 03:50:52'),
('SN-305','Zone C West Acoustic Sentinel',4,2,'Arduino Mega + DFPlayer + PIR + Cam','v1.3.1','192.168.1.305','5C:CF:7F:30:11:C5','OFFLINE',0,12,0,-89,'2026-10-03 15:50:52','2026-03-05','2026-10-04 03:50:52');
/*!40000 ALTER TABLE `devices` ENABLE KEYS */;
UNLOCK TABLES;
commit;

--
-- Table structure for table `images`
--

DROP TABLE IF EXISTS `images`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `images` (
  `image_id` bigint(20) NOT NULL AUTO_INCREMENT,
  `device_id` varchar(50) DEFAULT NULL,
  `user_id` int(11) DEFAULT NULL,
  `image_url` varchar(255) NOT NULL,
  `original_filename` varchar(150) DEFAULT NULL,
  `file_size_bytes` int(11) DEFAULT NULL,
  `category` enum('PLANT_LEAF','FIELD_PEST','SURVEILLANCE') NOT NULL DEFAULT 'PLANT_LEAF',
  `source_type` enum('CAMERA_AUTO','MANUAL_UPLOAD') NOT NULL DEFAULT 'MANUAL_UPLOAD',
  `timestamp` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`image_id`),
  KEY `device_id` (`device_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `images_ibfk_1` FOREIGN KEY (`device_id`) REFERENCES `devices` (`device_id`) ON DELETE SET NULL,
  CONSTRAINT `images_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `images`
--

LOCK TABLES `images` WRITE;
/*!40000 ALTER TABLE `images` DISABLE KEYS */;
set autocommit=0;
INSERT INTO `images` VALUES
(1,'SN-101',2,'/assets/leaves/early_blight_sample.jpg','leaf_zone_b_row4.jpg',345000,'PLANT_LEAF','MANUAL_UPLOAD','2026-10-04 01:50:52'),
(2,'SN-201',2,'/assets/leaves/healthy_tomato.jpg','leaf_zone_a_row12.jpg',412000,'PLANT_LEAF','MANUAL_UPLOAD','2026-10-02 23:50:52'),
(3,'SN-102',2,'/assets/leaves/powdery_mildew.jpg','leaf_zone_c_row2.jpg',298000,'PLANT_LEAF','MANUAL_UPLOAD','2026-10-02 03:50:52'),
(4,'SN-305',2,'/assets/pests/bird_intruder.jpg','cam01_zonec_capture.jpg',520000,'FIELD_PEST','CAMERA_AUTO','2026-10-04 03:40:52');
/*!40000 ALTER TABLE `images` ENABLE KEYS */;
UNLOCK TABLES;
commit;

--
-- Table structure for table `notifications`
--

DROP TABLE IF EXISTS `notifications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `notifications` (
  `notification_id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `title` varchar(150) NOT NULL,
  `message` text NOT NULL,
  `category` enum('ALERT','DETECTION','SYSTEM','HEALTH') NOT NULL DEFAULT 'ALERT',
  `severity` enum('CRITICAL','WARNING','INFO') NOT NULL DEFAULT 'INFO',
  `is_read` tinyint(1) NOT NULL DEFAULT 0,
  `action_url` varchar(255) DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`notification_id`),
  KEY `idx_notif_user_read` (`user_id`,`is_read`),
  CONSTRAINT `notifications_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notifications`
--

LOCK TABLES `notifications` WRITE;
/*!40000 ALTER TABLE `notifications` DISABLE KEYS */;
set autocommit=0;
INSERT INTO `notifications` VALUES
(1,2,'Bird Detected in Zone C','Acoustic deterrent activated automatically at Cam 01.','DETECTION','CRITICAL',0,'/pest-detection','2026-10-04 03:40:52'),
(2,2,'Low Moisture Alert','Zone A - South moisture is critically low at 28%.','ALERT','WARNING',0,'/soil-monitoring','2026-10-04 03:05:52'),
(3,2,'Daily Diagnostic Finished','Early Blight detected in Zone B. Copper fungicide recommended.','HEALTH','INFO',0,'/plant-health','2026-10-04 01:50:52'),
(4,1,'Sentinel Node Offline','Node SN-305 failed heartbeat verification.','SYSTEM','WARNING',0,'/admin/devices','2026-10-03 15:50:52');
/*!40000 ALTER TABLE `notifications` ENABLE KEYS */;
UNLOCK TABLES;
commit;

--
-- Table structure for table `pest_detections`
--

DROP TABLE IF EXISTS `pest_detections`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `pest_detections` (
  `detection_id` bigint(20) NOT NULL AUTO_INCREMENT,
  `image_id` bigint(20) DEFAULT NULL,
  `device_id` varchar(50) NOT NULL,
  `camera_name` varchar(50) NOT NULL DEFAULT 'Cam 01 - Zone C',
  `pest_type` varchar(80) NOT NULL,
  `confidence` decimal(5,2) NOT NULL,
  `threat_level` enum('LOW','MEDIUM','HIGH','CRITICAL') NOT NULL DEFAULT 'MEDIUM',
  `bounding_box` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`bounding_box`)),
  `acoustic_deterrent_triggered` tinyint(1) NOT NULL DEFAULT 1,
  `sound_pattern` varchar(50) DEFAULT 'Pattern B (Dynamic Frequency Modulation)',
  `duration_seconds` int(11) DEFAULT 15,
  `deterrent_status` enum('ACTIVE','COMPLETED','SILENCED_BY_USER','STANDBY','FAILED') DEFAULT 'COMPLETED',
  `timestamp` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`detection_id`),
  KEY `image_id` (`image_id`),
  KEY `device_id` (`device_id`),
  KEY `idx_pest_threat` (`threat_level`),
  KEY `idx_pest_timestamp` (`timestamp`),
  CONSTRAINT `pest_detections_ibfk_1` FOREIGN KEY (`image_id`) REFERENCES `images` (`image_id`) ON DELETE SET NULL,
  CONSTRAINT `pest_detections_ibfk_2` FOREIGN KEY (`device_id`) REFERENCES `devices` (`device_id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `pest_detections`
--

LOCK TABLES `pest_detections` WRITE;
/*!40000 ALTER TABLE `pest_detections` DISABLE KEYS */;
set autocommit=0;
INSERT INTO `pest_detections` VALUES
(1,4,'SN-305','Cam 01 - Zone C','Bird (Sparrow / Pigeon)',89.00,'HIGH','{\"x\": 340, \"y\": 180, \"width\": 120, \"height\": 160}',1,'Pattern B (Dynamic Frequency Modulation)',15,'ACTIVE','2026-10-04 03:40:52'),
(2,NULL,'SN-305','Cam 01 - Zone C','Bird Flock',92.50,'HIGH','{\"x\": 210, \"y\": 120, \"width\": 300, \"height\": 220}',1,'Pattern C (Multi-tone Alarm)',20,'COMPLETED','2026-10-03 22:50:52'),
(3,NULL,'SN-101','Cam 02 - Zone A','Rodent / Field Mouse',84.00,'MEDIUM','{\"x\": 500, \"y\": 420, \"width\": 80, \"height\": 60}',1,'Pattern A (High-frequency Ultrasonic)',10,'COMPLETED','2026-10-03 03:50:52');
/*!40000 ALTER TABLE `pest_detections` ENABLE KEYS */;
UNLOCK TABLES;
commit;

--
-- Table structure for table `plant_health`
--

DROP TABLE IF EXISTS `plant_health`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `plant_health` (
  `health_id` bigint(20) NOT NULL AUTO_INCREMENT,
  `image_id` bigint(20) DEFAULT NULL,
  `device_id` varchar(50) DEFAULT NULL,
  `user_id` int(11) DEFAULT NULL,
  `plant_type` varchar(100) DEFAULT 'Tomato',
  `disease_name` varchar(120) NOT NULL,
  `scientific_name` varchar(150) DEFAULT NULL,
  `confidence` decimal(5,2) NOT NULL,
  `health_status` enum('HEALTHY','AT_RISK','DISEASED') NOT NULL DEFAULT 'HEALTHY',
  `affected_region` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin DEFAULT NULL CHECK (json_valid(`affected_region`)),
  `recommendation` text DEFAULT NULL,
  `status` enum('PENDING_REVIEW','ACTION_TAKEN','RESOLVED') DEFAULT 'PENDING_REVIEW',
  `timestamp` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`health_id`),
  KEY `image_id` (`image_id`),
  KEY `device_id` (`device_id`),
  KEY `user_id` (`user_id`),
  KEY `idx_health_status` (`health_status`),
  KEY `idx_health_timestamp` (`timestamp`),
  CONSTRAINT `plant_health_ibfk_1` FOREIGN KEY (`image_id`) REFERENCES `images` (`image_id`) ON DELETE SET NULL,
  CONSTRAINT `plant_health_ibfk_2` FOREIGN KEY (`device_id`) REFERENCES `devices` (`device_id`) ON DELETE SET NULL,
  CONSTRAINT `plant_health_ibfk_3` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `plant_health`
--

LOCK TABLES `plant_health` WRITE;
/*!40000 ALTER TABLE `plant_health` DISABLE KEYS */;
set autocommit=0;
INSERT INTO `plant_health` VALUES
(1,1,'SN-101',2,'Tomato','Early Blight','Alternaria solani',94.00,'DISEASED','{\"box\": [45, 60, 180, 140], \"symptom\": \"concentric ring lesions\"}','Apply copper-based fungicide immediately. Remove and destroy affected leaves. Avoid overhead watering to reduce foliage moisture.','ACTION_TAKEN','2026-10-04 01:50:52'),
(2,2,'SN-201',2,'Tomato','Healthy Plant','Solanum lycopersicum (Normal)',98.00,'HEALTHY','{\"symptom\": \"none\", \"chlorophyll_index\": \"optimal\"}','Vegetative growth is optimal. Maintain current drip irrigation schedule.','RESOLVED','2026-10-02 23:50:52'),
(3,3,'SN-102',2,'Cucumber','Powdery Mildew','Podosphaera xanthii',82.00,'AT_RISK','{\"box\": [80, 100, 120, 110], \"symptom\": \"white fungal patches\"}','Increase air circulation. Apply sulfur dust or potassium bicarbonate spray during early morning hours.','PENDING_REVIEW','2026-10-02 03:50:52');
/*!40000 ALTER TABLE `plant_health` ENABLE KEYS */;
UNLOCK TABLES;
commit;

--
-- Table structure for table `sensor_data`
--

DROP TABLE IF EXISTS `sensor_data`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `sensor_data` (
  `record_id` bigint(20) NOT NULL AUTO_INCREMENT,
  `device_id` varchar(50) NOT NULL,
  `moisture_value` decimal(5,2) NOT NULL,
  `temperature` decimal(5,2) NOT NULL,
  `ph_level` decimal(4,2) NOT NULL DEFAULT 6.50,
  `nitrogen` decimal(6,2) NOT NULL,
  `phosphorus` decimal(6,2) NOT NULL,
  `potassium` decimal(6,2) NOT NULL,
  `battery_level` int(11) DEFAULT 100,
  `is_simulated` tinyint(1) NOT NULL DEFAULT 0,
  `timestamp` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`record_id`),
  KEY `idx_sensor_device_time` (`device_id`,`timestamp`),
  KEY `idx_sensor_timestamp` (`timestamp`),
  CONSTRAINT `sensor_data_ibfk_1` FOREIGN KEY (`device_id`) REFERENCES `devices` (`device_id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=27 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `sensor_data`
--

LOCK TABLES `sensor_data` WRITE;
/*!40000 ALTER TABLE `sensor_data` DISABLE KEYS */;
set autocommit=0;
INSERT INTO `sensor_data` VALUES
(1,'SN-101',41.00,22.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 04:50:52'),
(2,'SN-101',41.00,21.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 05:50:52'),
(3,'SN-101',40.00,21.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 06:50:52'),
(4,'SN-101',39.00,20.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 07:50:52'),
(5,'SN-101',39.00,20.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 08:50:52'),
(6,'SN-101',38.00,21.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 09:50:52'),
(7,'SN-101',38.00,23.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 10:50:52'),
(8,'SN-101',39.00,25.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 11:50:52'),
(9,'SN-101',40.00,27.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 12:50:52'),
(10,'SN-101',42.00,28.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 13:50:52'),
(11,'SN-101',44.00,29.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 14:50:52'),
(12,'SN-101',45.00,30.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 15:50:52'),
(13,'SN-101',47.00,31.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 16:50:52'),
(14,'SN-101',48.00,31.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 17:50:52'),
(15,'SN-101',50.00,30.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 18:50:52'),
(16,'SN-101',49.00,29.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 19:50:52'),
(17,'SN-101',47.00,28.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 20:50:52'),
(18,'SN-101',46.00,27.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 21:50:52'),
(19,'SN-101',45.00,26.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 22:50:52'),
(20,'SN-101',45.00,25.00,6.50,72.00,58.00,85.00,96,0,'2026-10-03 23:50:52'),
(21,'SN-101',44.00,24.00,6.50,72.00,58.00,85.00,96,0,'2026-10-04 00:50:52'),
(22,'SN-101',43.00,23.00,6.50,72.00,58.00,85.00,96,0,'2026-10-04 01:50:52'),
(23,'SN-101',44.00,23.00,6.50,72.00,58.00,85.00,96,0,'2026-10-04 02:50:52'),
(24,'SN-101',45.00,28.00,6.50,72.00,58.00,85.00,96,0,'2026-10-04 03:50:52'),
(25,'SN-102',28.00,29.10,6.40,60.00,45.00,70.00,78,0,'2026-10-04 03:48:52'),
(26,'SN-201',48.00,27.20,6.80,80.00,64.00,90.00,88,0,'2026-10-04 03:45:52');
/*!40000 ALTER TABLE `sensor_data` ENABLE KEYS */;
UNLOCK TABLES;
commit;

--
-- Table structure for table `sensors`
--

DROP TABLE IF EXISTS `sensors`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `sensors` (
  `sensor_id` int(11) NOT NULL AUTO_INCREMENT,
  `device_id` varchar(50) NOT NULL,
  `sensor_type` enum('SOIL_MOISTURE','SOIL_NPK','SOIL_PH','TEMPERATURE_DHT22','PIR_MOTION','CAMERA_HD','SPEAKER_ACOUSTIC') NOT NULL,
  `sensor_name` varchar(100) NOT NULL,
  `pin_assignment` varchar(30) DEFAULT NULL,
  `calibration_offset` decimal(6,2) DEFAULT 0.00,
  `warning_threshold_min` decimal(6,2) DEFAULT NULL,
  `warning_threshold_max` decimal(6,2) DEFAULT NULL,
  `status` enum('OPERATIONAL','CALIBRATING','FAULTY','DISCONNECTED') NOT NULL DEFAULT 'OPERATIONAL',
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`sensor_id`),
  KEY `device_id` (`device_id`),
  KEY `idx_sensor_type` (`sensor_type`),
  CONSTRAINT `sensors_ibfk_1` FOREIGN KEY (`device_id`) REFERENCES `devices` (`device_id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=14 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `sensors`
--

LOCK TABLES `sensors` WRITE;
/*!40000 ALTER TABLE `sensors` DISABLE KEYS */;
set autocommit=0;
INSERT INTO `sensors` VALUES
(1,'SN-101','SOIL_MOISTURE','Capacitive Moisture Sensor A1','A0',0.00,30.00,80.00,'OPERATIONAL','2026-10-04 03:50:52'),
(2,'SN-101','SOIL_NPK','RS485 Modbus NPK Probe A1','D2/D3/D4',0.00,40.00,120.00,'OPERATIONAL','2026-10-04 03:50:52'),
(3,'SN-101','SOIL_PH','Analog Glass Electrode pH Sensor','A1',-0.10,5.50,7.50,'OPERATIONAL','2026-10-04 03:50:52'),
(4,'SN-101','TEMPERATURE_DHT22','Digital Soil & Canopy Temp/Humidity','D5',0.00,15.00,35.00,'OPERATIONAL','2026-10-04 03:50:52'),
(5,'SN-102','SOIL_MOISTURE','Capacitive Moisture Sensor A2','A0',0.00,30.00,80.00,'OPERATIONAL','2026-10-04 03:50:52'),
(6,'SN-201','SOIL_NPK','RS485 NPK 7-in-1 Sensor B1','Serial2',0.00,30.00,110.00,'OPERATIONAL','2026-10-04 03:50:52'),
(7,'SN-201','SOIL_MOISTURE','Precision Frequency Probe B1','A0',0.00,30.00,80.00,'OPERATIONAL','2026-10-04 03:50:52'),
(8,'SN-305','CAMERA_HD','HD 1080p Optical Field Surveillance Cam','USB/CSI',0.00,0.00,100.00,'FAULTY','2026-10-04 03:50:52'),
(9,'SN-305','SPEAKER_ACOUSTIC','High-Output Acoustic Repeller Horn','D9/PWM',0.00,0.00,100.00,'DISCONNECTED','2026-10-04 03:50:52');
/*!40000 ALTER TABLE `sensors` ENABLE KEYS */;
UNLOCK TABLES;
commit;

--
-- Table structure for table `system_settings`
--

DROP TABLE IF EXISTS `system_settings`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `system_settings` (
  `setting_key` varchar(50) NOT NULL,
  `setting_value` text NOT NULL,
  `setting_group` varchar(50) NOT NULL DEFAULT 'GENERAL',
  `description` varchar(255) DEFAULT NULL,
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`setting_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `system_settings`
--

LOCK TABLES `system_settings` WRITE;
/*!40000 ALTER TABLE `system_settings` DISABLE KEYS */;
set autocommit=0;
INSERT INTO `system_settings` VALUES
('acoustic_auto_trigger','1','AI_ACOUSTIC','Automatically trigger acoustic deterrent horn upon high threat pest detection','2026-10-04 03:50:53'),
('acoustic_sensitivity','MEDIUM','AI_ACOUSTIC','Pest detection sensitivity threshold (LOW, MEDIUM, HIGH)','2026-10-04 03:50:53'),
('acoustic_smart_pattern','1','AI_ACOUSTIC','Vary audio frequencies dynamically to prevent pest habituation','2026-10-04 03:50:53'),
('default_language','en','GENERAL','System default language (en, ar)','2026-10-04 03:50:53'),
('demo_mode_enabled','0','HARDWARE','Master switch: 0 = Real Hardware, 1 = Simulated Demo Telemetry','2026-10-04 03:50:53'),
('moisture_alert_threshold','30.0','THRESHOLDS','Soil moisture percentage triggering automatic irrigation alerts','2026-10-04 03:50:53'),
('platform_name','PLANTIQ Smart Agriculture System','GENERAL','Enterprise branding name','2026-10-04 03:50:53'),
('sensor_poll_interval_seconds','30','HARDWARE','Polling frequency in seconds for connected field sensors','2026-10-04 03:50:53'),
('temperature_alert_threshold','32.0','THRESHOLDS','Temperature Celsius triggering crop heat stress warnings','2026-10-04 03:50:53');
/*!40000 ALTER TABLE `system_settings` ENABLE KEYS */;
UNLOCK TABLES;
commit;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `user_id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `name` varchar(100) NOT NULL,
  `email` varchar(120) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `role` enum('ADMIN','USER') NOT NULL DEFAULT 'USER',
  `phone` varchar(30) DEFAULT NULL,
  `status` enum('ACTIVE','SUSPENDED','PENDING') NOT NULL DEFAULT 'ACTIVE',
  `preferred_language` varchar(5) NOT NULL DEFAULT 'en',
  `preferred_theme` varchar(10) NOT NULL DEFAULT 'dark',
  `avatar_url` varchar(255) DEFAULT NULL,
  `last_login_at` datetime DEFAULT NULL,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  `updated_at` datetime NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  `is_verified` tinyint(1) NOT NULL DEFAULT 1,
  `verification_code` varchar(10) DEFAULT NULL,
  `verification_expires_at` datetime DEFAULT NULL,
  `reset_code` varchar(10) DEFAULT NULL,
  `reset_expires_at` datetime DEFAULT NULL,
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `email` (`email`),
  KEY `idx_user_role` (`role`),
  KEY `idx_user_status` (`status`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
set autocommit=0;
INSERT INTO `users` VALUES
(1,'kali','Administrator','admin@plantiq.com','scrypt:32768:8:1$vllfvUpbYXZqw8wb$e9615b2f12d2deb639495a66144ca2eb73224bff8e5d4b5292269dc81f2bc65a0b55ff36d4af5ca3c5411cc03360243e5ceda25c8bc5b40352869c2b4d623410','ADMIN','+966 50 123 4567','ACTIVE','en','dark','/assets/avatars/admin.png','2026-10-04 10:34:27','2026-10-04 03:50:52','2026-10-04 10:34:27',1,NULL,NULL,'570071','2026-10-04 10:28:08'),
(2,'yara','Yara Ghazi','farmer@plantiq.com','scrypt:32768:8:1$hwk7ndEYdJAlHKPQ$9285364e89fa013a4c10cfed766c448be6d57236d0b579738f810c05985630bffc4449201533ce69d1829874afd4cd9681ef73b06dcca362115a7f614d572297','USER','+966 55 987 6543','ACTIVE','en','dark','/assets/avatars/yara.png','2026-10-04 10:34:28','2026-10-04 03:50:52','2026-10-04 10:34:28',1,NULL,NULL,NULL,NULL);
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
commit;

--
-- Table structure for table `zones`
--

DROP TABLE IF EXISTS `zones`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `zones` (
  `zone_id` int(11) NOT NULL AUTO_INCREMENT,
  `zone_name` varchar(100) NOT NULL,
  `zone_code` varchar(30) NOT NULL,
  `description` varchar(255) DEFAULT NULL,
  `area_hectares` decimal(6,2) DEFAULT 1.50,
  `crop_type` varchar(100) DEFAULT 'Tomatoes',
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`zone_id`),
  UNIQUE KEY `zone_name` (`zone_name`),
  UNIQUE KEY `zone_code` (`zone_code`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `zones`
--

LOCK TABLES `zones` WRITE;
/*!40000 ALTER TABLE `zones` DISABLE KEYS */;
set autocommit=0;
INSERT INTO `zones` VALUES
(1,'Zone A - North','ZONE-A-N','North boundary field with tomato crops',2.00,'Tomato','2026-10-04 03:50:52'),
(2,'Zone A - South','ZONE-A-S','South slope field with drip irrigation',1.80,'Tomato','2026-10-04 03:50:52'),
(3,'Zone B - East','ZONE-B-E','East sector with cucumber and pepper plots',2.50,'Cucumber','2026-10-04 03:50:52'),
(4,'Zone C - West','ZONE-C-W','West perimeter border vulnerable to avian pests',3.00,'Wheat','2026-10-04 03:50:52');
/*!40000 ALTER TABLE `zones` ENABLE KEYS */;
UNLOCK TABLES;
commit;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*M!100616 SET NOTE_VERBOSITY=@OLD_NOTE_VERBOSITY */;

-- Dump completed on 2026-10-04 10:52:35
