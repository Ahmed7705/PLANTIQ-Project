import requests

BASE_URL = "http://127.0.0.1:5000/api"

# Login as admin
login_res = requests.post(f"{BASE_URL}/auth/login", json={"username": "admin", "password": "Admin@123456"})
login_data = login_res.json()
token = login_data.get("token")
print(f"Login as admin status: {login_res.status_code} | Success: {login_data.get('success')}")

# Get admin users list
headers = {"Authorization": f"Bearer {token}"}
users_res = requests.get(f"{BASE_URL}/admin/users", headers=headers)
users_data = users_res.json()
print(f"Get admin users status: {users_res.status_code}")

users = users_data.get("users", [])
print(f"\nTotal users in Admin Panel: {len(users)}")
for u in users:
    print(f" - @{u['username']:12} | Role: {u['role']:5} | Status: {u['status']:6} | Email: {u['email']}")


