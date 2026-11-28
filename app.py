import os
import requests
from datetime import datetime
from flask import Flask, render_template_string, request, redirect, url_for, session, flash, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'nexus_secure_secret_key_2026')

# Vercel Read-Only File System Fix for SQLite
if os.environ.get('VERCEL'):
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:////tmp/nexus_plans.db'
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///nexus_plans.db')

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ==========================================
# 🛠️ EDITABLE CONFIGURATION
# ==========================================
SITE_CONFIG = {
    'site_name': 'DockHive',
    'site_caption': 'Master High-Income Skills & Curated Masterclasses',
    'upi_id': 'nexuspayments@oksbi',
    'upi_name': 'DockHive Digital Store',
    'telegram_support': 'https://t.me/NexusSupportBot',
    'telegram_bot_token': '',
    'telegram_chat_id': '',
    'payment_instructions': '1. Pay via UPI App or Scan QR directly to the UPI ID\n2. Copy the 12-digit UTR/Ref Number after completing payment\n3. Upload payment screenshot and UTR below for instant verification'
}

SAMPLE_NAMES = [
    "Aarav Sharma", "Rohan Verma", "Aditya Sahu", "Rahul Yadav", "Ankit Patel",
    "Kunal Mishra", "Aman Gupta", "Harsh Tiwari", "Aryan Singh", "Abhishek Thakur",
    "Vivek Shukla", "Mohit Rajput", "Saurabh Jain", "Deepak Kushwaha", "Nikhil Agrawal",
    "Akash Choudhary", "Pranav Dubey", "Shivam Rathore", "Ayush Pandey", "Rohit Soni",
    "Manish Ratre", "Gaurav Saxena", "Kartik Joshi", "Varun Mehta", "Yash Malhotra",
    "Sameer Khan", "Arjun Rawat", "Rajat Srivastava", "Devendra Patel", "Piyush Khandelwal",
    "Tushar Bansal", "Siddharth Nair", "Akhil Menon", "Vishal Reddy", "Sai Krishna",
    "Naveen Kumar", "Karthik Iyer", "Pradeep Shetty", "Ajay Gowda", "Surya Prakash",
    "Rahul Das", "Suman Roy", "Abhishek Dutta", "Arindam Ghosh", "Sourav Banerjee",
    "Anirban Mukherjee", "Debjit Bose", "Ritesh Jha", "Nitish Kumar", "Shubham Chaurasia",
    "Lokesh Parmar", "Hemant Solanki", "Chirag Shah", "Dhruv Trivedi", "Parth Desai",
    "Krunal Vyas", "Jayesh Patel", "Bhavesh Thakkar", "Rishabh Tomar", "Sumit Chauhan",
    "Pratik More", "Omkar Pawar", "Akshay Jadhav", "Sanket Patil", "Nitin Borkar",
    "Amol Deshmukh", "Ganesh Shinde", "Tejas Kulkarni", "Rohit Kamble", "Abhijit Naik",
    "Lalit Bisen", "Dinesh Markam", "Kamal Netam", "Ravi Nishad", "Mukesh Dewangan",
    "Santosh Sahu", "Vikas Baghel", "Pankaj Verma", "Ramesh Dhruw", "Yogesh Maravi",
    "Imran Siddiqui", "Faizan Ansari", "Arman Qureshi", "Zaid Sheikh", "Ayaan Mirza",
    "Danish Ali", "Rehan Khan", "Saif Ahmed", "Kabir Hussain", "Farhan Malik",
    "Devansh Kapoor", "Lakshya Oberoi", "Tanmay Gokhale", "Atharv Deshpande", "Pratyush Tripathi",
    "Raghav Bhardwaj", "Milan Parmar", "Himanshu Sahu", "Shreyansh Jain", "Anurag Chandel"
]

