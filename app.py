from flask import Flask, jsonify, request
import sqlite3
import re
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

EMAIL_REGEX = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
PHONE_REGEX = r"^\+?998\d{9}$"

# Ma'lumotlar bazasi uchun papka yaratish
os.makedirs("DataBase", exist_ok=True)

# Mahsulotlar ro'yxati
products = [
    {
        "id": 1,
        "name": "Yangi Yil Sovg'a Qutisi",
        "price": 150000,
        "description": "Ichida shokolad, o'yinchoq va yangi yil kartochkasi",
        "google_link": "https://uzum.uz/uz/product/yangi-yil-sovgasi-2104251?skuId=7528109",
        "image_url": "https://images.uzum.uz/d4a22v5v2sjo4rvht4l0/original.jpg"
    },
    {
        "id": 2,
        "name": "Aromatli Sham",
        "price": 80000,
        "description": "Uyga yangi yil ruhini keltiruvchi sham",
        "google_link": "https://birbir.uz/uz/samarqand/cat/gozallik-va-salomatlik/parfyumeriya/o/atir-181081297",
        "image_url": "https://img.birbir.uz/i/800x800-fit/files/02/e2/d034b6f84209f82900984ee8ba5a.jpg"
    }
]


# Asosiy sahifa - backend haqida ma'lumot
@app.route('/')
def home():
    return {
        "message": "Happy Market Backend API",
        "endpoints": {
            "products": "/api/products",
            "health": "/health",
            "signin": "/api/signin (POST)"
        }
    }


# Ro'yxatdan o'tish API
@app.route('/api/signin', methods=['POST'])
def signin():
    try:
        # JSON formatdagi ma'lumotlarni olish
        data = request.get_json()

        if not data:
            return jsonify({
                "success": False,
                "error": "Ma'lumot yo'q"
            }), 400

        name = data.get('name', '').strip()
        age_str = str(data.get('age', '')).strip()
        email = data.get('email', '').strip()
        phone = data.get('phone', '').strip()
        password = data.get('password', '').strip()
        confirm_password = data.get('confirm_password', '').strip()

        # Validatsiyalar
        if not name:
            return jsonify({
                "success": False,
                "error": "Ism va Familya to'ldirilishi shart!"
            }), 400

        if not re.match(r"^[a-zA-Zа-яА-ЯЁё\s]{2,30}$", name):
            return jsonify({
                "success": False,
                "error": "Ism va Familya faqat harflardan iborat bo'lishi kerak!"
            }), 400

        if not age_str.isdigit():
            return jsonify({
                "success": False,
                "error": "Yosh faqat raqam bo'lishi kerak!"
            }), 400

        age = int(age_str)
        if age <= 7:
            return jsonify({
                "success": False,
                "error": "Yosh 7 dan katta bo'lishi kerak!"
            }), 400

        if not email or not re.match(EMAIL_REGEX, email):
            return jsonify({
                "success": False,
                "error": "Noto'g'ri email!"
            }), 400

        cleaned_phone = re.sub(r"[^\d+]", "", phone)
        if not re.match(PHONE_REGEX, cleaned_phone):
            return jsonify({
                "success": False,
                "error": "Telefon +998 bilan boshlanishi kerak!"
            }), 400

        if len(password) < 6:
            return jsonify({
                "success": False,
                "error": "Parol kamida 6 ta belgidan iborat bo'lishi kerak!"
            }), 400

        if password != confirm_password:
            return jsonify({
                "success": False,
                "error": "Parollar mos kelmadi!"
            }), 400

        # Ma'lumotlar bazasiga saqlash
        conn = sqlite3.connect('DataBase/HM.db')
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL
            )
        """)

        cursor.execute("""
            INSERT INTO users (name, age, email, phone, password)
            VALUES (?, ?, ?, ?, ?)
        """, (name, age, email, cleaned_phone, password))

        conn.commit()
        conn.close()

        return jsonify({
            "success": True,
            "message": "Siz ro'yxatdan muvaffaqiyatli o'tdingiz!"
        })

    except sqlite3.IntegrityError as e:
        error_msg = str(e)
        if "email" in error_msg:
            return jsonify({
                "success": False,
                "error": "Bu email allaqachon ro'yxatdan o'tgan!"
            }), 400
        elif "phone" in error_msg:
            return jsonify({
                "success": False,
                "error": "Bu telefon raqami allaqachon ishlatilgan!"
            }), 400
        else:
            return jsonify({
                "success": False,
                "error": "Ma'lumotlar bazasi xatosi"
            }), 500

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Server xatosi: {str(e)}"
        }), 500


# Mahsulotlar API
@app.route('/api/products')
def get_products():
    return jsonify({
        "success": True,
        "products": products
    })


# Bitta mahsulot API
@app.route('/api/product/<int:product_id>')
def get_product(product_id):
    product = next((p for p in products if p["id"] == product_id), None)
    if product:
        return jsonify({
            "success": True,
            "product": product
        })
    return jsonify({
        "success": False,
        "error": "Mahsulot topilmadi"
    }), 404


# Server holati
@app.route('/health')
def health():
    return jsonify({
        "success": True,
        "status": "ok",
        "message": "Happy Market API ishlayapti!"
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port) # ⚠️ MAJBURIY Render uchun!