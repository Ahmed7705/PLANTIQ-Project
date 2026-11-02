import requests

BASE_URL = "http://127.0.0.1:5000/api/auth/login"

test_accounts = [
    ("admin", "Admin@123456", "ADMIN"),
    ("dr_ala", "Supervisor@2027", "ADMIN"),
    ("farmer", "Farmer@123456", "USER"),
    ("agronomist", "Agro@123456", "USER"),
    ("technician", "Tech@123456", "ADMIN"),
    ("evaluator", "Plantiq@2027", "USER"),
    ("yara", "farmer@plant", "USER"),
    ("kali", "sss@admin", "ADMIN")
]

print("Testing login for all accounts:")
all_passed = True
for username, password, expected_role in test_accounts:
    try:
        res = requests.post(BASE_URL, json={"username": username, "password": password}, timeout=5)
        data = res.json()
        if res.status_code == 200 and data.get("success"):
            user = data.get("user", {})
            role = user.get("role")
            print(f"[SUCCESS] {username:12} | Role: {role:5} (Matches: {role == expected_role}) | Token: {data.get('token')[:20]}...")
        else:
            print(f"[FAILED]  {username:12} | Status: {res.status_code} | Msg: {data.get('error')}")
            all_passed = False
    except Exception as e:
        print(f"[ERROR]   {username:12} | Exception: {e}")
        all_passed = False

if all_passed:
    print("\n[ALL PASSED] All 8 accounts successfully authenticated 100%!")
else:
    print("\n[WARNING] Some accounts failed authentication.")
