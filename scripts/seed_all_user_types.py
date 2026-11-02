import os
import pymysql
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv

load_dotenv()

conn = pymysql.connect(
    host=os.getenv('DB_HOST', 'localhost'),
    user=os.getenv('DB_USER', 'root'),
    password=os.getenv('DB_PASS', ''),
    database=os.getenv('DB_NAME', 'plantiq_db'),
    charset='utf8mb4',
    autocommit=True
)

users_to_seed = [
    {
        'username': 'admin',
        'name': 'Administrator (إدارة المنصة)',
        'email': 'admin@plantiq.com',
        'password': 'Admin@123456',
        'role': 'ADMIN',
        'phone': '+966 50 111 2233',
        'lang': 'ar',
        'theme': 'dark'
    },
    {
        'username': 'dr_ala',
        'name': 'د. علاء إبراهيم السوري (المشرف الأكاديمي)',
        'email': 'supervisor@jazanu.edu.sa',
        'password': 'Supervisor@2027',
        'role': 'ADMIN',
        'phone': '+966 50 999 8877',
        'lang': 'ar',
        'theme': 'dark'
    },
    {
        'username': 'farmer',
        'name': 'مزارع الحقل (مستخدم رئيسي - حقول جازان)',
        'email': 'farmer@plantiq.com',
        'password': 'Farmer@123456',
        'role': 'USER',
        'phone': '+966 55 987 6543',
        'lang': 'ar',
        'theme': 'dark'
    },
    {
        'username': 'agronomist',
        'name': 'م. سارة القحطاني (استشارية وقاية النبات والتسميد)',
        'email': 'agronomist@plantiq.com',
        'password': 'Agro@123456',
        'role': 'USER',
        'phone': '+966 54 333 4455',
        'lang': 'ar',
        'theme': 'dark'
    },
    {
        'username': 'technician',
        'name': 'م. فهد الحربي (فني إنترنت الأشياء والعتاد)',
        'email': 'tech@plantiq.com',
        'password': 'Tech@123456',
        'role': 'ADMIN',
        'phone': '+966 56 777 8899',
        'lang': 'ar',
        'theme': 'dark'
    },
    {
        'username': 'evaluator',
        'name': 'لجنة التقييم والمناقشة (مقيّم تجريبي)',
        'email': 'evaluator@plantiq.com',
        'password': 'Plantiq@2027',
        'role': 'USER',
        'phone': '+966 50 000 0000',
        'lang': 'ar',
        'theme': 'dark'
    },
    {
        'username': 'yara',
        'name': 'Yara Ghazi (يارا غازي)',
        'email': 'yara.ghazi@plantiq.com',
        'password': 'farmer@plant',
        'role': 'USER',
        'phone': '+966 55 987 6543',
        'lang': 'ar',
        'theme': 'dark'
    },
    {
        'username': 'kali',
        'name': 'Administrator (Kali Dev)',
        'email': 'kali.admin@plantiq.com',
        'password': 'sss@admin',
        'role': 'ADMIN',
        'phone': '+966 50 123 4567',
        'lang': 'en',
        'theme': 'dark'
    }
]

with conn.cursor() as cursor:
    for u in users_to_seed:
        pwd_hash = generate_password_hash(u['password'])
        
        # Match by username first
        cursor.execute("SELECT user_id FROM users WHERE username = %s", (u['username'],))
        row = cursor.fetchone()
        
        if row:
            user_id = row[0]
            cursor.execute("""
                UPDATE users 
                SET name = %s, email = %s, password_hash = %s, role = %s, phone = %s,
                    status = 'ACTIVE', preferred_language = %s, preferred_theme = %s,
                    is_verified = 1, verification_code = NULL, verification_expires_at = NULL
                WHERE user_id = %s
            """, (u['name'], u['email'], pwd_hash, u['role'], u['phone'], u['lang'], u['theme'], user_id))
            print(f"[UPDATED] User '{u['username']}' ({u['email']})")
        else:
            # Check if email is used by another username
            cursor.execute("SELECT user_id, username FROM users WHERE email = %s", (u['email'],))
            email_row = cursor.fetchone()
            if email_row:
                # Disambiguate existing user's email
                cursor.execute("UPDATE users SET email = %s WHERE user_id = %s", (f"old_{email_row[1]}@plantiq.com", email_row[0]))
            
            cursor.execute("""
                INSERT INTO users 
                (username, name, email, password_hash, role, phone, status, preferred_language, preferred_theme, is_verified, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, 'ACTIVE', %s, %s, 1, NOW())
            """, (u['username'], u['name'], u['email'], pwd_hash, u['role'], u['phone'], u['lang'], u['theme']))
            print(f"[CREATED] User '{u['username']}' ({u['email']})")

conn.close()
print("\n[OK] All 8 users seeded with unique usernames and emails!")
