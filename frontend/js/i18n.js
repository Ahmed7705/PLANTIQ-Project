/**
 * PLANTIQ Bilingual Localization Engine
 * Complete English (LTR) and Arabic (RTL) dictionary covering all 22 screens.
 */

const I18N = {
  currentLang: localStorage.getItem('plantiq_lang') || 'en',

  translations: {
    en: {
      brand: 'PlantIQ',
      tagline: 'Next-Generation AI System for Intelligent Agriculture',
      university: 'Jazan University',
      college: 'College of Engineering & Computer Sciences',
      supervisor: 'Supervisor: Dr. Ala Ibrahim Alsuri',
      
      // Header & Global
      search_placeholder: 'Search sensors, alerts, or plants...',
      notifications: 'Notifications',
      mark_all_read: 'Mark all as read',
      no_notifications: 'No new notifications',
      demo_mode_badge: 'LIVE FIELD SYSTEM',
      simulated_data: 'FIELD TELEMETRY',
      live_hardware: 'LIVE DEVICE',
      nav_iot_guide: 'Device API Guide',
      nav_pair_device: 'Pair Device',
      online: 'Online',
      offline: 'Offline',
      warning: 'Warning',
      critical: 'Critical',
      info: 'Info',
      optimal: 'Optimal',
      slightly_high: 'Slightly High',
      status: 'Status',
      actions: 'Actions',
      save: 'Save Changes',
      cancel: 'Cancel',
      delete: 'Delete',
      confirm_delete: 'Confirm Deletion',
      delete_warning: 'This action cannot be undone. Are you sure you want to proceed?',
      loading: 'Loading data...',
      btn_loading: 'Loading...',
      preloader_sub: 'Smart Agriculture & Crop Intelligence System',
      no_data: 'No data available',
      error_loading: 'Failed to load data',
      success: 'Success',
      profile: 'Profile',
      account_settings: 'Account Settings',
      security: 'Security',
      logout: 'Sign Out',
      logged_in_as: 'Signed in as',

      // Navigation
      nav_main: 'MAIN',
      nav_system: 'SYSTEM',
      nav_admin: 'ADMINISTRATION',
      nav_iot: 'IOT & HARDWARE',
      nav_plant_protection: 'PLANT PROTECTION',
      nav_dashboard: 'Dashboard',
      nav_soil: 'Soil Monitoring',
      nav_plant_health: 'Plant Health',
      nav_pest: 'Pest Detection',
      nav_devices: 'Device Management',
      nav_alerts: 'Alerts',
      nav_history: 'History & Trends',
      nav_reports: 'Reports',
      nav_about: 'About & Prototype',
      about_title: 'About PlantIQ & Physical Prototype',
      about_subtitle: 'From cyber-physical system design to empirical field validation and IoT calibration across Jazan',
      proto_badge_j1: 'Field Verification Milestone',
      proto_badge_j2: 'Jazan University',
      proto_heading_jada: 'Field Demonstration & Verification',
      proto_desc_jada: 'The PlantIQ team demonstrated the smart agriculture robot and IoT measurement station, presenting early crop disease detection, real-time soil telemetry, and automated pest deterrents to empower regional farmers in Jazan.',
      proto_heading_hardware: 'Physical IoT Hardware Architecture',
      proto_desc_hardware: 'Dual-perspective view of the engineered hardware node. Built with an Arduino processing core, Keyestudio leaf pathology camera, circular telemetry HUD display, PIR motion detection sensor, and acoustic pest deterrent buzzer.',
      proto_heading_soil: 'Empirical Soil Moisture Calibration',
      proto_desc_soil: 'Bench-testing and calibration using multi-compartment soil samples (dry vs. moisture-rich). The dual-prong sensor provides instant feedback to the on-board display and relays telemetry to the cloud platform.',
      proto_spec_mcu_title: 'Arduino Processing Core',
      proto_spec_mcu_desc: 'Low-power microcontroller handling sensor polling, signal filtering, threshold comparison, and edge alert actuation.',
      proto_spec_cam_title: 'Optical Foliar Camera',
      proto_spec_cam_desc: 'Keyestudio camera module capturing high-resolution leaf imagery for Deep Learning CNN pathology classification.',
      proto_spec_soil_title: 'Dual-Prong Soil Probe',
      proto_spec_soil_desc: 'Resistive/capacitive soil moisture sensing prongs calibrated for quick response across diverse soil densities.',
      proto_spec_pir_title: 'PIR Motion Sentinel',
      proto_spec_pir_desc: 'Passive Infrared sensor detecting unwanted wildlife and nocturnal pests entering the crop perimeter.',
      proto_spec_buzzer_title: 'Acoustic Deterrent Buzzer',
      proto_spec_buzzer_desc: 'Multi-frequency audio transducer emitting safe targeted acoustic signals to discourage pests without chemicals.',
      proto_spec_display_title: 'Circular Field Display',
      proto_spec_display_desc: 'On-device circular LCD screen displaying instant status, moisture percentage, and connection health directly to farmers in the field.',
      proto_academic_title: 'Academic & Institutional Collaboration',
      proto_academic_uni: 'Jazan University – College of Computer Science & Information Technology',
      proto_academic_super: 'Project Supervision: Dr. Ala Ibrahim Alsuri',
      proto_academic_team: 'Graduation Project Team 2486',
      nav_settings: 'Settings',
      nav_profile: 'User Profile',
      nav_ai_chat: 'AI Agronomist',

      // Email Verification & Password Reset
      verify_email_title: 'Verify Your Email Address',
      verify_email_sub: 'We sent a 6-digit confirmation code to your email. Enter it below to activate your account.',
      otp_label: '6-Digit Verification Code',
      verify_btn: 'Verify & Activate',
      resend_otp_btn: 'Resend Verification Code',
      forgot_password_title: 'Forgot Password',
      forgot_password_sub: 'Enter your registered email address and we will send you a 6-digit reset code.',
      send_code_btn: 'Send Reset Code',
      reset_password_title: 'Reset Account Password',
      reset_password_sub: 'Enter the 6-digit code received via email and choose your new password.',
      new_password_label: 'New Password',
      confirm_new_password_label: 'Confirm New Password',
      update_password_btn: 'Reset Password',
      back_to_login: 'Back to Sign In',

      // AI Agronomist & Prescriptions
      ai_agronomist_title: 'PlantIQ AI Agronomist',
      ai_agronomist_badge: 'AI',
      ai_agronomist_sub: 'Smart agricultural guidance grounded in field soil telemetry.',
      ai_chat_placeholder: 'Ask about soil deficiencies, suitable crops, plant diseases, or bird deterrence...',
      ai_send_btn: 'Send Query',
      ai_quick_prompt_1: 'Crops for this soil?',
      ai_quick_prompt_2: 'Tomato NPK ratio?',
      ai_quick_prompt_3: 'Treat early blight?',
      ai_quick_prompt_4: 'How bird deterrent works?',
      ai_soil_prescription: 'Soil Nutrient & Crop Suitability Report',
      ai_generate_prescription: 'Analyze Soil & Crops',
      ai_prescription_sub: 'Evaluate soil nutrient deficiencies and suitable vs. unsuitable crops.',
      
      // Admin Navigation
      nav_admin_dashboard: 'Admin Overview',
      nav_admin_users: 'User Management',
      nav_admin_devices: 'Device Registry',
      nav_admin_sensors: 'Sensor Calibration',
      nav_admin_plants: 'Crops & Zones',
      nav_admin_detections: 'AI Detections',
      nav_admin_alerts: 'Alerts Center',
      nav_admin_reports: 'Platform Reports',
      nav_admin_logs: 'Audit Logs',
      nav_admin_settings: 'System Settings',

      // Screen 1: Landing
      landing_badge: 'Next-Generation Agricultural AI Platform',
      landing_title: 'Smarter Farming & Higher Yields with',
      landing_desc: 'Transform your farm with real-time IoT soil telemetry, autonomous drone analytics, and AI disease diagnostics in one unified system.',
      landing_cta_dash: 'Open Dashboard',
      landing_cta_learn: 'Explore Platform',
      stat_accuracy: 'AI Detection Accuracy',
      stat_monitoring: 'Real-time Telemetry',
      stat_diseases: 'Diseases & Pests Tracked',
      features_heading: 'Intelligent Features',
      features_sub: 'A unified platform combining AI, IoT, and Computer Vision for comprehensive farm management',
      feat_soil_title: 'Soil Probe & Crop Matching',
      feat_soil_desc: 'Inserted probe analyzes soil deficiencies and displays suitable vs. unsuitable fruits & crops directly on the device screen.',
      feat_disease_title: 'AI Plant Camera Diagnosis',
      feat_disease_desc: 'Captures plant photos to detect drought or disease and provides clear, actionable care steps.',
      feat_pest_title: 'Targeted Ultrasonic Deterrence',
      feat_pest_desc: 'Emits species-specific ultrasonic & predator frequencies inaudible to humans to repel birds and pests safely.',
      feat_dash_title: 'Smart Dashboard',
      feat_dash_desc: 'Real-time dashboard for sensor feeds, alerts, and farm analytics.',
      how_heading: 'How PlantIQ Works',
      how_sub: 'Three integrated layers powering smart autonomous agriculture',
      step1_title: '1. Data Collection',
      step1_desc: 'IoT sensors and cameras collect soil metrics and field imagery.',
      step2_title: '2. AI Processing',
      step2_desc: 'Deep learning models analyze soil health, diseases, and pests.',
      step3_title: '3. Smart Response',
      step3_desc: 'Instant alerts, acoustic deterrents, and agronomist guidance.',
      ready_heading: 'Ready to Transform Your Farm?',
      ready_sub: 'Join the future of agriculture with PlantIQ. Get started today and experience intelligent crop management.',
      get_started: 'Get Started',

      // Screen 2: Login
      welcome_back: 'Welcome Back',
      login_sub: 'Sign in to access your smart farm dashboard',
      email_or_user: 'Email or Username',
      password: 'Password',
      remember_me: 'Remember me',
      forgot_password: 'Forgot password?',
      sign_in: 'Sign In',
      no_account: "Don't have an account?",
      sign_up: 'Sign Up',
      smart_agri_starts: 'Smart Agriculture Starts Here',
      smart_agri_sub: 'Monitor, detect, and protect your crops with AI-powered intelligence.',

      // Screen 3: Register
      create_account: 'Create Account',
      register_sub: 'Join PlantIQ and start monitoring your farm',
      first_name: 'First Name',
      last_name: 'Last Name',
      full_name: 'Full Name',
      username: 'Username',
      email_address: 'Email Address',
      select_role: 'Select Role',
      role_farmer: 'Farmer / Field Operator',
      role_manager: 'Farm Manager',
      role_agronomist: 'Agronomist Specialist',
      role_admin: 'System Administrator',
      confirm_password: 'Confirm Password',
      terms_agree: 'I agree to the Terms of Service & Privacy Policy',
      have_account: 'Already have an account?',

      // Screen 4: Dashboard
      dash_overview: 'Dashboard overview',
      welcome_user: 'Welcome Back',
      dash_sub: 'Here is the current status of your farm today.',
      export_report: 'Export Report',
      avg_soil_moisture: 'Avg. Soil Moisture',
      curr_temp: 'Current Temperature',
      crop_health_index: 'Crop Health Index',
      active_alerts: 'Active Alerts',
      soil_moisture_history: 'Soil Moisture History (Last 24h)',
      crop_health_distribution: 'Crop Health Distribution',
      healthy: 'Healthy',
      at_risk: 'At Risk',
      diseased: 'Diseased',
      recent_alerts: 'Recent System Alerts',
      view_all: 'View All',

      // Screen 5: Soil Monitoring & Crop Suitability
      soil_title: 'Soil Probe & Crop Suitability',
      soil_sub: 'Live NPK nutrient deficiency analysis and suitable crop matching on device & cloud.',
      all_zones: 'All Zones',
      refresh: 'Refresh',
      start_irrigation: 'Crop Suitability Scan',
      irrigation_control: 'Soil Probe & Crop Suitability Analyzer',
      irrigation_sub: 'Analyze inserted probe readings to identify soil type, deficiencies, and suitable vs. unsuitable crops',
      irrigation_mode: 'Soil Analysis Mode',
      drip_irrigation: 'Full NPK + pH + Salinity Profile',
      sprinkler_irrigation: 'Fruit & Orchard Suitability',
      mist_irrigation: 'Aromatic & Field Crops',
      irrigation_duration: 'Target Soil Depth',
      est_water_consumption: 'Soil Type Verdict',
      start_cycle_now: 'Analyze Soil Suitability',
      soil_diagnostic_title: 'Soil Agronomic Evaluation',
      soil_score: 'NPK Agronomic Score',
      apply_recommended_irrigation: 'Check Suitable Crops',
      moisture_level: 'Moisture Level',
      temperature: 'Temperature',
      ph_level: 'pH Level',
      npk_levels: 'NPK Nutrient Levels',
      latest_scan: 'Latest Scan',
      nitrogen: 'Nitrogen (N)',
      phosphorus: 'Phosphorus (P)',
      potassium: 'Potassium (K)',
      run_deep_analysis: 'Run Deep Analysis',
      temp_trends: 'Temperature Trends',
      active_sensor_nodes: 'Active Sensor Nodes',
      node_id: 'NODE ID',
      location: 'LOCATION',
      moisture: 'MOISTURE',
      temp: 'TEMP',
      last_update: 'LAST UPDATE',

      // Screen 6: Plant Health / Disease Detection
      disease_title: 'Disease Detection',
      disease_sub: 'AI-powered plant health analysis and early disease identification.',
      trigger_field_scan: 'Trigger Field Scan',
      manual_analysis: 'Manual Image Analysis',
      manual_sub: 'Upload a close-up image of a plant leaf to run an instant AI diagnosis.',
      drag_drop: 'Drag & Drop Leaf Image Here',
      click_browse: 'or click to browse from your device',
      supports_formats: 'Supports JPG, PNG, WEBP (Max 5MB)',
      analyze_image: 'Analyze Image',
      disease_detected: 'Disease Detected',
      confidence: 'Confidence',
      recommended_action: 'Recommended Action',
      view_details: 'View Details',
      recent_detections_history: 'Recent Detections History',
      search_diseases: 'Search diseases...',
      image: 'IMAGE',
      disease_status: 'DISEASE / STATUS',
      date_time: 'DATE & TIME',
      review: 'Review',

      // Screen 7: Pest Detection
      pest_title: 'Pest & Animal Detection',
      pest_sub: 'Live camera feeds and automated acoustic deterrent system.',
      system_status: 'System Status',
      active_monitoring: 'Active Monitoring',
      acoustic_deterrent: 'Acoustic Deterrent',
      acoustic_control_title: 'Acoustic Pest Deterrent Controller',
      acoustic_sub: 'Select bio-acoustic or ultrasonic pulse frequencies to deter wildlife and birds',
      frequency_pattern: 'Frequency Pattern',
      broadcast_sound_now: 'Broadcast Acoustic Pulse',
      stop_sound: 'Stop Sound',
      test_sound: 'Test Sound',
      standby: 'Standby',
      currently_active: 'Currently Active',
      deterrent_settings: 'Deterrent Settings',
      auto_trigger: 'Auto-Trigger',
      auto_trigger_sub: 'Activate sound automatically upon detection',
      smart_pattern: 'AI Smart Pattern',
      smart_pattern_sub: 'Vary frequencies to prevent animal habituation',
      sensitivity_level: 'Sensitivity Level',
      low: 'Low',
      medium: 'Medium',
      high: 'High',
      activity_heatmap: 'Activity Heatmap (Weekly)',

      // Screen 8: Devices
      device_title: 'Device & Sensor Management',
      device_sub: 'Real-time telemetry and hardware node connectivity monitoring.',
      add_device: 'Register Device',
      battery: 'Battery',
      firmware: 'Firmware',
      sensors_count: 'Sensors Attached',
      ping_test: 'Ping Test',
      pinging: 'Pinging...',
      hardware_node: 'Hardware Node',
      device_management_title: 'Field IoT & Sensory Node Management',
      device_management_sub: 'Monitor hardware telemetry, inspect online connectivity, add new IoT devices, and manage field zones.',
      add_device_btn: '+ Add New Device',
      edit_device_btn: 'Edit',
      delete_device_btn: 'Delete',
      view_telemetry_btn: 'Sensors & Readings',
      register_node_modal_title: 'Register New IoT Hardware Node',
      edit_node_modal_title: 'Edit Hardware Node Settings',
      device_id_field: 'Device Node ID',
      device_name_field: 'Device Name',
      device_zone_field: 'Target Agricultural Zone',
      device_mcu_field: 'Microcontroller Architecture',
      device_fw_field: 'Firmware Version',
      device_battery_field: 'Battery Charge (%)',
      device_mode_field: 'Operational Data Mode',
      device_live_option: 'Physical Live Hardware',
      device_sim_option: 'Secondary Field Calibration Node',
      save_changes_btn: 'Save Changes',
      cancel_btn: 'Cancel',
      delete_device_confirm_title: 'Delete Hardware Node?',
      delete_device_confirm_msg: 'Are you sure you want to remove this node? All associated sensory streams will be disconnected.',
      node_registered_success: 'New hardware node successfully registered and connected to field telemetry.',
      node_updated_success: 'Hardware node settings updated successfully.',
      node_deleted_success: 'Hardware node removed successfully.',
      sensors_modal_title: 'Connected Sensors & Live Readings',
      sensor_type_label: 'Sensor Type',
      sensor_pin_label: 'Pin / Interface',
      sensor_range_label: 'Safe Threshold Range',
      sensor_status_label: 'Status',
      current_value_label: 'Current Live Value',
      diagnostics_modal_title: 'Field Node Network & Hardware Diagnostics',
      diagnostics_running_step: 'Dispatching ICMP & MQTT handshake packet to field microcontroller...',
      latency_label: 'Round-Trip Latency',
      signal_rssi_label: 'Signal Strength (RSSI)',
      packet_loss_label: 'Packet Loss',
      ip_address_label: 'IP / Network Address',
      mcu_architecture_label: 'Hardware Core',
      diagnostics_retest_btn: 'Ping Again',
      diagnostics_view_sensors: 'Inspect Sensors',
      signal_excellent: 'Excellent Signal',
      signal_good: 'Good Signal',
      signal_weak: 'Weak Signal',
      signal_none: 'No Signal',

      // Screen 9: Alerts
      alerts_title: 'Alerts Center',
      alerts_sub: 'Real-time agricultural notifications and critical system events.',
      filter_all: 'All Severities',
      filter_critical: 'Critical',
      filter_warning: 'Warning',
      filter_info: 'Information',
      mark_resolved: 'Resolve',
      resolved: 'Resolved',

      // Screen 10: History
      history_title: 'Historical Sensor & Event Logs',
      history_sub: 'Query and analyze past environmental metrics and system events.',
      filter_category: 'Category',
      cat_all: 'All Categories',
      cat_sensors: 'Sensor Readings',
      cat_detections: 'Pest Detections',
      cat_diseases: 'Plant Health Scans',
      cat_alerts: 'System Alerts',
      tf_all: 'All Timeframes',
      tf_today: 'Last 24 Hours',
      tf_7d: 'Last 7 Days',
      tf_30d: 'Last 30 Days',
      search_events_placeholder: 'Search history events...',
      export_history_csv: 'Export History CSV',
      event_details_modal: 'Event Diagnostic Details',
      quick_actions: 'Quick Operations',
      admin_shortcuts: 'Administrator Shortcuts',
      stat_total_events: 'Total Events Logged',
      stat_sensor_events: 'Sensor Data Points',
      stat_health_scans: 'Plant Health Scans',
      stat_pest_events: 'Pest Detections',

      // Screen 11: Reports
      reports_title: 'Agronomic Reports & Intelligence',
      reports_sub: 'Export production analytics based on real field measurements.',
      select_period: 'Report Timeframe',
      period_day: 'Last 24 Hours',
      period_week: 'Last 7 Days',
      period_month: 'Last 30 Days',
      generate_report: 'Generate Report',
      print_pdf: 'Print / Save PDF',
      export_csv: 'Export CSV',
      print_preview_academic: 'Print Report',
      official_report_heading: 'PlantIQ Soil & Crop Report',
      academic_meta_supervisor: 'Supervisor: Prof. Dr. Alaa Ibrahim Elsouri',
      academic_meta_dept: 'College of Computer Science & Information Technology • Jazan University',
      filter_zone_label: 'Filter by Zone',
      summary_soil: 'Soil & Climate Summary',
      summary_diseases: 'Foliar Diseases Diagnosed',
      summary_pests: 'Intrusion & Deterrent Events',
      recommendations_heading: 'Agronomic Recommendations',
      view_all_alerts: 'View All Alerts',
      delete_alert: 'Delete Alert',
      alert_details_title: 'Alert Diagnostic Card',

      // Screen 12: Profile & Settings
      profile_title: 'User Profile & Preferences',
      profile_sub: 'Manage your credentials, notification channels, and language.',
      language_pref: 'Interface Language',
      theme_pref: 'Visual Theme',
      dark_theme: 'Dark Carbon',
      light_theme: 'Clean Light',
      change_password: 'Change Password',
      current_password: 'Current Password',
      new_password: 'New Password',
      update_password: 'Update Password',
      username_locked_hint: 'Permanent account username (Read-only)',
      email_locked_hint: 'Verified account email (Read-only)',
      phone_placeholder: '+966 5X XXX XXXX (Optional)',
      profile_updated: 'Profile updated successfully.',

      // Screen 13-22: Admin Screens
      admin_dash_title: 'Administrator Control Center',
      admin_dash_sub: 'Global farm telemetry, node health, and audit oversight.',
      stat_total_users: 'Total Users',
      stat_active_users: 'Active Users',
      stat_total_devices: 'Total Devices',
      stat_online_devices: 'Online Devices',
      stat_offline_devices: 'Offline Devices',
      stat_total_sensors: 'Calibrated Sensors',
      stat_active_alerts: 'Open Alerts',
      stat_audit_events: 'Audit Trail Events',
      recent_audit_trail: 'Recent Administrative Audit Trail',
      user_management: 'User Management (RBAC)',
      add_user: '+ Add User',
      search_users: 'Search users...',
      user_role: 'Role',
      user_status: 'Account Status',
      device_registry: 'Hardware Device Registry',
      add_device_btn: '+ Add Node',
      sensor_calibration: 'Sensor Calibration & Thresholds',
      sensor_name: 'Sensor Name',
      sensor_type: 'Sensor Type',
      calib_offset: 'Offset',
      threshold_min: 'Min Threshold',
      threshold_max: 'Max Threshold',
      crops_management: 'Crops & Agricultural Zones',
      add_crop: '+ Add Crop Profile',
      crop_name: 'Crop Name',
      scientific_name: 'Scientific Name',
      optimal_moisture: 'Optimal Moisture (%)',
      optimal_temp: 'Optimal Temp (°C)',
      audit_logs_title: 'Tamper-Evident Audit Trail',
      system_settings_title: 'System Runtime Settings',
      master_demo_mode: 'Continuous Field Sync',
      demo_mode_desc: 'Keep live sensor synchronization active across all connected field nodes.',
      save_settings: 'Save Platform Configuration',

      // Extended Localization & Alert System
      air_humidity: 'Air Humidity',
      soil_ec: 'Soil EC (Salinity)',
      salinity: 'Salinity (EC)',
      mark_all_resolved: 'Mark All Resolved',
      resolved_status: 'Resolved',
      resolved: 'Resolved',
      active: 'Active',
      source: 'Source',
      system: 'System',
      no_active_alerts: 'No active alerts in the field',
      sensors_suffix: 'Sensors',
      type: 'Type',
      summary_event: 'Summary Event',
      timestamp: 'Timestamp',
      avg_moisture: 'Avg Moisture',
      avg_temp: 'Avg Temp',
      soil_ph: 'Soil pH',
      nitrogen_n: 'Nitrogen (N)',
      phosphorus_p: 'Phosphorus (P)',
      potassium_k: 'Potassium (K)',
      period: 'Period',
      generated_label: 'Generated',
      agronomic_report_title: 'PlantIQ Field Report',
      high_activity_time: 'High Activity: 06:00 - 08:00 AM',
      currently_active_pattern_b: 'Currently Active (Pattern B)',
      account_details: 'Account Details',
      phone: 'Phone',
      user_name: 'User / Name',
      email: 'Email',
      role: 'Role',
      created: 'Created',
      node_id: 'Node ID',
      name_mcu: 'Name / MCU',
      zone: 'Zone',
      battery: 'Battery',
      data_mode: 'Data Mode',
      sensor: 'Sensor',
      device: 'Device',
      pin: 'Pin',
      offset: 'Offset',
      min_thresh: 'Min Thresh',
      max_thresh: 'Max Thresh',
      crop: 'Crop',
      scientific_name: 'Scientific Name',
      opt_moisture: 'Opt. Moisture',
      opt_temp: 'Opt. Temp',
      target_npk: 'Target NPK',
      log_id: 'Log ID',
      actor: 'Actor',
      action: 'Action',
      entity: 'Entity',
      target_id: 'Target ID',
      ip_address: 'IP Address',
      unassigned: 'Unassigned',
      calibrated: 'Calibrated',
      view_full_audit: 'View Full Audit Log',
      add_sensor: 'Add Sensor',
      search_diseases: 'Search diseases...',
      view_details: 'View Details',
      recent_detections_history: 'Recent Detections History',
      trigger_field_scan: 'Trigger Field Scan',
      manual_analysis: 'Manual Image Upload & Spectral Analysis',
      disease_title: 'Plant Health & Disease Diagnostics',
      disease_sub: 'Real-time computer vision leaf pathology inference and agronomic treatment prescriptions.',
      pest_title: 'Autonomous Pest Surveillance & Acoustic Deterrence',
      pest_sub: 'Dual-camera vision detection with automated targeted ultrasonic and acoustic frequencies.',
      device_title: 'Edge Hardware Nodes & Telemetry',
      device_sub: 'Physical sensory devices, battery state-of-charge, and communication heartbeats.',
      alerts_title: 'Field Alerts Center',
      alerts_sub: 'Instant notifications, sensor threshold violations, and urgent field events.',
      history_title: 'Historical Trends & Retrospective',
      history_sub: 'Long-term sensory trends, historical disease occurrences, and system event log.',
      reports_title: 'Agronomic Reports & Export',
      reports_sub: 'Comprehensive periodic telemetry summaries and printable agronomic documentation.',
      profile_title: 'User Profile & Preferences',
      profile_sub: 'Manage identity, regional language preference, and interface visual themes.',
      admin_dash_title: 'System Administration Overview',
      admin_dash_sub: 'Platform health telemetry, user statistics, node registry, and global controls.',
      user_management: 'User Management',
      device_registry: 'Hardware Device Registry',
      sensor_calibration: 'Sensor Calibration & Zero-Offsets',
      crops_management: 'Agronomic Crops & Zones',
      audit_logs_title: 'Tamper-Proof Audit Trail',
      system_settings_title: 'System Runtime Settings'
    },

    ar: {
      brand: 'PlantIQ',
      tagline: 'نظام الذكاء الاصطناعي من الجيل القادم للزراعة الذكية وإدارة المحاصيل المستدامة',
      university: 'جامعة جازان',
      college: 'كلية الهندسة وعلوم الحاسب',
      supervisor: 'إشراف: د. علاء إبراهيم السوري',
      
      // Header & Global
      search_placeholder: 'ابحث في الحساسات، التنبيهات، أو النباتات...',
      notifications: 'الإشعارات',
      mark_all_read: 'تحديد الكل كمقروء',
      no_notifications: 'لا توجد إشعارات جديدة',
      demo_mode_badge: 'نظام ميداني متصل',
      simulated_data: 'قراءات ميدانية حية',
      live_hardware: 'متصل بالجهاز',
      nav_iot_guide: 'تعليمات ربط الجهاز',
      nav_pair_device: 'ربط الجهاز',
      online: 'متصل',
      offline: 'غير متصل',
      warning: 'تحذير',
      critical: 'حرج',
      info: 'معلومات',
      optimal: 'مثالي',
      slightly_high: 'مرتفع قليلاً',
      status: 'الحالة',
      actions: 'إجراءات',
      save: 'حفظ التغييرات',
      cancel: 'إلغاء',
      delete: 'حذف',
      confirm_delete: 'تأكيد الحذف',
      delete_warning: 'لا يمكن التراجع عن هذا الإجراء. هل أنت متأكد من المتابعة؟',
      loading: 'جاري تحميل البيانات...',
      btn_loading: 'جاري التحميل...',
      preloader_sub: 'المنظومة الذكية لإدارة ومراقبة الحقول الزراعية',
      no_data: 'لا توجد بيانات متاحة',
      error_loading: 'فشل في تحميل البيانات',
      success: 'تم بنجاح',
      profile: 'الملف الشخصي',
      account_settings: 'إعدادات الحساب',
      security: 'الأمان',
      logout: 'تسجيل الخروج',
      logged_in_as: 'تم الدخول باسم',

      // Navigation
      nav_main: 'الرئيسية',
      nav_system: 'النظام',
      nav_admin: 'الإدارة والتحكم',
      nav_iot: 'إنترنت الأشياء والعتاد',
      nav_plant_protection: 'وقاية وصحة النبات',
      nav_dashboard: 'لوحة التحكم',
      nav_soil: 'مراقبة التربة',
      nav_plant_health: 'صحة النبات',
      nav_pest: 'رصد الآفات والطيور',
      nav_devices: 'إدارة الأجهزة',
      nav_alerts: 'التنبيهات',
      nav_history: 'السجل والتحليلات',
      nav_reports: 'التقارير',
      nav_about: 'عن المشروع والنموذج',
      about_title: 'عن المشروع والنموذج الفعلي',
      about_subtitle: 'من التصميم الهندسي المتكامل إلى المعايرة الميدانية والتحقق التقني لمنظومة PlantIQ بجازان',
      proto_badge_j1: 'التحقق الميداني والنموذج الفعلي',
      proto_badge_j2: 'جامعة جازان',
      proto_heading_jada: 'العرض الميداني واختبار المنظومة',
      proto_desc_jada: 'استعرض فريق العمل نموذج PlantIQ وجهاز القياس والروبوت الزراعي المتكامل، لتقديم حلول متقدمة في الكشف المبكر عن صحة النباتات ومراقبة رطوبة التربة ومكافحة الآفات لمزارعي منطقة جازان.',
      proto_heading_hardware: 'التصميم الهندسي المتكامل للعقدة الذكية (IoT)',
      proto_desc_hardware: 'استعراض تفصيلي للوجهين الأمامي والخلفي للجهاز الفعلي: وحدة المعالجة المركزية، كاميرا فحص الأوراق، شاشة رقمية دائرية، مستشعر الحركة PIR، ومجس الرطوبة الثنائي، والرادع الصوتي.',
      proto_heading_soil: 'المعايرة والاختبار العملي لعينات التربة',
      proto_desc_soil: 'اختبارات دقيقة لمعايرة قراءات مجسات التربة في عينات تربة متباينة (جافة ورطبة)، مع ظهور القراءات الفورية مباشرة على شاشة الجهاز المدمجة وإرسالها اللحظي للوحة التحكم.',
      proto_spec_mcu_title: 'وحدة المعالجة المركزية (Arduino)',
      proto_spec_mcu_desc: 'معالج مدمج منخفض استهلاك الطاقة يتولى معالجة قراءات الحساسات وتطبيق خوارزميات التنبيه الفوري.',
      proto_spec_cam_title: 'كاميرا الفحص البصري للأوراق',
      proto_spec_cam_desc: 'وحدة تصوير Keyestudio عالية الدقة لالتقاط صور أوراق النباتات وتمريرها لنماذج الذكاء الاصطناعي (CNN).',
      proto_spec_soil_title: 'مجس رطوبة التربة ثنائي الأقطاب',
      proto_spec_soil_desc: 'مجسات متينة لقياس مستويات الرطوبة بدقة متناهية وسرعة استجابة عالية لمختلف أنواع التربة الزراعية.',
      proto_spec_pir_title: 'مستشعر الحركة بالأشعة تحت الحمراء (PIR)',
      proto_spec_pir_desc: 'حساس حركة محيطي يرصد اقتراب الآفات والحيوانات من المحاصيل على مدار الساعة وخاصة في الليل.',
      proto_spec_buzzer_title: 'الرادع الصوتي الذكي (Acoustic Shield)',
      proto_spec_buzzer_desc: 'مُصدر نغمات صوتية بترددات مخصصة لطرد الآفات وإبعادها عن المحصول تلقائياً بدون مواد كيميائية.',
      proto_spec_display_title: 'شاشة العرض الميدانية الدائرية',
      proto_spec_display_desc: 'شاشة مدمجة في واجهة الجهاز تتيح للمزارع قراءة نسبة الرطوبة والحالة التشغيلية مباشرة في الحقل.',
      proto_academic_title: 'الاعتماد الأكاديمي والجهات الراعية',
      proto_academic_uni: 'جامعة جازان – كلية علوم الحاسب وتقنية المعلومات',
      proto_academic_super: 'إشراف: د. علاء إبراهيم السوري',
      proto_academic_team: 'فريق مشروع التخرج 2486',
      nav_settings: 'الإعدادات',
      nav_profile: 'الملف الشخصي',
      nav_ai_chat: 'المستشار الزراعي الذكي',

      // Email Verification & Password Reset
      verify_email_title: 'تأكيد البريد الإلكتروني',
      verify_email_sub: 'تم إرسال رمز تحقق مكوّن من 6 أرقام إلى بريدك الإلكتروني. أدخله أدناه لتفعيل حسابك.',
      otp_label: 'رمز التحقق (6 أرقام)',
      verify_btn: 'تأكيد وتفعيل الحساب',
      resend_otp_btn: 'إعادة إرسال رمز التحقق',
      forgot_password_title: 'استعادة كلمة المرور',
      forgot_password_sub: 'أدخل بريدك الإلكتروني المسجل وسنرسل لك رمز تحقق من 6 أرقام لإعادة تعيين كلمة المرور.',
      send_code_btn: 'إرسال رمز الاستعادة',
      reset_password_title: 'تعيين كلمة المرور الجديدة',
      reset_password_sub: 'أدخل الرمز المكوّن من 6 أرقام المرسل إلى بريدك ثم أدخل كلمة المرور الجديدة.',
      new_password_label: 'كلمة المرور الجديدة',
      confirm_new_password_label: 'تأكيد كلمة المرور الجديدة',
      update_password_btn: 'حفظ وتحديث كلمة المرور',
      back_to_login: 'العودة لتسجيل الدخول',

      // AI Agronomist & Prescriptions
      ai_agronomist_title: 'المستشار الزراعي الذكي',
      ai_agronomist_badge: 'AI',
      ai_agronomist_sub: 'توجيه زراعي ذكي مرتبط بقراءات الحساسات والتربة.',
      ai_chat_placeholder: 'اسأل عن نواقص التربة، المحاصيل المناسبة، أمراض النبات، أو ردع الطيور...',
      ai_send_btn: 'إرسال الاستفسار',
      ai_quick_prompt_1: 'المحاصيل المناسبة للتربة؟',
      ai_quick_prompt_2: 'نسبة التسميد للطماطم؟',
      ai_quick_prompt_3: 'علاج اللفحة المبكرة؟',
      ai_quick_prompt_4: 'كيف يعمل الردع الصوتي؟',
      ai_soil_prescription: 'تقرير نواقص التربة وتوافق المحاصيل',
      ai_generate_prescription: 'تحليل التربة والمحاصيل',
      ai_prescription_sub: 'معرفة نواقص التربة والمحاصيل المناسبة وغير المناسبة للزراعة.',
      
      // Admin Navigation
      nav_admin_dashboard: 'نظرة عامة للمشرف',
      nav_admin_users: 'إدارة المستخدمين',
      nav_admin_devices: 'سجل الأجهزة الميدانية',
      nav_admin_sensors: 'معايرة الحساسات',
      nav_admin_plants: 'المحاصيل والمناطق',
      nav_admin_detections: 'سجل رصد الذكاء الاصطناعي',
      nav_admin_alerts: 'مركز التنبيهات العام',
      nav_admin_reports: 'تقارير المنصة',
      nav_admin_logs: 'سجلات التدقيق والأمان',
      nav_admin_settings: 'إعدادات النظام',

      // Screen 1: Landing
      landing_badge: 'الجيل القادم من الزراعة الذكية',
      landing_title: 'زراعة أذكى وإنتاجية أعلى مع',
      landing_desc: 'تقنيات إنترنت الأشياء والذكاء الاصطناعي لرصد التربة وحماية المحاصيل في الوقت الفعلي.',
      landing_cta_dash: 'لوحة التحكم',
      landing_cta_learn: 'استكشف المنصة',
      stat_accuracy: 'دقة التحليل والتشخيص',
      stat_monitoring: 'مراقبة فورية 24/7',
      stat_diseases: 'رصد الأمراض والآفات',
      features_heading: 'الميزات الذكية',
      features_sub: 'منصة موحدة تجمع بين الذكاء الاصطناعي وإنترنت الأشياء والرؤية الحاسوبية لإدارة شاملة للمزرعة',
      feat_soil_title: 'مسبار التربة وتوافق المحاصيل',
      feat_soil_desc: 'مقياس يُغرس في التربة ليحلل نواقصها ويعرض على شاشة الجهاز المحاصيل والفواكه المناسبة (كالذرة والطماطم والتفاح) وغير المناسبة (كالمانجو والريحان).',
      feat_disease_title: 'كاميرا تشخيص النبتة وعلاجها',
      feat_disease_desc: 'كاميرا تصور النبتة وتحدد بالذكاء الاصطناعي مشكلتها (جفاف، مرض، زيادة تسميد) وتقدم خطوات العلاج المباشرة.',
      feat_pest_title: 'الردع الصوتي المخصص للطيور',
      feat_pest_desc: 'ترددات صوتية وفوق صوتية مخصصة لكل طائر أو حيوان (لا يسمعها البشر وتزعج الطيور كأصوات مفترساتها) لإبعادها فوراً عن الحقل.',
      feat_dash_title: 'لوحة تحكم ذكية',
      feat_dash_desc: 'لوحة تفاعلية موحدة لبيانات الحساسات والتنبيهات المباشرة والتحليلات.',
      how_heading: 'كيف تعمل منظومة PlantIQ',
      how_sub: 'ثلاث طبقات متكاملة تدير الزراعة الذكية بكل كفاءة',
      step1_title: '1. جمع البيانات',
      step1_desc: 'حساسات وكاميرات ترصد التربة والبيئة وصور المحصول باستمرار.',
      step2_title: '2. معالجة الذكاء الاصطناعي',
      step2_desc: 'نماذج تعلم عميق تحلل الصور وتكشف الأمراض والآفات وصحة التربة.',
      step3_title: '3. الاستجابة الذكية',
      step3_desc: 'تنبيهات فورية ورادع صوتي آلي وتوصيات عملية دقيقة للمزارع.',
      ready_heading: 'جاهز لتحويل مزرعتك إلى بيئة ذكية؟',
      ready_sub: 'انضم لمستقبل الزراعة المستدامة مع PlantIQ وابدأ اليوم إدارة ذكية لمحاصيلك.',
      get_started: 'ابدأ الآن',

      // Screen 2: Login
      welcome_back: 'مرحباً بعودتك',
      login_sub: 'سجل الدخول للوصول إلى لوحة تحكم مزرعتك الذكية',
      email_or_user: 'البريد الإلكتروني أو اسم المستخدم',
      password: 'كلمة المرور',
      remember_me: 'تذكرني',
      forgot_password: 'نسيت كلمة المرور؟',
      sign_in: 'تسجيل الدخول',
      no_account: 'ليس لديك حساب؟',
      sign_up: 'إنشاء حساب جديد',
      smart_agri_starts: 'الزراعة الذكية تبدأ هنا',
      smart_agri_sub: 'راقب، واكتشف، واحمِ محاصيلك بقوة الذكاء الاصطناعي المتقدم.',

      // Screen 3: Register
      create_account: 'إنشاء حساب جديد',
      register_sub: 'انضم إلى PlantIQ وابدأ مراقبة مزرعتك',
      first_name: 'الاسم الأول',
      last_name: 'اسم العائلة',
      full_name: 'الاسم الكامل',
      username: 'اسم المستخدم',
      email_address: 'البريد الإلكتروني',
      select_role: 'اختر الدور',
      role_farmer: 'مزارع / مشغل حقلي',
      role_manager: 'مدير مزرعة',
      role_agronomist: 'أخصائي زراعي',
      role_admin: 'مشرف نظام',
      confirm_password: 'تأكيد كلمة المرور',
      terms_agree: 'أوافق على شروط الخدمة وسياسة الخصوصية',
      have_account: 'لديك حساب بالفعل؟',

      // Screen 4: Dashboard
      dash_overview: 'نظرة عامة على لوحة التحكم',
      welcome_user: 'مرحباً بك مجدداً',
      dash_sub: 'هذه هي الحالة الحالية لمزرعتك اليوم.',
      export_report: 'تصدير التقرير',
      avg_soil_moisture: 'متوسط رطوبة التربة',
      curr_temp: 'درجة الحرارة الحالية',
      crop_health_index: 'مؤشر صحة المحصول',
      active_alerts: 'التنبيهات النشطة',
      soil_moisture_history: 'سجل رطوبة التربة (آخر 24 ساعة)',
      crop_health_distribution: 'توزيع صحة المحاصيل',
      healthy: 'سليم',
      at_risk: 'معرض للخطر',
      diseased: 'مصاب بالمرض',
      recent_alerts: 'تنبيهات النظام الحديثة',
      view_all: 'عرض الكل',

      // Screen 5: Soil Monitoring & Crop Suitability
      soil_title: 'تحليل التربة والمحاصيل المناسبة',
      soil_sub: 'تحليل نواقص العناصر الغذائية NPK واقتراح المحاصيل والفواكه المناسبة لكل تربة.',
      all_zones: 'جميع المناطق',
      refresh: 'تحديث',
      start_irrigation: 'فحص توافق المحاصيل',
      irrigation_control: 'مقياس تحليل التربة واقتراح المحاصيل',
      irrigation_sub: 'تحليل قراءات المقياس المغروس لمعرفة نوع التربة ونواقصها والمحاصيل المناسبة وغير المناسبة للزراعة',
      irrigation_mode: 'نطاق الفحص',
      drip_irrigation: 'تحليل شامل (NPK + الحموضة + الملوحة)',
      sprinkler_irrigation: 'توافق الفواكه والأشجار المثمرة',
      mist_irrigation: 'توافق المحاصيل الحقلية والعطرية',
      irrigation_duration: 'عمق غرس المقياس',
      est_water_consumption: 'تشخيص نوع التربة',
      start_cycle_now: 'تحليل توافق التربة الآن',
      soil_diagnostic_title: 'التقييم الزراعي الشامل للتربة',
      soil_score: 'مؤشر توازن المغذيات الزراعية',
      apply_recommended_irrigation: 'عرض المحاصيل المناسبة للتربة',
      moisture_level: 'مستوى الرطوبة',
      temperature: 'درجة الحرارة',
      ph_level: 'مستوى الحموضة pH',
      npk_levels: 'مستويات المغذيات NPK',
      latest_scan: 'آخر فحص',
      nitrogen: 'النيتروجين (N)',
      phosphorus: 'الفوسفور (P)',
      potassium: 'البوتاسيوم (K)',
      run_deep_analysis: 'تشغيل التحليل العميق',
      temp_trends: 'اتجاهات درجات الحرارة',
      active_sensor_nodes: 'عقد الحساسات النشطة',
      node_id: 'معرف العقدة',
      location: 'الموقع والحقل',
      moisture: 'الرطوبة',
      temp: 'الحرارة',
      last_update: 'آخر تحديث',

      // Screen 6: Plant Health
      disease_title: 'كشف أمراض النبات',
      disease_sub: 'تحليل صحة النبات بالذكاء الاصطناعي والتشخيص المبكر للأمراض.',
      trigger_field_scan: 'بدء مسح حقلي شامل',
      manual_analysis: 'تحليل يدوي للصور',
      manual_sub: 'ارفع صورة مقربة لورقة نبات لإجراء تشخيص فوري بواسطة الذكاء الاصطناعي.',
      drag_drop: 'اسحب وأفلت صورة الورقة هنا',
      click_browse: 'أو انقر للاختيار من جهازك',
      supports_formats: 'يدعم صيغ JPG, PNG, WEBP (بحد أقصى 5 ميجابايت)',
      analyze_image: 'تحليل الصورة',
      disease_detected: 'المرض المكتشف',
      confidence: 'نسبة الدقة والتأكيد',
      recommended_action: 'الإجراء الموصى به',
      view_details: 'عرض التفاصيل',
      recent_detections_history: 'سجل الفحوصات والتشخيصات السابقة',
      search_diseases: 'ابحث في الأمراض...',
      image: 'الصورة',
      disease_status: 'المرض / الحالة',
      date_time: 'التاريخ والوقت',
      review: 'مراجعة',

      // Screen 7: Pest Detection
      pest_title: 'رصد الآفات والحيوانات الضارة',
      pest_sub: 'بث كاميرات المراقبة ونظام الرادع الصوتي التلقائي.',
      system_status: 'حالة النظام',
      active_monitoring: 'مراقبة نشطة',
      acoustic_deterrent: 'الرادع الصوتي',
      acoustic_control_title: 'التحكم في الترددات والموجات الصوتية لطرد الآفات',
      acoustic_sub: 'اختيار ترددات موجات فوق صوتية أو صيحات صقور حيوية لمنع الطيور والقوارض',
      frequency_pattern: 'نمط التردد الصوتي',
      broadcast_sound_now: 'إطلاق الموجة الصوتية الآن',
      stop_sound: 'إيقاف الصوت',
      test_sound: 'اختبار الصوت',
      standby: 'في وضع الاستعداد',
      currently_active: 'نشط حالياً',
      deterrent_settings: 'إعدادات الرادع الصوتي',
      auto_trigger: 'تشغيل تلقائي',
      auto_trigger_sub: 'تفعيل الصوت فور رصد أي تهديد',
      smart_pattern: 'نمط ذكي متغير',
      smart_pattern_sub: 'تغيير الترددات لمنع تعود الحيوانات على النغمات',
      sensitivity_level: 'مستوى الحساسية',
      low: 'منخفض',
      medium: 'متوسط',
      high: 'عالي',
      activity_heatmap: 'خريطة النشاط الأسبوعية',

      // Screen 8: Devices
      device_title: 'إدارة الأجهزة والحساسات',
      device_sub: 'مراقبة الاتصال الميداني وتشخيص العقد والأجهزة الحقلية.',
      add_device: 'تسجيل جهاز جديد',
      battery: 'البطارية',
      firmware: 'البرنامج الثابت',
      sensors_count: 'الحساسات الموصولة',
      ping_test: 'فحص الاستجابة (Ping)',
      pinging: 'جاري الفحص...',
      hardware_node: 'عقدة حقلية',
      device_management_title: 'إدارة أجهزة إنترنت الأشياء والعقد الحقلية',
      device_management_sub: 'مراقبة الاتصال الميداني، فحص جودة الإشارة، إضافة وتعديل أجهزة الاستشعار، وإدارة محطات الحقل.',
      add_device_btn: '+ إضافة جهاز جديد',
      edit_device_btn: 'تعديل',
      delete_device_btn: 'حذف',
      view_telemetry_btn: 'الحساسات والقراءات الحية',
      register_node_modal_title: 'تسجيل عقدة استشعار / جهاز إنترنت أشياء جديد',
      edit_node_modal_title: 'تعديل إعدادات العقدة الحقلية',
      device_id_field: 'معرف الجهاز / العقدة',
      device_name_field: 'اسم الجهاز أو المحطة',
      device_zone_field: 'المنطقة الحقلية المخصصة',
      device_mcu_field: 'نوع المعالج والبنية الإلكترونية',
      device_fw_field: 'إصدار البرنامج الثابت (Firmware)',
      device_battery_field: 'نسبة شحن البطارية (%)',
      device_mode_field: 'نمط تشغيل البيانات',
      device_live_option: 'جهاز مادي حي ومباشر',
      device_sim_option: 'عقدة معايرة حقلية مساندة',
      save_changes_btn: 'حفظ التعديلات',
      cancel_btn: 'إلغاء',
      delete_device_confirm_title: 'حذف العقدة الحقلية؟',
      delete_device_confirm_msg: 'هل أنت متأكد من رغبتك في إزالة هذه العقدة؟ سيتم فصل كافة تدفقات الحساسات المرتبطة بها.',
      node_registered_success: 'تم تسجيل العقدة الحقلية الجديدة وربطها بقراءات الحقل بنجاح.',
      node_updated_success: 'تم تحديث بيانات وإعدادات الجهاز بنجاح.',
      node_deleted_success: 'تم حذف العقدة الحقلية بنجاح.',
      sensors_modal_title: 'الحساسات الموصولة والقراءات الحية',
      sensor_type_label: 'نوع الحساس',
      sensor_pin_label: 'منفذ التوصيل',
      sensor_range_label: 'نطاق التشغيل الآمن',
      sensor_status_label: 'الحالة',
      current_value_label: 'القيمة الحالية المباشرة',
      diagnostics_modal_title: 'فحص الاتصال وتشخيص العقدة الميدانية',
      diagnostics_running_step: 'جاري إرسال حزم الفحص والتحقق من استجابة المعالج عبر الشبكة...',
      latency_label: 'زمن استجابة الشبكة',
      signal_rssi_label: 'قوة الإشارة اللاسلكية',
      packet_loss_label: 'نسبة فقدان الحزم',
      ip_address_label: 'عنوان الشبكة والعتاد',
      mcu_architecture_label: 'معمارية المعالج الميداني',
      diagnostics_retest_btn: 'إعادة الفحص الآن',
      diagnostics_view_sensors: 'معاينة الحساسات الموصولة',
      signal_excellent: 'إشارة ممتازة ومستقرة',
      signal_good: 'إشارة جيدة',
      signal_weak: 'إشارة ضعيفة',
      signal_none: 'لا توجد إشارة',

      // Screen 9: Alerts
      alerts_title: 'مركز التنبيهات',
      alerts_sub: 'الإشعارات الفورية والأحداث الحرجة المكتشفة في الحقل.',
      filter_all: 'كافة درجات الخطورة',
      filter_critical: 'حرجة',
      filter_warning: 'تحذيرات',
      filter_info: 'معلومات عامة',
      mark_resolved: 'حل التنبيه',
      resolved: 'تم الحل',

      // Screen 10: History
      history_title: 'سجل البيانات والأحداث التاريخية',
      history_sub: 'استعراض وتحليل السجلات البيئية والأحداث السابقة.',
      filter_category: 'التصنيف',
      cat_all: 'كافة السجلات',
      cat_sensors: 'قراءات الحساسات',
      cat_detections: 'رصد الآفات',
      cat_diseases: 'فحوصات أمراض النبات',
      cat_alerts: 'تنبيهات النظام',
      tf_all: 'كامل السجل الزمني',
      tf_today: 'آخر 24 ساعة',
      tf_7d: 'آخر 7 أيام',
      tf_30d: 'آخر 30 يوماً',
      search_events_placeholder: 'بحث في سجل الأحداث...',
      export_history_csv: 'تصدير السجل CSV',
      event_details_modal: 'تفاصيل الحدث وسجل القياس',
      quick_actions: 'الإجراءات السريعة',
      admin_shortcuts: 'اختصارات المشرف السريعة',
      stat_total_events: 'إجمالي الأحداث المسجلة',
      stat_sensor_events: 'قراءات الحساسات',
      stat_health_scans: 'فحوصات صحة النبات',
      stat_pest_events: 'رصد الآفات والطيور',

      // Screen 11: Reports
      reports_title: 'التقارير الزراعية والتحليلات',
      reports_sub: 'استخراج تقارير شاملة مبنية على القياسات الحقلية الفعلية.',
      select_period: 'الفترة الزمنية للتقرير',
      period_day: 'آخر 24 ساعة',
      period_week: 'آخر 7 أيام',
      period_month: 'آخر 30 يوماً',
      generate_report: 'إنشاء التقرير',
      print_pdf: 'طباعة / حفظ PDF',
      export_csv: 'تصدير CSV',
      print_preview_academic: 'معاينة وطباعة التقرير',
      official_report_heading: 'تقرير PlantIQ لتحليل التربة والمحاصيل',
      academic_meta_supervisor: 'إشراف: أ.د. علاء إبراهيم السوري',
      academic_meta_dept: 'كلية علوم الحاسب وتقنية المعلومات • جامعة جازان',
      filter_zone_label: 'تصفية حسب المنطقة',
      summary_soil: 'ملخص التربة والطقس',
      summary_diseases: 'الأمراض المشخصة خلال الفترة',
      summary_pests: 'أحداث التسلل والرادع الصوتي',
      recommendations_heading: 'التوصيات الزراعية الميدانية',
      view_all_alerts: 'عرض مركز التنبيهات بالكامل',
      delete_alert: 'حذف التنبيه',
      alert_details_title: 'بطاقة تشخيص التنبيه',

      // Screen 12: Profile & Settings
      profile_title: 'الملف الشخصي والتفضيلات',
      profile_sub: 'إدارة بيانات الحساب، قنوات الإشعار، وتفضيلات العرض.',
      language_pref: 'لغة الواجهة',
      theme_pref: 'المظهر المرئي',
      dark_theme: 'داكن كربوني',
      light_theme: 'فاتح ناصع',
      change_password: 'تغيير كلمة المرور',
      current_password: 'كلمة المرور الحالية',
      new_password: 'كلمة المرور الجديدة',
      update_password: 'تحديث كلمة المرور',
      username_locked_hint: 'معرّف الحساب الدائم (للقراءة فقط)',
      email_locked_hint: 'البريد الإلكتروني الموثق (للقراءة فقط)',
      phone_placeholder: '+966 5X XXX XXXX (اختياري)',
      profile_updated: 'تم تحديث الملف الشخصي بنجاح.',

      // Screen 13-22: Admin Screens
      admin_dash_title: 'مركز تحكم المشرف العام',
      admin_dash_sub: 'إدارة المنصة الشاملة، سلامة العقد، وسجلات التدقيق والأمان.',
      stat_total_users: 'إجمالي المستخدمين',
      stat_active_users: 'المستخدمون النشطون',
      stat_total_devices: 'إجمالي الأجهزة',
      stat_online_devices: 'الأجهزة المتصلة',
      stat_offline_devices: 'الأجهزة غير المتصلة',
      stat_total_sensors: 'الحساسات المعايرة',
      stat_active_alerts: 'التنبيهات المفتوحة',
      stat_audit_events: 'أحداث سجل التدقيق',
      recent_audit_trail: 'سجل التدقيق الإداري الأخير',
      user_management: 'إدارة المستخدمين والأدوار (RBAC)',
      add_user: '+ إضافة مستخدم',
      search_users: 'بحث في المستخدمين...',
      user_role: 'الدور والصلاحية',
      user_status: 'حالة الحساب',
      device_registry: 'سجل الأجهزة والعقد الحقلية',
      add_device_btn: '+ تسجيل عقدة',
      sensor_calibration: 'معايرة الحساسات وعتبات الإنذار',
      sensor_name: 'اسم الحساس',
      sensor_type: 'نوع الحساس',
      calib_offset: 'مقدار الإزاحة',
      threshold_min: 'الحد الأدنى للإنذار',
      threshold_max: 'الحد الأقصى للإنذار',
      crops_management: 'المحاصيل والمناطق الزراعية',
      add_crop: '+ إضافة ملف محصول',
      crop_name: 'اسم المحصول',
      scientific_name: 'الاسم العلمي',
      optimal_moisture: 'الرطوبة المثالية (%)',
      optimal_temp: 'الحرارة المثالية (°C)',
      audit_logs_title: 'سجل التدقيق المقاوم للتلاعب',
      system_settings_title: 'إعدادات النظام والتشغيل',
      master_demo_mode: 'المزامنة الميدانية المستمرة',
      demo_mode_desc: 'تفعيل المزامنة اللحظية المستمرة لقراءات كافة العقد الحقلية المتصلة.',
      save_settings: 'حفظ إعدادات المنصة',

      // Extended Localization & Alert System
      air_humidity: 'رطوبة الهواء',
      soil_ec: 'ملوحة التربة (EC)',
      salinity: 'الملوحة (EC)',
      mark_all_resolved: 'تعيين الكل كمحلول',
      resolved_status: 'تم الحل',
      resolved: 'تم الحل',
      active: 'نشط',
      source: 'المصدر',
      system: 'النظام',
      no_active_alerts: 'لا توجد تنبيهات نشطة في الحقل',
      sensors_suffix: 'حساسات',
      type: 'النوع',
      summary_event: 'ملخص الحدث',
      timestamp: 'الوقت والتاريخ',
      avg_moisture: 'متوسط الرطوبة',
      avg_temp: 'متوسط الحرارة',
      soil_ph: 'حموضة التربة (pH)',
      nitrogen_n: 'النيتروجين (N)',
      phosphorus_p: 'الفوسفور (P)',
      potassium_k: 'البوتاسيوم (K)',
      period: 'الفترة',
      generated_label: 'تاريخ التوليد',
      agronomic_report_title: 'تقرير PlantIQ الميداني',
      high_activity_time: 'نشاط مكثف: 06:00 - 08:00 صباحاً',
      currently_active_pattern_b: 'نشط حالياً (النمط B)',
      account_details: 'بيانات الحساب',
      phone: 'رقم الهاتف',
      user_name: 'المستخدم / الاسم',
      email: 'البريد الإلكتروني',
      role: 'الدور والصفة',
      created: 'تاريخ الإنشاء',
      node_id: 'معرّف العقدة',
      name_mcu: 'الاسم / المعالج',
      zone: 'المنطقة',
      battery: 'البطارية',
      data_mode: 'نمط البيانات',
      sensor: 'الحساس',
      device: 'الجهاز',
      pin: 'المنفؿ',
      offset: 'إزاحة المعايرة',
      min_thresh: 'الحد الأدنى',
      max_thresh: 'الحد الأقصى',
      crop: 'المحصول',
      scientific_name: 'الاسم العلمي',
      opt_moisture: 'الرطوبة المثالية',
      opt_temp: 'الحرارة المثالية',
      target_npk: 'مستهدف NPK',
      log_id: 'معرّف السجل',
      actor: 'المنفّذ',
      action: 'الإجراء',
      entity: 'الكائن',
      target_id: 'المعرّف المستهدف',
      ip_address: 'عنوان IP',
      unassigned: 'غير معيّن',
      calibrated: 'معاير',
      view_full_audit: 'عرض سجل التدقيق الكامل',
      add_sensor: 'إضافة حساس جديد',
      search_diseases: 'البحث في الأمراض...',
      view_details: 'عرض التفاصيل',
      recent_detections_history: 'سجل رصد الأمراض الأخير',
      trigger_field_scan: 'بدء مسح ميداني',
      manual_analysis: 'تحليل صورة الورقة والتحليل الطيفي',
      disease_title: 'صحة النبات وتشخيص الأمراض',
      disease_sub: 'تشخيص أمراض أوراق النبات بالرؤية الحاسوبية وتوليد روشتات العلاج الزراعية.',
      pest_title: 'رصد الآفات والمكافحة الصوتية الذكية',
      pest_sub: 'مراقبة حية بكاميرات مزدوجة مع إطلاق تلقائي لترددات صوتية وموجات فوق صوتية موجهة.',
      device_title: 'أجهزة الاستشعار الميدانية والاتصال',
      device_sub: 'الأجهزة الفيزيائية الحقلية، ومستوى شحن البطارية، ونبضات الاتصال اللحظية.',
      alerts_title: 'مركز التنبيهات الميدانية',
      alerts_sub: 'الإشعارات الفورية، وتجاوز حدود الحساسات، والأحداث الحرجة المكتشفة في الحقل.',
      history_title: 'السجل الزمني والتحليلات التاريخية',
      history_sub: 'الاتجاهات البيئية طويلة المدى، وسجل الأمراض المكتشفة، وأحداث النظام.',
      reports_title: 'التقارير الزراعية',
      reports_sub: 'ملخصات حية لقياسات مسبار التربة وصحة النبات والردع الصوتي.',
      profile_title: 'الملف الشخصي والتفضيلات',
      profile_sub: 'إدارة الهوية الشخصية، واللغة الإقليمية، والمظهر المرئي للنظام.',
      admin_dash_title: 'لوحة تحكم المشرف العام',
      admin_dash_sub: 'قياسات صحة المنصة، وإحصائيات المستخدمين، وسجل الأجهزة، والتحكم الشامل.',
      user_management: 'إدارة المستخدمين والصلاحيات',
      device_registry: 'سجل الأجهزة الميدانية',
      sensor_calibration: 'معايرة الحساسات وإزاحة الصفر',
      crops_management: 'المحاصيل الزراعية والمناطق',
      audit_logs_title: 'سجل التدقيق والأمان',
      system_settings_title: 'إعدادات تشغيل المنصة'
    }
  },

  t(key) {
    const dict = this.translations[this.currentLang] || this.translations['en'];
    return dict[key] || this.translations['en'][key] || key;
  },

  setLanguage(lang, triggerRender = true) {
    if (lang !== 'en' && lang !== 'ar') return;
    this.currentLang = lang;
    localStorage.setItem('plantiq_lang', lang);
    
    // Apply HTML dir and lang
    document.documentElement.lang = lang;
    document.documentElement.dir = (lang === 'ar') ? 'rtl' : 'ltr';

    if (lang === 'ar') {
      document.body.classList.add('rtl-mode');
    } else {
      document.body.classList.remove('rtl-mode');
    }

    // Synchronize global header language switcher button text
    const langBtn = document.getElementById('lang-switch-btn');
    if (langBtn) {
      langBtn.textContent = (lang === 'en') ? 'AR' : 'EN';
    }

    // Synchronize preloader subtitle if still mounted in DOM
    const preloaderText = document.getElementById('preloader-sub-text');
    if (preloaderText) {
      preloaderText.textContent = this.t('preloader_sub');
    }

    // Trigger update of localized elements
    this.localizeDocument();

    // Re-render current page if requested
    if (triggerRender && window.App && typeof window.App.refreshCurrentScreen === 'function') {
      window.App.refreshCurrentScreen();
    }
  },

  isArabic() {
    return (this.currentLang === 'ar') ||
           (localStorage.getItem('plantiq_lang') === 'ar') ||
           (document.documentElement.lang === 'ar') ||
           (document.documentElement.dir === 'rtl') ||
           (document.body && document.body.classList.contains('rtl-mode'));
  },

  localizeDocument() {
    document.querySelectorAll('[data-i18n]').forEach(el => {
      const key = el.getAttribute('data-i18n');
      if (key) {
        el.textContent = this.t(key);
      }
    });

    document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
      const key = el.getAttribute('data-i18n-placeholder');
      if (key) {
        el.placeholder = this.t(key);
      }
    });

    document.querySelectorAll('[data-i18n-title]').forEach(el => {
      const key = el.getAttribute('data-i18n-title');
      if (key) {
        el.title = this.t(key);
      }
    });
  },


  // -------------------------------------------------------------
  // INTELLIGENT BILINGUAL TRANSLATION HELPERS
  // -------------------------------------------------------------
  translateSeverity(sev) {
    if (!sev) return '';
    const s = String(sev).toUpperCase();
    if (this.currentLang === 'ar') {
      if (s === 'CRITICAL') return '\u062d\u0631\u062c';
      if (s === 'WARNING') return '\u062a\u062d\u0630\u064a\u0631';
      if (s === 'INFO') return '\u0645\u0639\u0644\u0648\u0645\u0627\u062a';
      return s;
    }
    if (s === 'CRITICAL') return 'Critical';
    if (s === 'WARNING') return 'Warning';
    if (s === 'INFO') return 'Info';
    return sev;
  },

  translateStatus(status) {
    if (!status) return '';
    const st = String(status).trim();
    const up = st.toUpperCase();
    if (this.currentLang === 'ar') {
      const map = {
        'ACTIVE': '\u0646\u0634\u0637',
        'RESOLVED': '\u062a\u0645 \u0627\u0644\u062d\u0644',
        'ONLINE': '\u0645\u062a\u0635\u0644',
        'OFFLINE': '\u063a\u064a\u0631 \u0645\u062a\u0635\u0644',
        'WARNING': '\u062a\u062d\u0630\u064a\u0631',
        'CRITICAL': '\u062d\u0631\u062c',
        'INFO': '\u0645\u0639\u0644\u0648\u0645\u0627\u062a',
        'COMPLETED': '\u0645\u0643\u062a\u0645\u0644',
        'OPTIMAL': '\u0645\u062b\u0627\u0644\u064a',
        'NORMAL': '\u0637\u0628\u064a\u0639\u064a',
        'DRY / LOW': '\u062c\u0627\u0641 / \u0645\u0646\u062e\u0641\u0636',
        'SLIGHTLY HIGH': '\u0645\u0631\u062a\u0641\u0639 \u0642\u0644\u064a\u0644\u0627\u064b',
        'HIGH SALINITY': '\u0645\u0644\u0648\u062d\u0629 \u0645\u0631\u062a\u0641\u0639\u0629',
        'ALKALINE': '\u0642\u0644\u0648\u064a',
        'ACIDIC': '\u062d\u0645\u0636\u064a',
        'HEALTHY': '\u0633\u0644\u064a\u0645',
        'INFECTED': '\u0645\u0635\u0627\u0628',
        'AT_RISK': '\u0642\u064a\u062f \u0627\u0644\u0645\u062a\u0627\u0628\u0639\u0629',
        'STABLE': '\u0645\u0633\u062a\u0642\u0631',
        'STANDBY': '\u0641\u064a \u0648\u0636\u0639 \u0627\u0644\u0627\u0633\u062a\u0639\u062f\u0627\u062f',
        'HIGH': '\u0645\u0631\u062a\u0641\u0639',
        'MEDIUM': '\u0645\u062a\u0648\u0633\u0637',
        'LOW': '\u0645\u0646\u062e\u0641\u0636'
      };
      return map[up] || st;
    }
    return st;
  },

  translateZone(zone) {
    if (!zone) return this.currentLang === 'ar' ? '\u0627\u0644\u0642\u0637\u0627\u0639 \u0627\u0644\u0631\u0626\u064a\u0633\u064a' : 'Main Sector';
    if (this.currentLang === 'ar') {
      return zone
        .replace(/Zone A/gi, '\u0627\u0644\u0645\u0646\u0637\u0642\u0629 \u0623')
        .replace(/Zone B/gi, '\u0627\u0644\u0645\u0646\u0637\u0642\u0629 \u0628')
        .replace(/Zone C/gi, '\u0627\u0644\u0645\u0646\u0637\u0642\u0629 \u062c')
        .replace(/Zone D/gi, '\u0627\u0644\u0645\u0646\u0637\u0642\u0629 \u062f')
        .replace(/South/gi, '\u062c\u0646\u0648\u0628')
        .replace(/North/gi, '\u0634\u0645\u0627\u0644')
        .replace(/East/gi, '\u0634\u0631\u0642')
        .replace(/West/gi, '\u063a\u0631\u0628')
        .replace(/Main Sector/gi, '\u0627\u0644\u0642\u0637\u0627\u0639 \u0627\u0644\u0631\u0626\u064a\u0633\u064a')
        .replace(/Row (\\d+)/gi, '\u0627\u0644\u0635\u0641 $1');
    }
    return zone;
  },

  translateRole(role) {
    if (this.currentLang === 'ar') {
      if (role === 'ADMIN') return '\u0645\u0634\u0631\u0641 \u0639\u0627\u0645';
      if (role === 'USER') return '\u0645\u0632\u0627\u0631\u0639 / \u0645\u0633\u062a\u062e\u062f\u0645';
    }
    return role;
  },

  translateSensor(sensorName, sensorType) {
    const isAr = this.currentLang === 'ar';
    const typeKey = String(sensorType || '').toUpperCase().trim();
    const raw = String(sensorName || '').trim();

    const byType = {
      SOIL_NPK: { ar: '\u0645\u0642\u064a\u0627\u0633 \u0639\u0646\u0627\u0635\u0631 \u0627\u0644\u062a\u0631\u0628\u0629 (NPK Probe)', en: 'Soil NPK Probe (N-P-K)' },
      SOIL_PH: { ar: '\u0645\u0642\u064a\u0627\u0633 \u062d\u0645\u0648\u0636\u0629 \u0627\u0644\u062a\u0631\u0628\u0629 (pH Probe)', en: 'Soil pH Probe' },
      SOIL_EC: { ar: '\u0645\u0642\u064a\u0627\u0633 \u0645\u0644\u0648\u062d\u0629 \u0627\u0644\u062a\u0631\u0628\u0629 (EC Sensor)', en: 'Soil Salinity EC Sensor' },
      SOIL_MOISTURE: { ar: '\u062d\u0633\u0627\u0633 \u0631\u0637\u0648\u0628\u0629 \u0648\u062d\u0631\u0627\u0631\u0629 \u0627\u0644\u062a\u0631\u0628\u0629', en: 'Soil Moisture & Temperature Sensor' },
      CAMERA_HD: { ar: '\u0643\u0627\u0645\u064a\u0631\u0627 \u062a\u0634\u062e\u064a\u0635 \u0627\u0644\u0646\u0628\u0627\u062a \u0648\u0631\u0635\u062f \u0627\u0644\u0637\u064a\u0648\u0631 (AI Cam)', en: 'AI Plant Diagnosis & Bird Camera' },
      SPEAKER_ACOUSTIC: { ar: '\u0648\u062d\u062f\u0629 \u0627\u0644\u0631\u062f\u0639 \u0627\u0644\u0635\u0648\u062a\u064a \u0627\u0644\u062a\u0631\u062f\u062f\u064a \u0648\u0641\u0648\u0642 \u0627\u0644\u0635\u0648\u062a\u064a (18-25 kHz)', en: 'Ultrasonic & Acoustic Deterrent (18-25 kHz)' },
      TEMPERATURE_DHT22: { ar: '\u062d\u0633\u0627\u0633 \u0627\u0644\u062d\u0631\u0627\u0631\u0629 \u0648\u0627\u0644\u0631\u0637\u0648\u0628\u0629 \u0627\u0644\u0645\u062d\u064a\u0637\u0629 (DHT22)', en: 'Ambient Temp & Humidity (DHT22)' },
      PIR_MOTION: { ar: '\u062d\u0633\u0627\u0633 \u0631\u0635\u062f \u0627\u0644\u062d\u0631\u0643\u0629 (PIR)', en: 'PIR Motion Detector' },
    };

    const byRaw = {
      'مقياس عناصر التربة (npk probe)': byType.SOIL_NPK,
      'مقياس حموضة التربة (ph probe)': byType.SOIL_PH,
      'مقياس ملوحة التربة (ec sensor)': byType.SOIL_EC,
      'حساس رطوبة وحرارة التربة': byType.SOIL_MOISTURE,
      'كاميرا تشخيص النبات ورصد الطيور (ai cam)': byType.CAMERA_HD,
      'وحدة الردع الصوتي الترددي وفوق الصوتي (18-25 khz)': byType.SPEAKER_ACOUSTIC,
    };

    const entry = byRaw[raw.toLowerCase()] || byType[typeKey];
    if (entry) {
      return isAr ? entry.ar : entry.en;
    }

    if (raw) {
      const hasArabic = /[\u0600-\u06FF]/.test(raw);
      if (isAr && hasArabic) return raw;
      if (!isAr && !hasArabic) return raw;
    }
    return raw || typeKey || (isAr ? '\u062d\u0633\u0627\u0633' : 'Sensor');
  },

  translateAlertTitle(title) {
    if (!title) return '';
    if (this.currentLang !== 'ar') return title;

    if (title.includes('Elevated Soil Salinity at')) {
      const node = title.replace('Elevated Soil Salinity at', '').trim();
      return `\u0627\u0631\u062a\u0641\u0627\u0639 \u0645\u0644\u0648\u062d\u0629 \u0627\u0644\u062a\u0631\u0628\u0629 \u0641\u064a ${node}`;
    }
    if (title.includes('Low Soil Moisture at')) {
      const node = title.replace('Low Soil Moisture at', '').trim();
      return `\u0627\u0646\u062e\u0641\u0627\u0636 \u0631\u0637\u0648\u0628\u0629 \u0627\u0644\u062a\u0631\u0628\u0629 \u0641\u064a ${node}`;
    }
    if (title.includes('Low Moisture in')) {
      const zone = title.replace('Low Moisture in', '').trim();
      return `\u0627\u0646\u062e\u0641\u0627\u0636 \u0627\u0644\u0631\u0637\u0648\u0628\u0629 \u0641\u064a ${this.translateZone(zone)}`;
    }
    if (title.includes('Bird Detected in')) {
      const zone = title.replace('Bird Detected in', '').trim();
      return `\u0631\u0635\u062f \u0637\u064a\u0648\u0631 \u0641\u064a ${this.translateZone(zone)}`;
    }
    if (title.includes('Device Offline:')) {
      const node = title.replace('Device Offline:', '').trim();
      return `\u0627\u0644\u062c\u0647\u0627\u0632 \u063a\u064a\u0631 \u0645\u062a\u0635\u0644: ${node}`;
    }
    if (title.includes('Radar Perimeter Motion at')) {
      const node = title.replace('Radar Perimeter Motion at', '').trim();
      return `\u0631\u0635\u062f \u062d\u0631\u0643\u0629 \u0628\u0627\u0644\u0631\u0627\u062f\u0627\u0631 \u0641\u064a ${node}`;
    }
    if (title.includes('Scan Completed')) {
      return '\u0627\u0643\u062a\u0645\u0644 \u0627\u0644\u0641\u062d\u0635 \u0627\u0644\u0645\u064a\u062f\u0627\u0646\u064a \u0627\u0644\u064a\u0648\u0645\u064a';
    }
    if (title.includes('Low Moisture Alert')) {
      return '\u062a\u0646\u0628\u064a\u0647 \u0627\u0646\u062e\u0641\u0627\u0636 \u0631\u0637\u0648\u0628\u0629 \u0627\u0644\u062a\u0631\u0628\u0629';
    }
    if (title.includes('Daily Diagnostic Finished')) {
      return '\u0627\u0646\u062a\u0647\u0627\u0621 \u0627\u0644\u062a\u0634\u062e\u064a\u0635 \u0627\u0644\u0645\u064a\u062f\u0627\u0646\u064a \u0627\u0644\u064a\u0648\u0645\u064a';
    }
    if (title.includes('Sentinel Node Offline')) {
      return '\u0639\u0642\u062f\u0629 \u0627\u0644\u0645راقبة \u0627\u0644\u0645\u064a\u062f\u0627\u0646\u064aة \u063a\u064a\u0631 \u0645\u062a\u0635\u0644ة';
    }

    return title;
  },

  translateAlertDescription(desc) {
    if (!desc) return '';
    if (this.currentLang !== 'ar') return desc;

    if (desc.includes('Soil Electrical Conductivity') || desc.includes('Salinity accumulation')) {
      const match = desc.match(/(\d+\.\d+|\d+)/);
      const val = match ? match[1] : '4.25';
      return `وصلت الموصلية الكهربائية للتربة (EC) إلى ${val} mS/cm. يُنصح بتحسين التربة بالسماد العضوي وتجنب زراعة المحاصيل الحساسة للملوحة كالريحان.`;
    }
    if (desc.includes('Acoustic deterrent system') || desc.includes('Pattern B')) {
      return 'تم تشغيل نظام الردع الصوتي الترددي تلقائياً (تردد مخصص غير مسموع للبشر لإبعاد الطيور والحيوانات وحماية المحصول).';
    }
    if (desc.includes('Soil moisture dropped') || desc.includes('below the 30%')) {
      return 'أظهر مقياس التربة جفافاً نسبياً في منطقة الجذور (أقل من 30%). يُنصح بفحص النبتة بالكاميرا وسقايتها باعتدال لمدة 3 أيام.';
    }
    if (desc.includes('Daily plant health scan') || desc.includes('Early Blight 94%')) {
      return 'اكتمل مسح صحة النبات الميداني في المنطقة أ. تم تحديد بقعة اشتباه بمرض (اللفحة المبكرة 94%).';
    }
    if (desc.includes('stopped transmitting heartbeats') || desc.includes('solar power connector')) {
      return 'توقفت العقدة SN-305 في المنطقة ج عن إرسال إشارات النبض. انخفضت البطارية إلى 12%. يرجى فحص موصل اللوح الشمسي.';
    }
    if (desc.includes('HLK-LD2410C') || desc.includes('radar sensor') || desc.includes('Radar Perimeter')) {
      return 'رصد حساس رادار الموجات المليمترية HLK-LD2410C حركة كائنات حية على محيط الحقل. تم تفعيل نمط التخويف الصوتي فوراً.';
    }
    if (desc.includes('Early Blight detected')) {
      return 'تم رصد اللفحة المبكرة في المنطقة ب. يُوصى باستخدام مبيد فطري نحاسي.';
    }
    if (desc.includes('failed heartbeat verification')) {
      return 'فشلت العقدة في إرسال إشارة النبض الدورية. يرجى التحقق من اتصال الطاقة.';
    }

    return desc;
  },

  translateAlert(a) {
    if (!a) return {};
    return {
      ...a,
      title: this.translateAlertTitle(a.title),
      description: this.translateAlertDescription(a.description),
      severity_label: this.translateSeverity(a.severity),
      status_label: this.translateStatus(a.status)
    };
  },

  translateDisease(name) {
    if (!name) return '';
    if (this.currentLang === 'ar') {
      const map = {
        'Early Blight': '\u0627\u0644\u0644\u0641\u062d\u0629 \u0627\u0644\u0645\u0628\u0643\u0631\u0629 (Early Blight)',
        'Late Blight': '\u0627\u0644\u0644\u0641\u062d\u0629 \u0627\u0644\u0645\u062a\u0623\u062e\u0631\u0629 (Late Blight)',
        'Powdery Mildew': '\u0627\u0644\u0628\u064a\u0627\u0636 \u0627\u0644\u062f\u0642\u064a\u0642\u064a (Powdery Mildew)',
        'Leaf Spot': '\u062a\u0628\u0642\u0639 \u0627\u0644\u0623\u0648\u0631\u0627\u0642 (Leaf Spot)',
        'Healthy': '\u0633\u0644\u064a\u0645 / \u0646\u0628\u062a\u0629 \u0635\u062d\u064a\u0629',
        'Tomato Yellow Leaf Curl': '\u0641\u064a\u0631\u0648\u0633 \u062a\u062c\u0639\u062f \u0623\u0648\u0631\u0627\u0642 \u0627\u0644\u0637\u0645\u0627\u0637\u0645 \u0627\u0644\u0635\u0641\u0631\u0627\u0621'
      };
      return map[name] || name;
    }
    return name;
  },

  translateHealthStatus(status) {
    if (this.currentLang === 'ar') {
      if (status === 'HEALTHY') return '\u0633\u0644\u064a\u0645 / \u0644\u0627 \u062a\u0648\u062c\u062f \u0645\u0634\u0627\u0643\u0644';
      if (status === 'AT_RISK') return '\u0642\u064a\u062f \u0627\u0644\u0645\u062a\u0627\u0628\u0639\u0629 \u0627\u0644\u062f\u0642\u064a\u0642\u0629';
      return '\u064a\u062a\u0637\u0644\u0628 \u0625\u062c\u0631\u0627\u0621 \u0641\u0648\u0631\u064a';
    }
    if (status === 'HEALTHY') return 'No issues';
    if (status === 'AT_RISK') return 'Monitoring';
    return 'Requires Action';
  },

  translateRecordType(type) {
    if (this.currentLang === 'ar') {
      const map = {
        'ALERT': '\u062a\u0646\u0628\u064a\u0647',
        'SENSOR': '\u0642\u0631\u0627\u0621\u0629 \u062d\u0633\u0627\u0633',
        'PEST': '\u0631\u0635\u062f \u0622\u0641\u0627\u062a',
        'DISEASE': '\u0641\u062d\u0635 \u0635\u062d\u0629 \u0627\u0644\u0646\u0628\u0627\u062a',
        'SYSTEM': '\u0646\u0638\u0627\u0645'
      };
      return map[type] || type;
    }
    return type;
  },

};

window.I18N = I18N;
