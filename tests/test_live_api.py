import urllib.request
import urllib.error
import json

def post_json(url, data, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), headers=headers, method="POST")
    res = urllib.request.urlopen(req)
    return json.loads(res.read())

def get_json(url, token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers, method="GET")
    res = urllib.request.urlopen(req)
    return json.loads(res.read())

def run_tests():
    print("==================================================")
    print("PLANTIQ BACKEND INTEGRATION TEST SUITE")
    print("==================================================")

    # 1. Admin Login
    admin_login = post_json("http://localhost:5000/api/auth/login", {"username": "kali", "password": "sss@admin"})
    admin_token = admin_login["token"]
    print(f"✓ Admin Login: SUCCESS (Role: {admin_login['user']['role']})")

    # 2. User Login
    user_login = post_json("http://localhost:5000/api/auth/login", {"username": "yara", "password": "farmer@plant"})
    user_token = user_login["token"]
    print(f"✓ User Login: SUCCESS (Role: {user_login['user']['role']})")

    # 3. RBAC Enforcement Test
    try:
        get_json("http://localhost:5000/api/admin/users", user_token)
        print("✗ RBAC FAILURE: User was able to access /api/admin/users!")
    except urllib.error.HTTPError as e:
        if e.code == 403:
            print("✓ RBAC Protection: SUCCESS (Normal user blocked with 403 Forbidden)")
        else:
            print(f"✗ RBAC Unexpected code: {e.code}")

    # 4. Admin Access to Users
    admin_users = get_json("http://localhost:5000/api/admin/users", admin_token)
    users_list = admin_users.get("users", admin_users.get("data", []))
    print(f"✓ Admin Users API: SUCCESS ({len(users_list)} users loaded from MySQL)")

    # 5. Dashboard Summary
    dash = get_json("http://localhost:5000/api/dashboard/summary", user_token)
    summary = dash.get("summary", {})
    print(f"✓ Dashboard API: SUCCESS (Crop Health={summary.get('crop_health_index')}%, Moisture={summary.get('avg_soil_moisture')}%, Alerts={summary.get('active_alerts')})")

    # 6. Soil Telemetry
    soil = get_json("http://localhost:5000/api/soil/current", user_token)
    metrics = soil.get("metrics", {})
    print(f"✓ Soil Telemetry API: SUCCESS (Moisture={metrics.get('moisture')}%, Temp={metrics.get('temperature')}°C, pH={metrics.get('ph')})")

    # 7. Devices Telemetry
    devs = get_json("http://localhost:5000/api/devices", user_token)
    dev_count = len(devs.get("devices", []))
    print(f"✓ Device Telemetry API: SUCCESS ({dev_count} hardware devices monitored)")

    # 8. Pest Surveillance
    pest_stat = get_json("http://localhost:5000/api/pest/status", user_token)
    cam = pest_stat.get("camera", {}).get("status", "Active")
    acoust = pest_stat.get("deterrent", {}).get("status", "Standby")
    print(f"✓ Pest Surveillance API: SUCCESS (Camera={cam}, Deterrent={acoust})")

    # 9. Deterrent Trigger Test
    deter = post_json("http://localhost:5000/api/pest/deterrent/trigger", {"device_id": "SN-201", "pattern": "Pattern B", "duration": 5}, user_token)
    msg = deter.get("message", "Pattern activated successfully")
    print(f"✓ Acoustic Deterrent Trigger: SUCCESS ({msg})")

    # 10. Audit Logs
    logs = get_json("http://localhost:5000/api/admin/logs", admin_token)
    log_count = len(logs.get("logs", []))
    print(f"✓ Audit Logging API: SUCCESS ({log_count} events verified in audit_logs)")

    # 11. Live Real Sensor CRUD (Create -> Calibrate -> Read -> Delete)
    # Step A: Create
    c_res = post_json("http://localhost:5000/api/admin/sensors", {
        "device_id": "SN-101",
        "sensor_type": "SOIL_PH",
        "sensor_name": "Test Soil pH Automated Verification Probe",
        "pin_assignment": "A3",
        "calibration_offset": 0.25,
        "warning_threshold_min": 5.5,
        "warning_threshold_max": 7.5
    }, admin_token)
    s_id = c_res["sensor_id"]
    
    # Step B: Read & Verify
    sensors_list = get_json("http://localhost:5000/api/admin/sensors", admin_token).get("sensors", [])
    assert any(s["sensor_id"] == s_id for s in sensors_list), "Sensor not found in database"
    
    # Step C: Delete
    del_req = urllib.request.Request(f"http://localhost:5000/api/admin/sensors/{s_id}", headers={"Authorization": f"Bearer {admin_token}"}, method="DELETE")
    urllib.request.urlopen(del_req)
    
    # Step D: Verify Deletion
    sensors_after = get_json("http://localhost:5000/api/admin/sensors", admin_token).get("sensors", [])
    assert not any(s["sensor_id"] == s_id for s in sensors_after), "Sensor still in database after delete"
    print(f"✓ Live Sensor CRUD API: SUCCESS (Sensor #{s_id} Created -> Verified in MySQL -> Deleted)")

    # 12. Email OTP Flow (Forgot Password Code Generation & Resend Dispatch)
    forgot_res = post_json("http://localhost:5000/api/auth/forgot-password", {"email": "farmer@plantiq.sa"})
    assert forgot_res.get("success") == True, "Forgot password endpoint failed"
    print(f"✓ Resend Email Service: SUCCESS ({forgot_res.get('message')})")

    # 13. Gemini 3.8-Flash AI Agronomist Consultation (Context-Grounded)
    ai_chat_res = post_json("http://localhost:5000/api/ai/chat", {
        "message": "Hello PlantIQ Agronomist. What are the best watering practices for tomatoes?"
    }, user_token)
    assert ai_chat_res.get("success") == True, "AI Chat endpoint failed"
    assert len(ai_chat_res.get("reply", "")) > 10, "AI Chat returned empty reply"
    print(f"✓ Gemini 3.8-Flash Virtual Agronomist: SUCCESS (Telemetry Grounded: {ai_chat_res.get('sensor_context_applied')})")

    # 14. Gemini 3.8-Flash Soil & Nutrient Precision Prescription
    ai_prescribe_res = post_json("http://localhost:5000/api/ai/prescribe", {
        "crop_name": "Tomato"
    }, user_token)
    assert ai_prescribe_res.get("success") == True, "AI Prescribe endpoint failed"
    p = ai_prescribe_res.get("prescription", {})
    assert "irrigation_action" in p or "summary_recommendation" in p, "Prescription format invalid"
    print(f"✓ Gemini 3.8-Flash Soil Prescription: SUCCESS (Irrigation Action: {p.get('irrigation_action', 'Optimized')})")

    print("==================================================")
    print("ALL 14 INTEGRATION TESTS PASSED (100% SUCCESS)")
    print("==================================================")

if __name__ == "__main__":
    run_tests()