# 📦 ALL PLANS & CONTENT (10 Plans including Plan 10 Placeholder)
MASTER_PLANS = [
    {
        "id": 1,
        "title": "Ultimate Masterclass Pack 1",
        "price": 49,
        "videos_count": "50000+",
        "validity": "180 days",
        "image_url": "https://i.ibb.co/Fb6S1mYg/course1.jpg",
        "description": "1. 𝙔𝙊𝙐 𝘾𝘼𝙉 𝙎𝘼𝙑𝙀 𝙄𝙉 𝙂𝘼𝙇𝙇𝙀𝙍𝙔 ✅\n2. 𝙉𝙊 𝘼𝙉𝙔 𝘼𝘿𝙎 ❌\n3. 𝙃𝙄𝙂𝙃 𝙌𝙐𝘼𝙇𝙄𝙏𝙔 𝙑𝙄𝘿𝙀𝙊𝙎 😍\n4. 𝙉𝙀𝙒 𝙑𝙄𝘿𝙀𝙊𝙎 𝙐𝙋𝙇𝙊𝘼𝘿𝙀𝘿 𝙀𝙑𝙀𝙍𝙔 𝙎𝙐𝙉𝘿𝘼𝙔 ✅",
        "demo_videos": [
            "https://videotourl.com/videos/1791607740001-dfef0130-88bb-4ca0-948d-b857ba8fc867.mp4",
            "https://videotourl.com/videos/1791607674607-203922d8-e261-4085-90fc-4be2fd62a6fb.mp4",
            "https://videotourl.com/videos/1791607662133-116f8c11-861a-4d4c-94a4-411fbd79a4f4.mp4",
            "https://videotourl.com/videos/1791607553470-a87b7709-29e5-449b-89d2-49ce97c8e367.mp4",
            "https://videotourl.com/videos/1791607607288-b1cc3341-7d49-473e-8544-840992806dab.mp4",
            "https://videotourl.com/videos/1791607585444-8a7d8e39-2917-4d23-949e-c048fcbacb2f.mp4",
            "https://videotourl.com/videos/1791607617748-9c8da0dd-313e-4a4d-862b-7ccf034383b7.mp4"
        ]
    },
    {
        "id": 2,
        "title": "Exclusive Video Bundle 2",
        "price": 49,
        "videos_count": "45000+",
        "validity": "180 days",
        "image_url": "https://i.ibb.co/ZRqKVvRQ/course2.jpg",
        "description": "1. 𝙔𝙊𝙐 𝘾𝘼𝙉 𝙎𝘼𝙑𝙀 𝙄𝙉 𝙂𝘼𝙇𝙇𝙀𝙍𝙔 ✅\n2. 𝙉𝙊 𝘼𝙉𝙔 𝘼𝘿𝙎 ❌\n3. 𝙃𝙄𝙂𝙃 𝙌𝙐𝘼𝙇𝙄𝙏𝙔 𝙑𝙄𝘿𝙀𝙊𝙎 😍\n4. 𝙉𝙀𝙒 𝙑𝙄𝘿𝙀𝙊𝙎 𝙐𝙋𝙇𝙊𝘼𝘿𝙀𝘿 𝙀𝙑𝙀𝙍𝙔 𝙎𝙐𝙉𝘿𝘼𝙔 ✅",
        "demo_videos": [
            "https://videotourl.com/videos/1791609530271-d1845e11-78bd-4465-a0e3-3e0dd57fb424.mp4",
            "https://videotourl.com/videos/1791610410648-c50ab2d2-b1b2-4998-8f5f-43a5f719b603.mp4",
            "https://videotourl.com/videos/1791609652325-1646ca32-e73f-4a5a-9874-a0f4e401c6bb.mp4",
            "https://videotourl.com/videos/1791609624603-358124e2-dbc4-43b2-9772-e18c1df57397.mp4",
            "https://videotourl.com/videos/1791609569957-a7ce2e8a-e185-4dc6-893c-298a2d9c1b4c.mp4"
        ]
    },
    {
        "id": 3,
        "title": "Premium Creator Pack 3",
        "price": 49,
        "videos_count": "70000+",
        "validity": "180 days",
        "image_url": "https://i.ibb.co/21H7BGM2/course3.jpg",
        "description": "1. 𝙔𝙊𝙐 𝘾𝘼𝙉 𝙎𝘼𝙑𝙀 𝙄𝙉 𝙂𝘼𝙇𝙇𝙀𝙍𝙔 ✅\n2. 𝙉𝙊 𝘼𝙉𝙔 𝘼𝘿𝙎 ❌\n3. 𝙃𝙄𝙂𝙃 𝙌𝙐𝘼𝙇𝙄𝙏𝙔 𝙑𝙄𝘿𝙀𝙊𝙎 😍\n4. 𝙉𝙀𝙒 𝙑𝙄𝘿𝙀𝙊𝙎 𝙐𝙋𝙇𝙊𝘼𝘿𝙀𝘿 𝙀𝙑𝙀𝙍𝙔 𝙎𝙐𝙉𝘿𝘼𝙔 ✅",
        "demo_videos": [
            "https://videotourl.com/videos/1791598226633-9d219b40-bf0b-4774-b493-6449c47d5ef1.mp4",
            "https://videotourl.com/videos/1791598035486-79178a34-a631-49d2-870e-ff3425f1c058.mp4",
            "https://videotourl.com/videos/1791611314862-1e0e5b81-0a04-436a-9749-4f5e9115404f.mp4",
            "https://videotourl.com/videos/1791598059935-f6722923-e315-4b97-aaeb-e7b0af379f2b.mp4",
            "https://videotourl.com/videos/1791598126801-a117ace0-e399-46e6-b697-0d3da6efeedd.mp4",
            "https://videotourl.com/videos/1791598104865-7bca6c3f-db24-465d-9688-d153131af1e5.mp4",
            "https://videotourl.com/videos/1791598207010-15f8101c-d87e-4e83-bd6a-43a333204662.mp4"
        ]
    },
    {
        "id": 4,
        "title": "Pro Video Collection 4",
        "price": 69,
        "videos_count": "40000+",
        "validity": "180 days",
        "image_url": "https://i.ibb.co/QF2v05qK/course4.jpg",
        "description": "1. 𝙔𝙊𝙐 𝘾𝘼𝙉 𝙎𝘼𝙑𝙀 𝙄𝙉 𝙂𝘼𝙇𝙇𝙀𝙍𝙔 ✅\n2. 𝙉𝙊 𝘼𝙉𝙔 𝘼𝘿𝙎 ❌\n3. 𝙃𝙄𝙂𝙃 𝙌𝙐𝘼𝙇𝙄𝙏𝙔 𝙑𝙄𝘿𝙀𝙊𝙎 😍\n4. 𝙉𝙀𝙒 𝙑𝙄𝘿𝙀𝙊𝙎 𝙐𝙋𝙇𝙊𝘼𝘿𝙀𝘿 𝙀𝙑𝙀𝙍𝙔 𝙎𝙐𝙉𝘿𝘼𝙔 ✅",
        "demo_videos": [
            "https://videotourl.com/videos/1791598317965-12b2368c-6035-4e43-b708-df28bcd246b6.mp4",
            "https://videotourl.com/videos/1791609986226-0b727823-bf05-42b7-80e8-c949f04b95ab.mp4",
            "https://videotourl.com/videos/1791598333066-6d6fc74f-945c-4641-99d1-d862e59790d4.mp4",
            "https://videotourl.com/videos/1791598348006-882fbe39-db59-4bb7-8636-1c2645fb93c0.mp4",
            "https://videotourl.com/videos/1791611260635-789f7a13-25cd-4204-8ffc-455168319040.mp4",
            "https://videotourl.com/videos/1791598360862-d0ddd962-c4e7-4c98-a860-d360bf6779f8.mp4",
            "https://videotourl.com/videos/1791601968259-cb7b49a5-a8c5-45f9-9156-e08f71b052d0.mp4",
            "https://videotourl.com/videos/1791598382840-4245fa8e-38f8-4737-8bb9-a2b8641a3d0f.mp4",
            "https://videotourl.com/videos/1791598397313-ff9dd5ef-d489-4715-a2ca-a71c8923f162.mp4"
        ]
    },
    {
        "id": 5,
        "title": "Advanced Media Pack 5",
        "price": 58,
        "videos_count": "30000+",
        "validity": "180 days",
        "image_url": "https://i.ibb.co/5X0hc5dd/course5.jpg",
        "description": "1. 𝙔𝙊𝙐 𝘾𝘼𝙉 𝙎𝘼𝙑𝙀 𝙄𝙉 𝙂𝘼𝙇𝙇𝙀𝙍𝙔 ✅\n2. 𝙉𝙊 𝘼𝙉𝙔 𝘼𝘿𝙎 ❌\n3. 𝙃𝙄𝙂𝙃 𝙌𝙐𝘼𝙇𝙄𝙏𝙔 𝙑𝙄𝘿𝙀𝙊𝙎 😍\n4. 𝙉𝙀𝙒 𝙑𝙄𝘿𝙀𝙊𝙎 𝙐𝙋𝙇𝙊𝘼𝘿𝙀𝘿 𝙀𝙑𝙀𝙍𝙔 𝙎𝙐𝙉𝘿𝘼𝙔 ✅",
        "demo_videos": [
            "https://videotourl.com/videos/1791609855846-9b6bac98-1fcf-4d60-b612-3e5abaf6be7e.mp4",
            "https://videotourl.com/videos/1791614058029-1220e2df-44c4-467d-bbd7-755af32ada0c.mp4"
        ]
    },
    {
        "id": 6,
        "title": "Starter Creators Pack 6",
        "price": 39,
        "videos_count": "56000+",
        "validity": "180 days",
        "image_url": "https://i.ibb.co/HLw36KQ4/course6.jpg",
        "description": "1. 𝙔𝙊𝙐 𝘾𝘼𝙉 𝙎𝘼𝙑𝙀 𝙄𝙉 𝙂𝘼𝙇𝙇𝙀𝙍𝙔 ✅\n2. 𝙉𝙊 𝘼𝙉𝙔 𝘼𝘿𝙎 ❌\n3. 𝙃𝙄𝙂𝙃 𝙌𝙐𝘼𝙇𝙄𝙏𝙔 𝙑𝙄𝘿𝙀𝙊𝙎 😍\n4. 𝙉𝙀𝙒 𝙑𝙄𝘿𝙀𝙊𝙎 𝙐𝙋𝙇𝙊𝘼𝘿𝙀𝘿 𝙀𝙑𝙀𝙍𝙔 𝙎𝙐𝙉𝘿𝘼𝙔 ✅",
        "demo_videos": [
            "https://videotourl.com/videos/1791611037316-4db456f2-f82c-4468-9f48-381341ed6e55.mp4",
            "https://videotourl.com/videos/1791611085614-c863517b-d989-4d6f-b6ef-d23db0b73f5a.mp4",
            "https://videotourl.com/videos/1791611220352-ba6538bc-4db1-401e-81f7-88c53824e27f.mp4",
            "https://videotourl.com/videos/1791609479203-02acf86c-6132-4bc2-8041-9f43ab529748.mp4",
            "https://videotourl.com/videos/1791611168222-86d679dd-8a24-46fb-8b06-d59cc97e84c2.mp4",
            "https://videotourl.com/videos/1791611005214-c25159ac-d514-4eff-8061-a25465ff6eba.mp4"
        ]
    },
    {
        "id": 7,
        "title": "Mega Creator Bundle 7",
        "price": 49,
        "videos_count": "67000+",
        "validity": "180 days",
        "image_url": "https://i.ibb.co/9kKCd6ZF/course7.jpg",
        "description": "1. 𝙔𝙊𝙐 𝘾𝘼𝙉 𝙎𝘼𝙑𝙀 𝙄𝙉 𝙂𝘼𝙇𝙇𝙀𝙍𝙔 ✅\n2. 𝙉𝙊 𝘼𝙉𝙔 𝘼𝘿𝙎 ❌\n3. 𝙃𝙄𝙂𝙃 𝙌𝙐𝘼𝙇𝙄𝙏𝙔 𝙑𝙄𝘿𝙀𝙊𝙎 😍\n4. 𝙉𝙀𝙒 𝙑𝙄𝘿𝙀𝙊𝙎 𝙐𝙋𝙇𝙊𝘼𝘿𝙀𝘿 𝙀𝙑𝙀𝙍𝙔 𝙎𝙐𝙉𝘿𝘼𝙔 ✅",
        "demo_videos": [
            "https://videotourl.com/videos/1791611423923-36dbbbf3-84c1-4754-a7e4-dc05798eaa03.mp4",
            "https://videotourl.com/videos/1791611350514-052fe889-5ac7-4446-91ef-2f928070e131.mp4",
            "https://videotourl.com/videos/1791609591492-b5b0f616-27c5-436f-9aa9-e70720337677.mp4",
            "https://videotourl.com/videos/1791609952353-7ee9382f-6db6-4c43-86ed-c8f418a3282c.mp4",
            "https://videotourl.com/videos/1791609450717-98fd3d4d-533c-46fc-a290-9f9f937b6721.mp4"
        ]
    },
    {
        "id": 8,
        "title": "Elite Video Library 8",
        "price": 49,
        "videos_count": "18000+",
        "validity": "180 days",
        "image_url": "https://i.ibb.co/C5KZBm7f/course8.jpg",
        "description": "1. 𝙔𝙊𝙐 𝘾𝘼𝙉 𝙎𝘼𝙑𝙀 𝙄𝙉 𝙂𝘼𝙇𝙇𝙀𝙍𝙔 ✅\n2. 𝙉𝙊 𝘼𝙉𝙔 𝘼𝘿𝙎 ❌\n3. 𝙃𝙄𝙂𝙃 𝙌𝙐𝘼𝙇𝙄𝙏𝙔 𝙑𝙄𝘿𝙀𝙊𝙎 😍",
        "demo_videos": [
            "https://videotourl.com/videos/1791611713436-2f106a4b-9ee1-4d9b-8e06-c30a0fe309e7.mp4",
            "https://videotourl.com/videos/1791611779829-f05b75a9-65c7-441d-ad89-5d5f15301b01.mp4"
        ]
    },
    {
        "id": 9,
        "title": "Super Viral Pack 9",
        "price": 69,
        "videos_count": "70000+",
        "validity": "180 days",
        "image_url": "https://i.ibb.co/qFhKnzcH/course9.jpg",
        "description": "1. 𝙔𝙊𝙐 𝘾𝘼𝙉 𝙎𝘼𝙑𝙀 𝙄𝙉 𝙂𝘼𝙇𝙇𝙀𝙍𝙔 ✅\n2. 𝙉𝙊 𝘼𝙉𝙔 𝘼𝘿𝙎 ❌\n3. 𝙃𝙄𝙂𝙃 𝙌𝙐𝘼𝙇𝙄𝙏𝙔 𝙑𝙄𝘿𝙀𝙊𝙎 😍\n4. 𝙉𝙀𝙒 𝙑𝙄𝘿𝙀𝙊𝙎 𝙐𝙋𝙇𝙊𝘼𝘿𝙀𝘿 𝙀𝙑𝙀𝙍𝙔 𝙁𝙍𝙄𝘿𝘼𝙔 ✅.",
        "demo_videos": [
            "https://videotourl.com/videos/1791611593469-187437c5-8f84-41c6-afa1-3d61feb9ff72.mp4",
            "https://videotourl.com/videos/1791611552865-c2cf6f7d-1544-4c34-9bdb-5e5fb2092584.mp4"
        ]
    },
    {
        "id": 10,
        "title": "Plan 10 Placeholder",
        "price": 99,
        "videos_count": "10000+",
        "validity": "180 days",
        "image_url": "https://i.ibb.co/5X0hc5dd/logo.png",
        "description": "1. 𝙔𝙊𝙐 𝘾𝘼𝙉 𝙎𝘼𝙑𝙀 𝙄𝙉 𝙂𝘼𝙇𝙇𝙀𝙍𝙔 ✅\n2. 𝙉𝙊 𝘼𝙉𝙔 𝘼𝘿𝙎 ❌\n3. 𝙃𝙄𝙂𝙃 𝙌𝙐𝘼𝙇𝙄𝙏𝙔 𝙑𝙄𝘿𝙀𝙊𝙎 😍",
        "demo_videos": [
            "https://www.w3schools.com/html/mov_bbb.mp4"
        ]
    }
]
# ==========================================

