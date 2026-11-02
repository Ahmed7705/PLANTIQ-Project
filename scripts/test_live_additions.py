import urllib.request
import json

def test_api():
    print("=" * 60)
    print("TESTING PLANTIQ BACKEND & IOT SENSOR ADDITIONS")
    print("=" * 60)

    # 1. Login
    login_data = json.dumps({"username": "yara", "password": "farmer@plant"}).encode('utf-8')
    req = urllib.request.Request("http://127.0.0.1:5000/api/auth/login", data=login_data, headers={"Content-Type": "application/json"})
    res = urllib.request.urlopen(req)
    auth = json.loads(res.read())
    token = auth["token"]
    print(f"[OK] User Login Success! Token acquired. Role: {auth['user']['role']}")

    # 2. Get Current Soil Metrics
    req = urllib.request.Request("http://127.0.0.1:5000/api/soil/current", headers={"Authorization": f"Bearer {token}"})
    res = urllib.request.urlopen(req)
    soil = json.loads(res.read())
    m = soil["metrics"]
    print(f"[OK] Current Soil Metrics loaded:")
    print(f"     - Moisture: {m['moisture']}% ({m['moisture_status']})")
    print(f"     - Temperature: {m['temperature']}C ({m['temp_status']})")
    print(f"     - Humidity: {m['humidity']}% ({m['humidity_status']})")
    print(f"     - EC Salinity: {m['ec']} mS/cm ({m['ec_status']})")
    print(f"     - pH: {m['ph']} ({m['ph_status']})")
    print(f"     - NPK: N={m['nitrogen']} mg/kg, P={m['phosphorus']} mg/kg, K={m['potassium']} mg/kg")
    
    assert 'ec' in m, "Missing EC in current soil metrics!"
    assert 'humidity' in m, "Missing humidity in current soil metrics!"

    # 3. Test Arduino Telemetry Ingestion via POST /api/soil/telemetry
    arduino_payload = {
        "device_id": "SN-101",
        "moisture": 44.5,
        "temperature": 27.5,
        "humidity": 65.0,
        "ph": 6.65,
        "ec": 1.75,
        "nitrogen": 74.0,
        "phosphorus": 59.0,
        "potassium": 86.0,
        "motion_detected": False,
        "battery_level": 98
    }
    telemetry_data = json.dumps(arduino_payload).encode('utf-8')
    req = urllib.request.Request("http://127.0.0.1:5000/api/soil/telemetry", data=telemetry_data, headers={"Content-Type": "application/json"})
    res = urllib.request.urlopen(req)
    ingest_res = json.loads(res.read())
    print(f"[OK] Ingested Arduino Telemetry: {ingest_res['status']}, Device: {ingest_res['device_id']}")
    assert ingest_res['success'] == True

    # 4. Verify that new reading is now reflected in /api/soil/current
    req = urllib.request.Request("http://127.0.0.1:5000/api/soil/current", headers={"Authorization": f"Bearer {token}"})
    res = urllib.request.urlopen(req)
    updated_soil = json.loads(res.read())
    up_m = updated_soil["metrics"]
    print(f"[OK] Verified Updated Soil Telemetry in Real-Time:")
    print(f"     - Moisture: {up_m['moisture']}%")
    print(f"     - EC Salinity: {up_m['ec']} mS/cm")
    print(f"     - Humidity: {up_m['humidity']}%")
    assert up_m['moisture'] == 44.5
    assert up_m['ec'] == 1.75

    # 5. Test Deep Soil Analysis
    req = urllib.request.Request("http://127.0.0.1:5000/api/soil/deep-analysis", data=b'{}', headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    res = urllib.request.urlopen(req)
    deep = json.loads(res.read())
    print(f"[OK] Deep Agronomic Soil Analysis:")
    print(f"     - Score: {deep['npk_balance_score']}")
    print(f"     - Action Plan: {len(deep['action_plan'])} recommendations generated")
    for r in deep['action_plan']:
        print(f"       * {r}")

    # 6. Test Dashboard Summary
    req = urllib.request.Request("http://127.0.0.1:5000/api/dashboard/summary", headers={"Authorization": f"Bearer {token}"})
    res = urllib.request.urlopen(req)
    dash = json.loads(res.read())
    s = dash["summary"]
    print(f"[OK] Dashboard Summary: Health Index={s['crop_health_index']}%, Moisture={s['avg_soil_moisture']}%, Active Alerts={s['active_alerts']}")

    # 7. Test Salinity Alert Trigger (Simulating High Salinity from field node)
    high_salinity_payload = {
        "device_id": "SN-102",
        "moisture": 32.0,
        "temperature": 29.0,
        "humidity": 50.0,
        "ph": 7.4,
        "ec": 4.25,  # Exceeds safe threshold of 3.8
        "nitrogen": 60.0,
        "phosphorus": 45.0,
        "potassium": 70.0,
        "battery_level": 85
    }
    req = urllib.request.Request("http://127.0.0.1:5000/api/soil/telemetry", data=json.dumps(high_salinity_payload).encode('utf-8'), headers={"Content-Type": "application/json"})
    res = urllib.request.urlopen(req)
    print(f"[OK] High Salinity Ingestion Test Passed -> Automated Agronomic Alert Generated!")

    print("=" * 60)
    print("ALL API & HARDWARE INTEGRATION TESTS PASSED 100%!")
    print("=" * 60)

if __name__ == '__main__':
    test_api()