# --- DATABASE MODELS ---
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.String(50), unique=True, nullable=False)
    plan_name = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    utr = db.Column(db.String(50), nullable=False)
    screenshot = db.Column(db.String(500), nullable=True)
    status = db.Column(db.String(20), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Analytics(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    total_visits = db.Column(db.Integer, default=0)

with app.app_context():
    db.create_all()
    if not Admin.query.filter_by(username='arushdev').first():
        hashed_pw = generate_password_hash('arush300')
        db.session.add(Admin(username='arushdev', password_hash=hashed_pw))
    if not Analytics.query.first():
        db.session.add(Analytics(total_visits=1))
    db.session.commit()

def send_telegram_notification(order_info):
    token = SITE_CONFIG['telegram_bot_token'].strip()
    chat_id = SITE_CONFIG['telegram_chat_id'].strip()
    if token and chat_id:
        message = (
            f"🚨 *New Payment Submission!* 🚨\n\n"
            f"🆔 *Order ID:* `{order_info['order_id']}`\n"
            f"📦 *Plan:* {order_info['plan_name']}\n"
            f"💰 *Amount:* ₹{order_info['amount']}\n"
            f"🔢 *UTR Number:* `{order_info['utr']}`\n"
            f"⏳ *Status:* Pending Verification"
        )
        try:
            requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id": chat_id, "text": message, "parse_mode": "Markdown"}, timeout=5)
        except Exception as e:
            print("Telegram error:", e)

# --- ROUTES ---
@app.route('/')
def index():
    analytics = Analytics.query.first()
    if analytics:
        analytics.total_visits += 1
        db.session.commit()
    
    processed_plans = []
    for p in MASTER_PLANS:
        p_copy = p.copy()
        p_copy['original_price'] = round(p['price'] * 1.80)
        processed_plans.append(p_copy)
        
    return render_template_string(INDEX_HTML, config=SITE_CONFIG, plans=processed_plans, sample_names=SAMPLE_NAMES)

@app.route('/plan/<int:plan_id>')
def plan_page(plan_id):
    plan = next((p for p in MASTER_PLANS if p['id'] == plan_id), None)
    if not plan:
        return redirect(url_for('index'))
    
    plan_copy = plan.copy()
    plan_copy['original_price'] = round(plan['price'] * 1.80)
    return render_template_string(DEMO_HTML, config=SITE_CONFIG, plan=plan_copy)

@app.route('/payment/<int:plan_id>', methods=['GET', 'POST'])
def payment_page(plan_id):
    plan = next((p for p in MASTER_PLANS if p['id'] == plan_id), None)
    if not plan:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        utr = request.form.get('utr', '').strip()
        if not utr or len(utr) < 8:
            flash('Please enter a valid UTR / Transaction Reference Number.', 'error')
            return redirect(url_for('payment_page', plan_id=plan_id))
        
        order_id = 'DOCKHIVE-' + datetime.utcnow().strftime('%Y%m%d%H%M%S') + '-' + str(plan['id'])
        screenshot_filename = None
        if 'screenshot' in request.files:
            file = request.files['screenshot']
            if file and file.filename != '':
                upload_folder = os.path.join('/tmp', 'uploads') if os.environ.get('VERCEL') else os.path.join('static', 'uploads')
                os.makedirs(upload_folder, exist_ok=True)
                filename = f"{order_id}_{file.filename}"
                file.save(os.path.join(upload_folder, filename))
                screenshot_filename = filename

        new_order = Order(
            order_id=order_id,
            plan_name=plan['title'],
            amount=plan['price'],
            utr=utr,
            screenshot=screenshot_filename,
            status='Pending'
        )
        db.session.add(new_order)
        db.session.commit()
        
        send_telegram_notification({'order_id': order_id, 'plan_name': plan['title'], 'amount': plan['price'], 'utr': utr})
        return redirect(url_for('payment_success', order_id=order_id))
    
    return render_template_string(PAYMENT_HTML, config=SITE_CONFIG, plan=plan)

@app.route('/success/<order_id>')
def payment_success(order_id):
    order = Order.query.filter_by(order_id=order_id).first_or_404()
    return render_template_string(SUCCESS_HTML, config=SITE_CONFIG, order=order)

@app.route('/static/uploads/<filename>')
def uploaded_file(filename):
    if os.environ.get('VERCEL'):
        return send_from_directory('/tmp/uploads', filename)
    else:
        return send_from_directory('static/uploads', filename)

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        admin = Admin.query.filter_by(username=username).first()
        if admin and check_password_hash(admin.password_hash, password):
            session['admin_logged'] = True
            return redirect(url_for('admin_dashboard'))
        flash('Invalid username or password!', 'error')
    return render_template_string(ADMIN_LOGIN_HTML, config=SITE_CONFIG)

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged', None)
    return redirect(url_for('admin_login'))

@app.route('/admin')
def admin_dashboard():
    if not session.get('admin_logged'):
        return redirect(url_for('admin_login'))
    orders = Order.query.order_by(Order.created_at.desc()).all()
    analytics = Analytics.query.first()
    stats = {
        'visits': analytics.total_visits if analytics else 0,
        'pending': sum(1 for o in orders if o.status == 'Pending'),
        'approved': sum(1 for o in orders if o.status == 'Approved'),
        'revenue': sum(o.amount for o in orders if o.status == 'Approved')
    }
    return render_template_string(ADMIN_DASHBOARD_HTML, config=SITE_CONFIG, orders=orders, stats=stats)

@app.route('/admin/order/status/<int:order_id>/<status>')
def admin_order_status(order_id, status):
    if not session.get('admin_logged'):
        return redirect(url_for('admin_login'))
    order = Order.query.get_or_404(order_id)
    if status in ['Pending', 'Approved', 'Rejected']:
        order.status = status
        db.session.commit()
    return redirect(url_for('admin_dashboard'))

# --- SHARED VERIFIED BADGE & BASE TEMPLATE ---
VERIFIED_TICK_SVG = """
<svg class="inline-block w-5 h-5 sm:w-6 sm:h-6 text-sky-400 shrink-0 align-middle" viewBox="0 0 24 24" fill="currentColor" aria-label="Verified">
  <path d="M22.5 12.5c0-1.58-.875-2.95-2.148-3.6.154-.435.238-.905.238-1.4 0-2.21-1.71-3.998-3.818-3.998-.47 0-.92.084-1.336.25C14.818 2.415 13.51 1.5 12 1.5s-2.816.917-3.437 2.25c-.415-.165-.866-.25-1.336-.25-2.11 0-3.818 1.79-3.818 4 0 .494.083.964.237 1.4-1.272.65-2.147 2.018-2.147 3.6 0 1.495.782 2.798 1.942 3.486-.02.17-.032.34-.032.514 0 2.21 1.708 4 3.818 4 .47 0 .92-.086 1.335-.25.62 1.334 1.926 2.248 3.437 2.248 1.512 0 2.818-.914 3.439-2.248.416.163.865.248 1.336.248 2.11 0 3.818-1.79 3.818-4 0-.174-.012-.344-.033-.513 1.158-.687 1.943-1.99 1.943-3.484zm-6.616-3.334l-4.334 6.5c-.145.217-.382.334-.625.334-.143 0-.288-.04-.416-.126l-.115-.094-2.415-2.415c-.293-.293-.293-.768 0-1.06s.768-.294 1.06 0l1.77 1.767 3.825-5.74c.23-.345.696-.436 1.04-.207.346.23.44.696.21 1.04z"/>
</svg>
"""

BASE_HEAD = """
<!DOCTYPE html>
<html lang="en" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>{{ config.site_name }}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        html, body { background-color: #070112; color: #f3f4f6; font-family: system-ui, -apple-system, sans-serif; overflow-x: hidden; touch-action: manipulation; }
        .glass-card { background: rgba(19, 5, 42, 0.88); backdrop-filter: blur(14px); border: 1px solid rgba(168, 85, 247, 0.25); box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.4); }

        @keyframes continuousShine {
            0% { transform: translateX(-160%) rotate(25deg); }
            100% { transform: translateX(260%) rotate(25deg); }
        }
        .shiny-btn, .shiny-red-btn { position: relative; overflow: hidden; }
        .shiny-btn::after, .shiny-red-btn::after {
            content: '';
            position: absolute;
            top: -50%;
            left: -50%;
            width: 50%;
            height: 200%;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.35), transparent);
            animation: continuousShine 3.2s linear infinite;
            pointer-events: none;
        }
        .shiny-btn { background: linear-gradient(135deg, #9333ea 0%, #4f46e5 100%); }
        .shiny-red-btn { background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%); }

        .btn-bold {
            font-weight: 800;
            letter-spacing: 0.025em;
            border-radius: 0.875rem;
            transition: transform 0.16s ease, box-shadow 0.2s ease, filter 0.2s ease;
        }
        .btn-bold:hover { transform: translateY(-1px); filter: brightness(1.06); }
        .btn-bold:active { transform: scale(0.98); }

        @keyframes subtleShake {
            0%, 100% { transform: translateX(0); }
            20%, 60% { transform: translateX(-3px); }
            40%, 80% { transform: translateX(3px); }
        }
        .animate-shake { animation: subtleShake 2.4s ease-in-out infinite; }

        @keyframes popFadeIn {
            from { opacity: 0; transform: scale(0.96); }
            to { opacity: 1; transform: scale(1); }
        }
        .pop-animate { animation: popFadeIn 0.22s ease-out forwards; }
    </style>
</head>
<body class="min-h-screen flex flex-col antialiased selection:bg-purple-500 selection:text-white">
    <header class="glass-card sticky top-0 z-40 border-b border-purple-900/60">
        <div class="max-w-7xl mx-auto px-4 py-3.5 flex items-center justify-between gap-2">
            <a href="/" class="flex items-center gap-1.5 min-w-0">
                <span class="text-xl md:text-2xl font-black bg-gradient-to-r from-purple-400 via-indigo-300 to-blue-400 bg-clip-text text-transparent tracking-tight truncate">{{ config.site_name }}</span>
                """ + VERIFIED_TICK_SVG + """
            </a>
            <a href="/admin/login" class="btn-bold px-4 py-2.5 text-xs md:text-sm bg-purple-600/90 hover:bg-purple-600 text-white shadow-lg border border-purple-400/30 flex items-center gap-1.5 shrink-0">
                <i class="fa-solid fa-lock text-xs"></i> Admin
            </a>
        </div>
    </header>
    <main class="flex-grow">{% block content %}{% endblock %}</main>
    <a href="{{ config.telegram_support }}" target="_blank" aria-label="Telegram Support" class="fixed bottom-5 right-5 z-40 bg-blue-600 hover:bg-blue-500 text-white w-12 h-12 md:w-14 md:h-14 rounded-full flex items-center justify-center text-xl md:text-2xl shadow-2xl transition transform hover:scale-105 active:scale-95 border border-blue-400/40">
        <i class="fa-brands fa-telegram"></i>
    </a>
    <footer class="glass-card border-t border-purple-900/60 py-8 mt-16 text-center text-xs md:text-sm text-purple-300/60 px-4">
        <p>&copy; 2026 {{ config.site_name }}. All rights reserved.</p>
    </footer>

    <!-- 18+ Age Verification Popup -->
    <div id="age-gate-backdrop" class="fixed inset-0 z-50 hidden bg-black/85 backdrop-blur-md flex items-center justify-center p-4">
        <div id="age-gate-card" class="glass-card max-w-md w-full rounded-3xl p-6 sm:p-8 border border-purple-500/50 text-center space-y-5 shadow-2xl pop-animate">
            <div class="w-14 h-14 mx-auto rounded-2xl bg-purple-900/60 border border-purple-400/30 flex items-center justify-center text-purple-300 text-2xl font-black">
                18+
            </div>
            <h2 class="text-2xl sm:text-3xl font-black text-white tracking-tight">ARE YOU 18+?</h2>
            <p class="text-xs sm:text-sm text-purple-200/75 leading-relaxed">
                Please confirm your age before continuing to {{ config.site_name }}.
            </p>
            <div id="age-gate-buttons" class="flex flex-col sm:flex-row gap-3 pt-1">
                <button type="button" onclick="confirmAge(true)" class="btn-bold w-full sm:flex-1 py-3.5 px-5 bg-emerald-600 hover:bg-emerald-500 text-white text-xs sm:text-sm border border-emerald-400/40 shadow-lg">
                    YES, I'M 18+
                </button>
                <button type="button" onclick="confirmAge(false)" class="btn-bold w-full sm:flex-1 py-3.5 px-5 bg-red-600 hover:bg-red-500 text-white text-xs sm:text-sm border border-red-400/40 shadow-lg">
                    NO, I'M UNDER 18
                </button>
            </div>
            <div id="under-18-block" class="hidden p-4 rounded-2xl bg-red-950/70 border border-red-500/40 text-red-200 text-sm font-bold">
                This website is not for under 18.
            </div>
        </div>
    </div>

    <script>
    (function() {
        const AGE_KEY = 'dockhive_age_verified_18';
        function showAgeGate(isBlocked) {
            const backdrop = document.getElementById('age-gate-backdrop');
            const btns = document.getElementById('age-gate-buttons');
            const msg = document.getElementById('under-18-block');
            if (!backdrop) return;
            backdrop.classList.remove('hidden');
            if (isBlocked) {
                if (btns) btns.classList.add('hidden');
                if (msg) msg.classList.remove('hidden');
            }
        }
        window.confirmAge = function(isAdult) {
            if (isAdult) {
                localStorage.setItem(AGE_KEY, 'yes');
                document.getElementById('age-gate-backdrop').classList.add('hidden');
            } else {
                localStorage.setItem(AGE_KEY, 'no');
                showAgeGate(true);
            }
        };
        document.addEventListener('DOMContentLoaded', function() {
            const saved = localStorage.getItem(AGE_KEY);
            if (saved === 'no') {
                showAgeGate(true);
            } else if (saved !== 'yes') {
                showAgeGate(false);
            }
        });
    })();
    </script>
</body>
</html>
"""

INDEX_HTML = BASE_HEAD.replace('{% block content %}{% endblock %}', """
<section class="py-10 md:py-14 px-4 text-center">
    <div class="max-w-4xl mx-auto space-y-3">
        <span class="inline-flex items-center gap-1.5 px-4 py-1.5 rounded-full text-xs font-bold uppercase tracking-wider bg-purple-950 text-purple-300 border border-purple-500/40 shadow-inner">
            <i class="fa-solid fa-bolt text-amber-400"></i> Premium Learning Platform
        </span>
        <div class="flex items-center justify-center gap-2 px-2">
            <h1 class="text-3xl sm:text-4xl md:text-6xl font-black tracking-tight bg-gradient-to-r from-white via-purple-200 to-blue-300 bg-clip-text text-transparent">
                {{ config.site_name }}
            </h1>
            """ + VERIFIED_TICK_SVG + """
        </div>
        <p class="text-sm md:text-base text-purple-200/70 max-w-2xl mx-auto px-4">
            {{ config.site_caption }}
        </p>

        <!-- Sample / Demo Purchase Notification Slider -->
        <div class="max-w-xl mx-auto pt-2">
            <div id="sample-order-slider" class="glass-card rounded-2xl px-4 py-3 border border-purple-500/35 flex flex-col sm:flex-row items-center justify-between gap-2 text-left transition-opacity duration-300">
                <div class="flex items-center gap-2.5 min-w-0">
                    <span class="w-2.5 h-2.5 rounded-full bg-emerald-400 shrink-0"></span>
                    <p id="sample-order-text" class="text-xs sm:text-sm font-semibold text-white truncate">
                        Loading sample activity...
                    </p>
                </div>
                <span class="text-[10px] uppercase tracking-wider font-extrabold px-2.5 py-1 rounded-full bg-purple-900/80 text-purple-200 border border-purple-400/30 shrink-0">
                    Sample / Demo Notification
                </span>
            </div>
        </div>
    </div>
</section>

<section class="max-w-7xl mx-auto px-4 pb-20">
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 md:gap-8">
        {% for plan in plans %}
        <div class="glass-card rounded-3xl overflow-hidden border border-purple-500/30 hover:border-purple-400 transition-colors duration-200 flex flex-col group shadow-2xl">
            <!-- Image Frame with 70% OFF Badge -->
            <div class="relative w-full h-56 sm:h-60 bg-black/90 flex items-center justify-center p-3 overflow-hidden border-b border-purple-950">
                <img src="{{ plan.image_url }}" alt="{{ plan.title }}" loading="lazy" class="w-full h-full object-contain group-hover:scale-105 transition-transform duration-300 drop-shadow-md" onerror="this.src='https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=600'">
                
                <div class="absolute top-3 left-3 bg-gradient-to-r from-amber-500 to-orange-600 text-white text-[10px] font-black uppercase px-2.5 py-1 rounded-lg shadow-lg tracking-wider flex items-center gap-1 border border-amber-400/40">
                    <i class="fa-solid fa-tag"></i> 70% OFF
                </div>

                <div class="absolute top-3 right-3 bg-purple-950/90 backdrop-blur-md px-3 py-1 rounded-full text-xs font-semibold text-purple-200 border border-purple-500/40">
                    <i class="fa-solid fa-video text-purple-400 mr-1"></i> {{ plan.videos_count }}
                </div>
            </div>

            <!-- Content Area -->
            <div class="p-5 sm:p-6 flex flex-col flex-grow">
                <h3 class="text-lg sm:text-xl font-black text-white group-hover:text-purple-300 transition-colors line-clamp-1">{{ plan.title }}</h3>
                <div class="mt-2 text-xs sm:text-sm text-purple-200/70 flex-grow line-clamp-3 leading-relaxed whitespace-pre-line">{{ plan.description }}</div>
                
                <!-- Telegram Channel Info Box -->
                <div class="mt-3 p-2.5 rounded-xl bg-blue-950/50 border border-blue-500/30 text-[11px] text-blue-200 flex items-center gap-2">
                    <i class="fa-brands fa-telegram text-blue-400 text-base shrink-0"></i>
                    <span>You will get the Telegram channel link where all premium videos will be available.</span>
                </div>

                <!-- Pricing Section -->
                <div class="mt-4 mb-4 flex items-center justify-between border-t border-purple-900/40 pt-3">
                    <div>
                        <span class="text-[10px] text-purple-400 font-bold uppercase tracking-wider block">Special Price</span>
                        <div class="flex items-center gap-2 mt-0.5">
                            <span class="text-2xl font-black text-white">₹{{ plan.price }}</span>
                            <span class="text-xs text-purple-400/60 line-through font-semibold">₹{{ plan.original_price }}</span>
                        </div>
                    </div>
                    <span class="px-2.5 py-1 rounded-lg bg-emerald-950/80 text-emerald-400 text-xs font-bold border border-emerald-500/30">
                        Validity: {{ plan.validity }}
                    </span>
                </div>

                <!-- Stacked Buttons with Shining Animation -->
                <div class="flex flex-col gap-2.5 mt-auto">
                    <a href="/plan/{{ plan.id }}" class="btn-bold w-full py-3.5 px-4 shiny-red-btn text-white text-center text-xs sm:text-sm shadow-lg flex items-center justify-center gap-2 tracking-wide border border-red-500/40">
                        <i class="fa-solid fa-circle-play text-sm"></i> VIEW DEMO & DETAILS
                    </a>
                    <a href="/payment/{{ plan.id }}" class="btn-bold w-full py-3.5 px-4 shiny-btn text-white text-center text-xs sm:text-sm shadow-lg flex items-center justify-center gap-2 tracking-wide border border-purple-400/40">
                        <i class="fa-solid fa-bolt text-amber-300 text-sm"></i> BUY NOW (₹{{ plan.price }})
                    </a>
                </div>
            </div>
        </div>
        {% endfor %}
    </div>
</section>

<!-- Time-Based Offer Popup (3 Minutes Trigger) -->
<div id="offer-popup" class="fixed inset-0 z-50 hidden bg-black/80 backdrop-blur-md flex items-center justify-center p-4">
    <div id="offer-card" class="glass-card max-w-md w-full rounded-3xl p-6 sm:p-8 border border-purple-500/50 shadow-2xl relative text-center space-y-4 animate-shake">
        <button type="button" onclick="closeOfferPopup()" class="absolute top-4 right-4 text-purple-400 hover:text-white text-xl"><i class="fa-solid fa-xmark"></i></button>
        <span class="px-3 py-1 rounded-full text-xs font-black uppercase bg-amber-500/20 text-amber-300 border border-amber-500/40">
            <i class="fa-solid fa-bolt mr-1"></i> Featured Recommendation
        </span>
        <div id="popup-img-container" class="w-full h-40 bg-black/90 rounded-2xl flex items-center justify-center p-2 border border-purple-500/30">
            <img id="popup-img" src="" alt="Plan" class="w-full h-full object-contain">
        </div>
        <h3 id="popup-title" class="text-xl font-black text-white"></h3>
        <p class="text-xs text-purple-200/80">Take advantage of our curated masterclass pack today with complete lifetime benefits and verified resources.</p>
        <div class="flex items-center justify-center gap-3">
            <span id="popup-price" class="text-2xl font-black text-white"></span>
            <span id="popup-orig-price" class="text-sm text-purple-400 line-through"></span>
        </div>
        <a id="popup-buy-btn" href="" class="btn-bold w-full py-3.5 px-4 shiny-btn text-white text-center text-sm shadow-xl flex items-center justify-center gap-2 border border-purple-400/40 block">
            BUY NOW — UNLOCK ACCESS
        </a>
    </div>
</div>

<script>
const plansData = {{ plans | tojson | safe }};
const sampleNamesData = {{ sample_names | tojson | safe }};
let popupShown = false;

function updateSampleNotificationSlider() {
    const box = document.getElementById('sample-order-slider');
    const textEl = document.getElementById('sample-order-text');
    if (!box || !textEl || !plansData.length || !sampleNamesData.length) return;
    const person = sampleNamesData[Math.floor(Math.random() * sampleNamesData.length)];
    const plan = plansData[Math.floor(Math.random() * plansData.length)];
    box.style.opacity = '0.25';
    setTimeout(() => {
        textEl.textContent = `${person} purchased ${plan.title} – ₹${plan.price}`;
        box.style.opacity = '1';
    }, 180);
}

function checkPopupTimer() {
    if (popupShown) return;
    const startTime = localStorage.getItem('nexus_visit_time');
    if (!startTime) {
        localStorage.setItem('nexus_visit_time', Date.now().toString());
        return;
    }
    const elapsed = Date.now() - parseInt(startTime, 10);
    if (elapsed >= 180000) {
        triggerOfferPopup();
    }
}

function triggerOfferPopup() {
    if (popupShown || !plansData.length) return;
    popupShown = true;
    const randomPlan = plansData[Math.floor(Math.random() * plansData.length)];
    document.getElementById('popup-img').src = randomPlan.image_url;
    document.getElementById('popup-title').innerText = randomPlan.title;
    document.getElementById('popup-price').innerText = '₹' + randomPlan.price;
    document.getElementById('popup-orig-price').innerText = '₹' + randomPlan.original_price;
    document.getElementById('popup-buy-btn').href = '/payment/' + randomPlan.id;
    document.getElementById('offer-popup').classList.remove('hidden');
}

function closeOfferPopup() {
    document.getElementById('offer-popup').classList.add('hidden');
}

updateSampleNotificationSlider();
setInterval(updateSampleNotificationSlider, 4500);
setInterval(checkPopupTimer, 10000);
</script>
""")

DEMO_HTML = BASE_HEAD.replace('{% block content %}{% endblock %}', """
<div class="max-w-4xl mx-auto px-4 py-8 sm:py-12">
    <a href="/" class="inline-flex items-center gap-2 text-xs sm:text-sm font-semibold text-purple-400 hover:text-purple-300 mb-6 transition">
        <i class="fa-solid fa-arrow-left"></i> Back to Plans
    </a>
    <div class="glass-card rounded-3xl p-5 sm:p-8 md:p-10 border border-purple-500/40 flex flex-col gap-8 shadow-2xl">
        
        <!-- Main Thumbnail Frame -->
        <div class="w-full rounded-2xl overflow-hidden border border-purple-500/40 h-72 sm:h-96 bg-black/90 flex items-center justify-center p-3 relative">
            <img src="{{ plan.image_url }}" alt="{{ plan.title }}" loading="lazy" class="w-full h-full object-contain drop-shadow-2xl" onerror="this.src='https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=800'">
            <div class="absolute top-4 left-4 bg-gradient-to-r from-amber-500 to-orange-600 text-white text-xs font-black uppercase px-3 py-1.5 rounded-xl shadow-lg border border-amber-400/40">
                <i class="fa-solid fa-tag mr-1"></i> 70% OFF Deal
            </div>
        </div>

        <!-- Plan Details Box -->
        <div class="glass-card p-5 sm:p-6 rounded-2xl border border-purple-500/30 space-y-4">
            <h1 class="text-2xl sm:text-3xl font-black text-white leading-tight">{{ plan.title }}</h1>
            <div class="text-purple-200/80 text-xs sm:text-sm leading-relaxed whitespace-pre-line">{{ plan.description }}</div>
            
            <div class="p-3 rounded-xl bg-blue-950/50 border border-blue-500/30 text-xs text-blue-200 flex items-center gap-3">
                <i class="fa-brands fa-telegram text-blue-400 text-xl shrink-0"></i>
                <span>You will get the Telegram channel link where all premium videos will be available.</span>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-4 border-t border-purple-900/50 text-xs sm:text-sm">
                <div class="flex flex-col bg-purple-950/50 p-3 rounded-xl border border-purple-900/40">
                    <span class="text-purple-400 text-[10px] font-bold uppercase tracking-wider">Total Videos</span>
                    <span class="text-white font-bold mt-0.5">{{ plan.videos_count }}</span>
                </div>
                <div class="flex flex-col bg-purple-950/50 p-3 rounded-xl border border-purple-900/40">
                    <span class="text-purple-400 text-[10px] font-bold uppercase tracking-wider">Validity</span>
                    <span class="text-emerald-400 font-bold mt-0.5 flex items-center gap-1"><i class="fa-solid fa-calendar-days"></i> {{ plan.validity }}</span>
                </div>
                <div class="flex flex-col bg-purple-950/50 p-3 rounded-xl border border-purple-900/40">
                    <span class="text-purple-400 text-[10px] font-bold uppercase tracking-wider">Access Type</span>
                    <span class="text-blue-400 font-bold mt-0.5">Instant Delivery</span>
                </div>
            </div>

            <div class="flex items-center justify-between pt-2">
                <div>
                    <span class="text-xs text-purple-400 font-semibold">Special Discount Price</span>
                    <div class="flex items-center gap-3">
                        <span class="text-3xl font-black text-white">₹{{ plan.price }}</span>
                        <span class="text-sm text-purple-400/60 line-through font-semibold">₹{{ plan.original_price }}</span>
                    </div>
                </div>
                <span class="px-3 py-1 rounded-xl bg-emerald-950 text-emerald-400 text-xs font-black border border-emerald-500/30">
                    Save ₹{{ plan.original_price - plan.price }}
                </span>
            </div>
        </div>

        <!-- Demo Videos with Download Protection -->
        {% if plan.demo_videos %}
        <div class="pt-4 border-t border-purple-900/40 flex flex-col gap-6">
            <h3 class="text-lg sm:text-xl font-bold text-white flex items-center gap-2">
                <i class="fa-solid fa-play-circle text-red-500"></i> Plan Preview & Demo Videos
            </h3>
            {% for v_url in plan.demo_videos %}
            {% if v_url %}
            <div class="flex flex-col gap-2">
                <span class="text-xs font-bold text-purple-300 uppercase tracking-wider">Demo Video {{ loop.index }}</span>
                <div class="w-full rounded-2xl overflow-hidden border border-purple-500/30 bg-black flex items-center justify-center shadow-2xl">
                    <video controls controlsList="nodownload" oncontextmenu="return false;" preload="metadata" class="w-full max-h-[450px] object-contain focus:outline-none">
                        <source src="{{ v_url }}" type="video/mp4">
                        Your browser does not support the video tag.
                    </video>
                </div>
            </div>
            {% endif %}
            {% endfor %}
        </div>
        {% endif %}

        <!-- Vertically Stacked Action Buttons -->
        <div class="pt-4 border-t border-purple-900/40 flex flex-col gap-3.5">
            <a href="{{ config.telegram_support }}" target="_blank" class="btn-bold w-full py-4 px-5 shiny-red-btn text-white text-center text-sm sm:text-base shadow-xl flex items-center justify-center gap-2 border border-red-500/40">
                <i class="fa-solid fa-headset text-lg"></i> Contact Support / Telegram Demo
            </a>
            <a href="/payment/{{ plan.id }}" class="btn-bold w-full py-4 px-5 shiny-btn text-white text-center text-sm sm:text-base shadow-xl flex items-center justify-center gap-2 border border-purple-400/40">
                <i class="fa-solid fa-bolt text-amber-300"></i> BUY NOW — UNLOCK INSTANT ACCESS (₹{{ plan.price }})
            </a>
        </div>
    </div>
</div>
""")

PAYMENT_HTML = BASE_HEAD.replace('{% block content %}{% endblock %}', """
<div class="max-w-xl mx-auto px-4 py-8 sm:py-12">
    <a href="/plan/{{ plan.id }}" class="inline-flex items-center gap-2 text-xs sm:text-sm font-semibold text-purple-400 hover:text-purple-300 mb-6">
        <i class="fa-solid fa-arrow-left"></i> Back to Plan
    </a>
    <div class="glass-card rounded-3xl p-5 sm:p-8 border border-purple-500/40 relative shadow-2xl">
        <div class="text-center pb-6 border-b border-purple-900/40">
            <span class="px-3 py-1 rounded-full text-[11px] font-bold uppercase bg-emerald-950 text-emerald-300 border border-emerald-500/30">
                <i class="fa-solid fa-shield-halved mr-1"></i> SECURE UPI PAYMENT
            </span>
            <h1 class="text-xl sm:text-2xl font-black text-white mt-3">{{ plan.title }}</h1>
            <p class="text-purple-300/70 text-xs sm:text-sm mt-1">Amount Payable: <strong class="text-white text-base">₹{{ plan.price }}</strong></p>
        </div>

        <!-- PAY WITH UPI APPS -->
        <div class="my-6 bg-purple-950/55 p-4 sm:p-5 rounded-2xl border border-purple-500/35 space-y-3.5">
            <div class="flex items-center justify-between">
                <h2 class="text-xs sm:text-sm font-black uppercase tracking-wider text-white">PAY WITH UPI APPS</h2>
                <span class="text-[11px] text-purple-300/80 font-semibold">₹{{ plan.price }}</span>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <!-- 1. PhonePe -->
                <button type="button" onclick="startUpiRedirect('phonepe', 'PhonePe')" class="btn-bold w-full py-3.5 px-4 bg-indigo-950/90 hover:bg-indigo-900 text-white border border-indigo-400/35 flex items-center gap-3 text-left shadow-md">
                    <span class="w-9 h-9 rounded-xl bg-white flex items-center justify-center shrink-0">
                        <svg class="w-6 h-6" viewBox="0 0 48 48" fill="none">
                            <rect width="48" height="48" rx="10" fill="#5F259F"/>
                            <path d="M29.5 14H21.2C18.9 14 17 15.9 17 18.2V20H14.5C13.7 20 13 20.7 13 21.5V24.5H17V34H21V24.5H26.5V34H30.5V24.5H34V20.5H30.5V15C30.5 14.4 30.1 14 29.5 14ZM26.5 20.5H21V18.3C21 17.8 21.4 17.5 21.8 17.5H26.5V20.5Z" fill="#FFFFFF"/>
                        </svg>
                    </span>
                    <span class="text-xs sm:text-sm font-extrabold">PhonePe</span>
                </button>

                <!-- 2. Google Pay -->
                <button type="button" onclick="startUpiRedirect('gpay', 'Google Pay')" class="btn-bold w-full py-3.5 px-4 bg-slate-900/95 hover:bg-slate-800 text-white border border-sky-400/35 flex items-center gap-3 text-left shadow-md">
                    <span class="w-9 h-9 rounded-xl bg-white flex items-center justify-center shrink-0">
                        <svg class="w-6 h-6" viewBox="0 0 48 48">
                            <path fill="#4285F4" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>
                            <path fill="#34A853" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>
                            <path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>
                            <path fill="#EA4335" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/>
                        </svg>
                    </span>
                    <span class="text-xs sm:text-sm font-extrabold">Google Pay</span>
                </button>

                <!-- 3. Paytm -->
                <button type="button" onclick="startUpiRedirect('paytm', 'Paytm')" class="btn-bold w-full py-3.5 px-4 bg-sky-950/90 hover:bg-sky-900 text-white border border-cyan-400/35 flex items-center gap-3 text-left shadow-md">
                    <span class="w-9 h-9 rounded-xl bg-white flex items-center justify-center shrink-0">
                        <svg class="w-6 h-6" viewBox="0 0 48 48">
                            <rect width="48" height="48" rx="10" fill="#002970"/>
                            <path d="M12 30V18h7.5c3.2 0 5.3 1.7 5.3 4.3 0 2.7-2.1 4.4-5.3 4.4h-3.5V30H12zm4-6.7h3.2c1.2 0 1.9-.5 1.9-1.4 0-.9-.7-1.4-1.9-1.4H16v2.8z" fill="#00BAF2"/>
                            <path d="M27 30V21.5h3.6v1.4c.8-1 2-1.6 3.5-1.6 2.5 0 4.1 1.7 4.1 4.4V30h-3.8v-3.7c0-1.1-.6-1.8-1.6-1.8s-1.8.7-1.8 1.9V30H27z" fill="#FFFFFF"/>
                        </svg>
                    </span>
                    <span class="text-xs sm:text-sm font-extrabold">Paytm</span>
                </button>

                <!-- 4. BHIM / Other UPI Apps -->
                <button type="button" onclick="startUpiRedirect('bhim', 'BHIM / Other UPI Apps')" class="btn-bold w-full py-3.5 px-4 bg-emerald-950/90 hover:bg-emerald-900 text-white border border-emerald-400/35 flex items-center gap-3 text-left shadow-md">
                    <span class="w-9 h-9 rounded-xl bg-white flex items-center justify-center shrink-0">
                        <svg class="w-6 h-6" viewBox="0 0 48 48">
                            <rect width="48" height="48" rx="10" fill="#097939"/>
                            <path d="M16 14L28 24L16 34V14Z" fill="#FF9933"/>
                            <path d="M24 14L36 24L24 34V14Z" fill="#FFFFFF"/>
                        </svg>
                    </span>
                    <span class="text-xs sm:text-sm font-extrabold">BHIM / Other UPI Apps</span>
                </button>
            </div>
        </div>

        <!-- QR Fallback & UPI ID -->
        <div id="qr-fallback-box" class="my-6 text-center bg-purple-950/60 p-5 rounded-2xl border border-purple-500/30">
            <p class="text-xs font-semibold text-purple-300 mb-3">Scan QR code using GPay, PhonePe, Paytm, or BHIM</p>
            <div class="inline-block bg-white p-4 rounded-2xl shadow-xl">
                <img src="https://api.qrserver.com/v1/create-qr-code/?size=300x300&data=upi://pay?pa={{ config.upi_id }}&pn={{ config.upi_name }}&am={{ plan.price }}&cu=INR" alt="UPI QR Code" loading="eager" width="224" height="224" class="w-48 h-48 sm:w-56 sm:h-56 mx-auto rounded-xl block object-contain" style="image-rendering: crisp-edges;">
            </div>
            <div class="mt-3 flex items-center justify-center gap-2">
                <span class="text-xs sm:text-sm font-mono text-purple-200 bg-purple-900/60 px-3 py-2 rounded-xl border border-purple-500/30 truncate max-w-[220px]">{{ config.upi_id }}</span>
                <button type="button" onclick="navigator.clipboard.writeText('{{ config.upi_id }}'); alert('UPI ID Copied!');" class="btn-bold px-3.5 py-2 bg-purple-800 hover:bg-purple-700 text-white text-xs">
                    <i class="fa-solid fa-copy"></i>
                </button>
            </div>
        </div>

        <div class="mb-6 p-4 rounded-xl bg-purple-950/40 border border-purple-500/20 text-xs text-purple-300/80 leading-relaxed whitespace-pre-line">
            {{ config.payment_instructions }}
        </div>

        <form id="payment-form" action="/payment/{{ plan.id }}" method="POST" enctype="multipart/form-data" class="space-y-5" onsubmit="showLoadingPopup()">
            <div>
                <label class="block text-xs sm:text-sm font-bold text-purple-200 mb-2">12-Digit UTR / Transaction Reference Number *</label>
                <input type="text" name="utr" required placeholder="e.g. 432156789012" class="w-full px-4 py-3 rounded-xl bg-purple-950/60 border border-purple-500/30 text-white text-sm focus:outline-none focus:border-purple-500 transition font-mono">
            </div>
            <div>
                <label class="block text-xs sm:text-sm font-bold text-purple-200 mb-2">Upload Payment Screenshot *</label>
                <input type="file" name="screenshot" accept="image/*" required class="w-full px-3 py-2.5 rounded-xl bg-purple-950/60 border border-purple-500/30 text-xs text-purple-300 file:mr-3 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:text-xs file:font-bold file:bg-purple-800 file:text-white hover:file:bg-purple-700 transition">
            </div>
            <button type="submit" class="btn-bold w-full py-4 px-5 shiny-btn text-white text-sm sm:text-base shadow-xl flex items-center justify-center gap-2 border border-purple-400/40">
                <i class="fa-solid fa-check-circle text-amber-300"></i> SUBMIT PAYMENT DETAILS
            </button>
        </form>
    </div>
</div>

<!-- UPI Redirection Modal -->
<div id="upi-redirect-modal" class="fixed inset-0 z-50 hidden bg-black/85 backdrop-blur-md flex items-center justify-center p-4">
    <div class="glass-card max-w-sm w-full rounded-3xl p-6 sm:p-7 border border-purple-500/45 text-center space-y-4 shadow-2xl pop-animate">
        <div id="upi-modal-logo" class="w-16 h-16 mx-auto rounded-2xl bg-white flex items-center justify-center shadow-lg"></div>
        <h3 id="upi-redirect-title" class="text-lg sm:text-xl font-black text-white">Redirecting to PhonePe...</h3>
        <div class="flex justify-center py-1">
            <div class="w-10 h-10 border-4 border-purple-900 border-t-purple-400 rounded-full animate-spin"></div>
        </div>
        <p class="text-xs text-purple-200/80 leading-relaxed">
            If the app does not open automatically, use the QR code fallback and return here to submit your 12-digit UTR number.
        </p>
        <div class="flex flex-col gap-2.5 pt-1">
            <button type="button" onclick="cancelUpiRedirect()" class="btn-bold w-full py-3 px-4 bg-purple-900/80 hover:bg-purple-800 text-purple-100 text-xs sm:text-sm border border-purple-500/30">
                Use QR Code / Cancel
            </button>
        </div>
    </div>
</div>

<!-- Glassmorphism Payment Submitting Popup -->
<div id="payment-loading-popup" class="fixed inset-0 z-50 hidden bg-black/80 backdrop-blur-md flex items-center justify-center p-4">
    <div class="glass-card max-w-sm w-full rounded-3xl p-8 border border-purple-500/40 text-center flex flex-col items-center gap-4 shadow-2xl">
        <div class="w-14 h-14 border-4 border-purple-900 border-t-emerald-400 rounded-full animate-spin"></div>
        <h3 class="text-xl font-bold text-white">Payment Submitting...</h3>
        <p class="text-xs text-purple-300/80">Please wait while we record and verify your transaction.</p>
    </div>
</div>

<script>
const UPI_LOGOS = {
    phonepe: `<svg class="w-10 h-10" viewBox="0 0 48 48" fill="none"><rect width="48" height="48" rx="10" fill="#5F259F"/><path d="M29.5 14H21.2C18.9 14 17 15.9 17 18.2V20H14.5C13.7 20 13 20.7 13 21.5V24.5H17V34H21V24.5H26.5V34H30.5V24.5H34V20.5H30.5V15C30.5 14.4 30.1 14 29.5 14ZM26.5 20.5H21V18.3C21 17.8 21.4 17.5 21.8 17.5H26.5V20.5Z" fill="#FFFFFF"/></svg>`,
    gpay: `<svg class="w-10 h-10" viewBox="0 0 48 48"><path fill="#4285F4" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/><path fill="#34A853" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/><path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/><path fill="#EA4335" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>`,
    paytm: `<svg class="w-10 h-10" viewBox="0 0 48 48"><rect width="48" height="48" rx="10" fill="#002970"/><path d="M12 30V18h7.5c3.2 0 5.3 1.7 5.3 4.3 0 2.7-2.1 4.4-5.3 4.4h-3.5V30H12zm4-6.7h3.2c1.2 0 1.9-.5 1.9-1.4 0-.9-.7-1.4-1.9-1.4H16v2.8z" fill="#00BAF2"/><path d="M27 30V21.5h3.6v1.4c.8-1 2-1.6 3.5-1.6 2.5 0 4.1 1.7 4.1 4.4V30h-3.8v-3.7c0-1.1-.6-1.8-1.6-1.8s-1.8.7-1.8 1.9V30H27z" fill="#FFFFFF"/></svg>`,
    bhim: `<svg class="w-10 h-10" viewBox="0 0 48 48"><rect width="48" height="48" rx="10" fill="#097939"/><path d="M16 14L28 24L16 34V14Z" fill="#FF9933"/><path d="M24 14L36 24L24 34V14Z" fill="#FFFFFF"/></svg>`
};

let upiRedirectTimer = null;

function buildUpiDeepLink(appKey) {
    const pa = encodeURIComponent({{ config.upi_id | tojson | safe }});
    const pn = encodeURIComponent({{ config.upi_name | tojson | safe }});
    const am = encodeURIComponent({{ plan.price | tojson | safe }});
    const tr = encodeURIComponent('DH' + Date.now());
    const tn = encodeURIComponent({{ plan.title | tojson | safe }});
    const baseQuery = `pa=${pa}&pn=${pn}&am=${am}&cu=INR&tr=${tr}&tn=${tn}`;

    if (appKey === 'phonepe') return `phonepe://pay?${baseQuery}`;
    if (appKey === 'gpay') return `tez://upi/pay?${baseQuery}`;
    if (appKey === 'paytm') return `paytmmp://pay?${baseQuery}`;
    return `upi://pay?${baseQuery}`;
}

function startUpiRedirect(appKey, appLabel) {
    if (upiRedirectTimer) clearTimeout(upiRedirectTimer);
    document.getElementById('upi-modal-logo').innerHTML = UPI_LOGOS[appKey] || UPI_LOGOS.bhim;
    document.getElementById('upi-redirect-title').textContent = `Redirecting to ${appLabel}...`;
    document.getElementById('upi-redirect-modal').classList.remove('hidden');

    const targetUrl = buildUpiDeepLink(appKey);
    upiRedirectTimer = setTimeout(() => {
        window.location.href = targetUrl;
        upiRedirectTimer = setTimeout(() => {
            document.getElementById('upi-redirect-modal').classList.add('hidden');
            document.getElementById('qr-fallback-box').scrollIntoView({ behavior: 'smooth', block: 'center' });
        }, 1200);
    }, 2500);
}

function cancelUpiRedirect() {
    if (upiRedirectTimer) clearTimeout(upiRedirectTimer);
    document.getElementById('upi-redirect-modal').classList.add('hidden');
}

function showLoadingPopup() {
    document.getElementById('payment-loading-popup').classList.remove('hidden');
}
</script>
""")

SUCCESS_HTML = BASE_HEAD.replace('{% block content %}{% endblock %}', """
<div class="max-w-xl mx-auto px-4 py-12 sm:py-16 text-center">
    <div class="glass-card rounded-3xl p-6 sm:p-8 border border-purple-500/40 shadow-2xl">
        <div class="w-20 h-20 bg-emerald-500/20 border-2 border-emerald-500 rounded-full flex items-center justify-center mx-auto text-emerald-400 text-4xl mb-6 shadow-2xl">
            <i class="fa-solid fa-check"></i>
        </div>
        <h1 class="text-2xl font-black text-white">Payment Submitted!</h1>
        <p class="text-purple-300/80 text-xs sm:text-sm mt-2">Your payment details and screenshot have been recorded successfully.</p>
        
        <div class="my-6 p-5 rounded-2xl bg-purple-950/60 border border-purple-500/30 text-left space-y-3 text-xs sm:text-sm">
            <div class="flex justify-between border-b border-purple-900/40 pb-2"><span class="text-purple-400 font-semibold">Order ID:</span> <span class="font-mono text-white font-bold">{{ order.order_id }}</span></div>
            <div class="flex justify-between border-b border-purple-900/40 pb-2"><span class="text-purple-400 font-semibold">Plan Name:</span> <span class="text-white font-bold">{{ order.plan_name }}</span></div>
            <div class="flex justify-between border-b border-purple-900/40 pb-2"><span class="text-purple-400 font-semibold">Amount Paid:</span> <span class="text-white font-bold">₹{{ order.amount }}</span></div>
            <div class="flex justify-between border-b border-purple-900/40 pb-2"><span class="text-purple-400 font-semibold">UTR Number:</span> <span class="font-mono text-white">{{ order.utr }}</span></div>
            <div class="flex justify-between"><span class="text-purple-400 font-semibold">Status:</span> <span class="px-3 py-1 rounded-full text-xs font-bold bg-amber-950 text-amber-300 border border-amber-500/30">{{ order.status }}</span></div>
        </div>
        
        <a href="/" class="btn-bold inline-block px-8 py-3.5 shiny-btn text-white text-xs sm:text-sm shadow-lg border border-purple-400/40">
            Return to Homepage
        </a>
    </div>
</div>
""")

ADMIN_LOGIN_HTML = BASE_HEAD.replace('{% block content %}{% endblock %}', """
<div class="max-w-md mx-auto px-4 py-16 sm:py-20">
    <div class="glass-card rounded-3xl p-6 sm:p-8 border border-purple-500/40 shadow-2xl">
        <div class="text-center mb-6">
            <div class="w-16 h-16 bg-purple-900/50 border border-purple-500/30 rounded-2xl flex items-center justify-center mx-auto text-purple-300 text-2xl mb-4 shadow-inner">
                <i class="fa-solid fa-lock"></i>
            </div>
            <h1 class="text-xl sm:text-2xl font-black text-white">Admin Login</h1>
        </div>
        <form action="/admin/login" method="POST" class="space-y-5">
            <div>
                <label class="block text-xs font-bold uppercase tracking-wider text-purple-300 mb-2">Username</label>
                <input type="text" name="username" required class="w-full px-4 py-3 rounded-xl bg-purple-950/60 border border-purple-500/30 text-white text-sm focus:outline-none focus:border-purple-500 transition">
            </div>
            <div>
                <label class="block text-xs font-bold uppercase tracking-wider text-purple-300 mb-2">Password</label>
                <input type="password" name="password" required class="w-full px-4 py-3 rounded-xl bg-purple-950/60 border border-purple-500/30 text-white text-sm focus:outline-none focus:border-purple-500 transition">
            </div>
            <button type="submit" class="btn-bold w-full py-3.5 px-5 shiny-btn text-white text-sm shadow-xl border border-purple-400/40">
                LOGIN TO DASHBOARD
            </button>
        </form>
    </div>
</div>
""")

ADMIN_DASHBOARD_HTML = BASE_HEAD.replace('{% block content %}{% endblock %}', """
<div class="max-w-7xl mx-auto px-4 py-8 overflow-hidden">
    <div class="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 mb-8">
        <div>
            <h1 class="text-2xl sm:text-3xl font-black text-white">Admin Dashboard</h1>
            <p class="text-purple-300/70 text-xs sm:text-sm">Manage plan orders & UTR verification.</p>
        </div>
        <div class="flex flex-wrap items-center gap-2.5">
            <a href="/" class="btn-bold px-4 py-2.5 bg-purple-900/60 hover:bg-purple-800 text-purple-200 text-xs border border-purple-500/30">
                <i class="fa-solid fa-arrow-left mr-1"></i> Website
            </a>
            <a href="/admin/logout" class="btn-bold px-4 py-2.5 bg-red-950/80 hover:bg-red-900 text-red-200 text-xs border border-red-500/30">
                <i class="fa-solid fa-right-from-bracket mr-1"></i> Logout
            </a>
        </div>
    </div>
    
    <div class="grid grid-cols-2 md:grid-cols-4 gap-3 sm:gap-4 mb-8">
        <div class="glass-card p-4 sm:p-5 rounded-2xl border border-purple-500/30">
            <span class="text-[11px] text-purple-400 font-semibold uppercase">Total Visits</span>
            <h3 class="text-xl sm:text-2xl font-black text-white mt-1">{{ stats.visits }}</h3>
        </div>
        <div class="glass-card p-4 sm:p-5 rounded-2xl border border-purple-500/30">
            <span class="text-[11px] text-amber-400 font-semibold uppercase">Pending</span>
            <h3 class="text-xl sm:text-2xl font-black text-white mt-1">{{ stats.pending }}</h3>
        </div>
        <div class="glass-card p-4 sm:p-5 rounded-2xl border border-purple-500/30">
            <span class="text-[11px] text-emerald-400 font-semibold uppercase">Approved</span>
            <h3 class="text-xl sm:text-2xl font-black text-white mt-1">{{ stats.approved }}</h3>
        </div>
        <div class="glass-card p-4 sm:p-5 rounded-2xl border border-purple-500/30">
            <span class="text-[11px] text-blue-400 font-semibold uppercase">Revenue</span>
            <h3 class="text-xl sm:text-2xl font-black text-white mt-1">₹{{ stats.revenue }}</h3>
        </div>
    </div>

    <div class="glass-card rounded-2xl border border-purple-500/40 overflow-hidden shadow-2xl">
        <div class="p-4 sm:p-5 border-b border-purple-900/50 font-bold text-white text-sm">Plan Payment Orders & UTR Submissions</div>
        <div class="overflow-x-auto">
            <table class="w-full text-left border-collapse text-xs sm:text-sm">
                <thead>
                    <tr class="bg-purple-950/60 text-purple-300 text-[10px] sm:text-xs uppercase border-b border-purple-900/50">
                        <th class="p-3 sm:p-4">Order ID / Date</th>
                        <th class="p-3 sm:p-4">Plan</th>
                        <th class="p-3 sm:p-4">Amount</th>
                        <th class="p-3 sm:p-4">UTR Number</th>
                        <th class="p-3 sm:p-4">Screenshot</th>
                        <th class="p-3 sm:p-4">Status</th>
                        <th class="p-3 sm:p-4 text-center">Actions</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-purple-900/30">
                    {% for order in orders %}
                    <tr class="hover:bg-purple-900/10 transition">
                        <td class="p-3 sm:p-4">
                            <span class="font-mono font-bold text-white block">{{ order.order_id }}</span>
                            <span class="text-[10px] text-purple-400">{{ order.created_at.strftime('%Y-%m-%d %H:%M') }}</span>
                        </td>
                        <td class="p-3 sm:p-4 font-semibold text-purple-200">{{ order.plan_name }}</td>
                        <td class="p-3 sm:p-4 font-bold text-white">₹{{ order.amount }}</td>
                        <td class="p-3 sm:p-4 font-mono text-purple-300">{{ order.utr }}</td>
                        <td class="p-3 sm:p-4">
                            {% if order.screenshot %}
                            <a href="/static/uploads/{{ order.screenshot }}" target="_blank" class="text-blue-400 hover:underline text-xs flex items-center gap-1 font-semibold">
                                <i class="fa-solid fa-image"></i> View
                            </a>
                            {% else %}
                            <span class="text-xs text-purple-400/50">None</span>
                            {% endif %}
                        </td>
                        <td class="p-3 sm:p-4">
                            <span class="px-2 py-0.5 rounded-full text-[10px] sm:text-xs font-bold {% if order.status == 'Approved' %}bg-emerald-950 text-emerald-300 border border-emerald-500/30{% elif order.status == 'Rejected' %}bg-red-950 text-red-300 border border-red-500/30{% else %}bg-amber-950 text-amber-300 border border-amber-500/30{% endif %}">{{ order.status }}</span>
                        </td>
                        <td class="p-3 sm:p-4 text-center">
                            <div class="flex items-center justify-center gap-1.5">
                                <a href="/admin/order/status/{{ order.id }}/Approved" class="btn-bold px-2.5 py-1 bg-emerald-600 hover:bg-emerald-500 text-white text-xs" title="Approve"><i class="fa-solid fa-check"></i></a>
                                <a href="/admin/order/status/{{ order.id }}/Rejected" class="btn-bold px-2.5 py-1 bg-red-600 hover:bg-red-500 text-white text-xs" title="Reject"><i class="fa-solid fa-xmark"></i></a>
                            </div>
                        </td>
                    </tr>
                    {% else %}
                    <tr><td colspan="7" class="p-8 text-center text-purple-400/60">No plan payment orders submitted yet.</td></tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>
""")

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
