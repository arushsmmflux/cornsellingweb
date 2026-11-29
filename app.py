import os
import re
import random
import requests
from datetime import datetime
from flask import Flask, render_template_string, request, redirect, url_for, session, flash, send_from_directory, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dockhive_secure_secret_key_2026')

if os.environ.get('VERCEL'):
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:////tmp/dockhive_plans.db'
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///dockhive_plans.db')

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ==========================================
# INITIAL CONFIGURATION & SAMPLE DATA
# ==========================================
DEFAULT_CONFIG = {
    'site_name': 'DockHive',
    'site_caption': 'Master High-Income Skills & Curated Masterclasses',
    'upi_id': 'nexuspayments@oksbi',
    'upi_name': 'DockHive Digital Store',
    'telegram_support': 'https://t.me/NexusSupportBot',
    'telegram_bot_token': '',
    'telegram_chat_id': '',
    'payment_instructions': '1. Pay via UPI App or Scan QR directly to the UPI ID\n2. Copy the 12-digit UTR/Ref Number after completing payment\n3. Upload payment screenshot and UTR below for instant verification'
}

OFFICIAL_UPI_LOGOS = {
    'phonepe': {
        'label': 'PhonePe',
        'logo_url': 'https://upload.wikimedia.org/wikipedia/commons/5/5f/PhonePe_Logo.svg',
        'fallback_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/5/5f/PhonePe_Logo.svg/240px-PhonePe_Logo.svg.png'
    },
    'gpay': {
        'label': 'Google Pay',
        'logo_url': 'https://upload.wikimedia.org/wikipedia/commons/f/f2/Google_Pay_Logo.svg',
        'fallback_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/f/f2/Google_Pay_Logo.svg/240px-Google_Pay_Logo.svg.png'
    },
    'paytm': {
        'label': 'Paytm',
        'logo_url': 'https://upload.wikimedia.org/wikipedia/commons/2/24/Paytm_Logo_%28standalone%29.svg',
        'fallback_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/2/24/Paytm_Logo_%28standalone%29.svg/240px-Paytm_Logo_%28standalone%29.svg.png'
    },
    'bhim': {
        'label': 'BHIM / Other UPI Apps',
        'logo_url': 'https://upload.wikimedia.org/wikipedia/commons/f/f9/BHIM_logo.svg',
        'fallback_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/f/f9/BHIM_logo.svg/240px-BHIM_logo.svg.png'
    }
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

SAMPLE_SHORTS_COUNTS = ["12.6K", "18.8K", "14.2K", "21.5K", "16.9K", "15.4K", "19.3K", "23.1K", "13.8K", "17.7K"]

SEED_PLANS = [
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
        ],
        "enabled": True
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
        ],
        "enabled": True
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
        ],
        "enabled": True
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
        ],
        "enabled": True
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
        ],
        "enabled": True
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
        ],
        "enabled": True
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
        ],
        "enabled": True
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
        ],
        "enabled": True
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
        ],
        "enabled": True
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
        ],
        "enabled": True
    }
]

# --- DATABASE MODELS ---
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

class Setting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text, nullable=True)

class Plan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Integer, nullable=False, default=49)
    original_price = db.Column(db.Integer, nullable=False, default=88)
    videos_count = db.Column(db.String(50), nullable=False, default="50000+")
    validity = db.Column(db.String(100), nullable=False, default="180 days")
    image_url = db.Column(db.String(500), nullable=False)
    demo_video_urls = db.Column(db.Text, nullable=True)
    enabled = db.Column(db.Boolean, default=True)
    order_index = db.Column(db.Integer, default=0)

class UserProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    uid = db.Column(db.String(8), unique=True, nullable=False, index=True)
    display_name = db.Column(db.String(64), unique=True, nullable=False, index=True)
    avatar_seed = db.Column(db.String(64), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.String(50), unique=True, nullable=False)
    user_uid = db.Column(db.String(8), nullable=True, index=True)
    plan_id = db.Column(db.Integer, db.ForeignKey('plan.id'), nullable=True)
    plan_name = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    utr = db.Column(db.String(50), nullable=False)
    screenshot = db.Column(db.String(500), nullable=True)
    status = db.Column(db.String(20), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class DemoLike(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    plan_id = db.Column(db.Integer, db.ForeignKey('plan.id', ondelete='CASCADE'), nullable=False)
    user_uid = db.Column(db.String(8), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint('plan_id', 'user_uid', name='uq_plan_user_like'),)

class Analytics(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    total_visits = db.Column(db.Integer, default=0)

with app.app_context():
    db.create_all()
    if not Admin.query.filter_by(username='arushdev').first():
        db.session.add(Admin(username='arushdev', password_hash=generate_password_hash('arush300')))
    for k, v in DEFAULT_CONFIG.items():
        if not Setting.query.filter_by(key=k).first():
            db.session.add(Setting(key=k, value=v))
    for idx, item in enumerate(SEED_PLANS):
        joined_demos = ",".join(item['demo_videos'])
        existing = Plan.query.get(item['id'])
        if not existing:
            db.session.add(Plan(
                id=item['id'],
                title=item['title'],
                description=item['description'],
                price=item['price'],
                original_price=round(item['price'] * 1.80),
                videos_count=item['videos_count'],
                validity=item['validity'],
                image_url=item['image_url'],
                demo_video_urls=joined_demos,
                enabled=item['enabled'],
                order_index=idx
            ))
        elif not existing.demo_video_urls:
            existing.demo_video_urls = joined_demos
    if not Analytics.query.first():
        db.session.add(Analytics(total_visits=1))
    db.session.commit()

def get_config():
    cfg = DEFAULT_CONFIG.copy()
    for row in Setting.query.all():
        if row.value is not None:
            cfg[row.key] = row.value
    return cfg

def is_valid_upi_id(upi_str):
    return bool(re.match(r'^[a-zA-Z0-9.\-_]{2,256}@[a-zA-Z0-9]{2,64}$', (upi_str or '').strip()))

def is_valid_username(uname):
    return bool(re.match(r'^[a-zA-Z0-9_]{3,24}$', (uname or '').strip()))

def generate_unique_8digit_uid():
    for _ in range(100):
        candidate = str(random.randint(10000000, 99999999))
        if not UserProfile.query.filter_by(uid=candidate).first():
            return candidate
    return str(int(datetime.utcnow().timestamp() * 1000))[-8:]

def generate_unique_user_handle():
    for _ in range(100):
        digits = str(random.randint(1000, 999999))
        candidate = f"user{digits}"
        if not UserProfile.query.filter_by(display_name=candidate).first():
            return candidate
    return f"user{str(int(datetime.utcnow().timestamp() * 1000))[-6:]}"

def get_or_create_user_profile():
    uid = session.get('dockhive_uid')
    profile = None
    if uid:
        profile = UserProfile.query.filter_by(uid=uid).first()
    if not profile:
        new_uid = generate_unique_8digit_uid()
        display_name = generate_unique_user_handle()
        avatar_seed = f"{display_name}_{new_uid}"
        profile = UserProfile(uid=new_uid, display_name=display_name, avatar_seed=avatar_seed)
        db.session.add(profile)
        db.session.commit()
        session['dockhive_uid'] = profile.uid
        session.permanent = True
    return profile

def serialize_plan(plan):
    demo_list = [u.strip() for u in (plan.demo_video_urls or '').split(',') if u.strip()]
    return {
        "id": plan.id,
        "title": plan.title,
        "description": plan.description,
        "price": plan.price,
        "original_price": plan.original_price or round(plan.price * 1.80),
        "videos_count": plan.videos_count,
        "validity": plan.validity,
        "image_url": plan.image_url,
        "demo_video_urls": plan.demo_video_urls or "",
        "demo_videos": demo_list,
        "enabled": plan.enabled
    }

def send_telegram_notification(order_info):
    cfg = get_config()
    token = (cfg.get('telegram_bot_token') or '').strip()
    chat_id = (cfg.get('telegram_chat_id') or '').strip()
    if token and chat_id:
        message = (
            f"🚨 *New Payment Submission!* 🚨\n\n"
            f"🆔 *Order ID:* `{order_info['order_id']}`\n"
            f"👤 *User UID:* `{order_info.get('user_uid', 'N/A')}`\n"
            f"📦 *Plan:* {order_info['plan_name']}\n"
            f"💰 *Amount:* ₹{order_info['amount']}\n"
            f"🔢 *UTR Number:* `{order_info['utr']}`\n"
            f"⏳ *Status:* Pending Verification"
        )
        try:
            requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id": chat_id, "text": message, "parse_mode": "Markdown"}, timeout=3)
        except Exception as e:
            print("Telegram error:", e)

# --- ROUTES ---
@app.route('/')
def index():
    profile = get_or_create_user_profile()
    analytics = Analytics.query.first()
    if analytics:
        analytics.total_visits += 1
        db.session.commit()
    cfg = get_config()
    plans_db = Plan.query.filter_by(enabled=True).order_by(Plan.order_index.asc(), Plan.id.asc()).all()
    plans = [serialize_plan(p) for p in plans_db]
    return render_template_string(INDEX_HTML, config=cfg, plans=plans, sample_names=SAMPLE_NAMES, profile=profile, active_nav='home')

@app.route('/plans')
def all_plans_page():
    profile = get_or_create_user_profile()
    cfg = get_config()
    plans_db = Plan.query.filter_by(enabled=True).order_by(Plan.order_index.asc(), Plan.id.asc()).all()
    plans = [serialize_plan(p) for p in plans_db]
    return render_template_string(ALL_PLANS_HTML, config=cfg, plans=plans, profile=profile, active_nav='plans')

@app.route('/plan/<int:plan_id>')
def plan_page(plan_id):
    profile = get_or_create_user_profile()
    cfg = get_config()
    plan_db = Plan.query.get_or_404(plan_id)
    return render_template_string(DEMO_HTML, config=cfg, plan=serialize_plan(plan_db), profile=profile, active_nav='plans')

@app.route('/shorts')
def demo_shorts_page():
    profile = get_or_create_user_profile()
    cfg = get_config()
    active_plans = Plan.query.filter_by(enabled=True).order_by(Plan.order_index.asc(), Plan.id.asc()).all()

    like_counts_rows = db.session.query(DemoLike.plan_id, db.func.count(DemoLike.id)).group_by(DemoLike.plan_id).all()
    like_counts_map = {pid: cnt for pid, cnt in like_counts_rows}

    liked_plan_ids = {
        row.plan_id for row in DemoLike.query.filter_by(user_uid=profile.uid).all()
    }

    shorts_items = []
    short_idx = 0
    for p in active_plans:
        urls = [u.strip() for u in (p.demo_video_urls or '').split(',') if u.strip()]
        if not urls:
            continue
        real_likes = like_counts_map.get(p.id, 0)
        user_liked = p.id in liked_plan_ids
        for v_url in urls:
            sample_count = SAMPLE_SHORTS_COUNTS[short_idx % len(SAMPLE_SHORTS_COUNTS)]
            short_idx += 1
            shorts_items.append({
                "plan_id": p.id,
                "title": p.title,
                "price": p.price,
                "video_url": v_url,
                "sample_count": sample_count,
                "real_likes": real_likes,
                "user_liked": user_liked
            })
    return render_template_string(SHORTS_HTML, config=cfg, shorts=shorts_items, profile=profile, active_nav='shorts')

@app.route('/api/shorts/like/<int:plan_id>', methods=['POST'])
def toggle_short_like(plan_id):
    profile = get_or_create_user_profile()
    plan = Plan.query.get_or_404(plan_id)
    existing = DemoLike.query.filter_by(plan_id=plan.id, user_uid=profile.uid).first()
    if existing:
        db.session.delete(existing)
        liked = False
    else:
        db.session.add(DemoLike(plan_id=plan.id, user_uid=profile.uid))
        liked = True
    db.session.commit()
    real_likes = DemoLike.query.filter_by(plan_id=plan.id).count()
    return jsonify({"liked": liked, "real_likes": real_likes})

@app.route('/profile')
def profile_page():
    profile = get_or_create_user_profile()
    cfg = get_config()
    user_orders = Order.query.filter_by(user_uid=profile.uid).order_by(Order.created_at.desc()).all()
    approved_orders = [o for o in user_orders if o.status == 'Approved']
    total_purchased = len(user_orders)
    total_successful_payments = sum(o.amount for o in approved_orders)
    avatar_url = f"https://api.dicebear.com/7.x/avataaars/svg?seed={profile.avatar_seed}"
    return render_template_string(
        PROFILE_HTML,
        config=cfg,
        profile=profile,
        avatar_url=avatar_url,
        orders=user_orders,
        total_purchased=total_purchased,
        total_successful_payments=total_successful_payments,
        active_nav='profile'
    )

@app.route('/api/profile/username', methods=['POST'])
def update_username():
    profile = get_or_create_user_profile()
    data = request.get_json(silent=True) or {}
    new_name = (data.get('username') or '').strip()
    if not is_valid_username(new_name):
        return jsonify({"ok": False, "error": "Username must be 3-24 characters (letters, numbers, or underscore)."}), 400
    if new_name.lower() == profile.display_name.lower():
        return jsonify({"ok": True, "username": profile.display_name})
    taken = UserProfile.query.filter(db.func.lower(UserProfile.display_name) == new_name.lower(), UserProfile.uid != profile.uid).first()
    if taken:
        return jsonify({"ok": False, "error": "That username is already taken."}), 409
    profile.display_name = new_name
    db.session.commit()
    return jsonify({"ok": True, "username": profile.display_name})

@app.route('/payment/<int:plan_id>', methods=['GET', 'POST'])
def payment_page(plan_id):
    profile = get_or_create_user_profile()
    cfg = get_config()
    plan_db = Plan.query.get_or_404(plan_id)
    plan = serialize_plan(plan_db)
    wants_json = request.headers.get('X-Requested-With') == 'XMLHttpRequest' or 'application/json' in (request.headers.get('Accept') or '')

    if request.method == 'POST':
        try:
            utr = (request.form.get('utr') or '').strip()
            if not utr or len(utr) < 8:
                msg = 'Please enter a valid UTR / Transaction Reference Number (at least 8 characters).'
                if wants_json:
                    return jsonify({"ok": False, "error": msg}), 400
                flash(msg, 'error')
                return redirect(url_for('payment_page', plan_id=plan_id))

            file = request.files.get('screenshot')
            if not file or file.filename == '':
                msg = 'Please upload a valid payment screenshot.'
                if wants_json:
                    return jsonify({"ok": False, "error": msg}), 400
                flash(msg, 'error')
                return redirect(url_for('payment_page', plan_id=plan_id))

            order_id = 'DOCKHIVE-' + datetime.utcnow().strftime('%Y%m%d%H%M%S') + '-' + str(plan_db.id)
            upload_folder = os.path.join('/tmp', 'uploads') if os.environ.get('VERCEL') else os.path.join('static', 'uploads')
            os.makedirs(upload_folder, exist_ok=True)
            safe_name = re.sub(r'[^a-zA-Z0-9._-]', '_', file.filename)
            filename = f"{order_id}_{safe_name}"
            file.save(os.path.join(upload_folder, filename))

            new_order = Order(
                order_id=order_id,
                user_uid=profile.uid,
                plan_id=plan_db.id,
                plan_name=plan_db.title,
                amount=plan_db.price,
                utr=utr,
                screenshot=filename,
                status='Pending'
            )
            db.session.add(new_order)
            db.session.commit()

            send_telegram_notification({
                'order_id': order_id,
                'user_uid': profile.uid,
                'plan_name': plan_db.title,
                'amount': plan_db.price,
                'utr': utr
            })

            if wants_json:
                return jsonify({
                    "ok": True,
                    "order_id": order_id,
                    "status": "Pending",
                    "redirect_url": url_for('profile_page')
                }), 200

            return redirect(url_for('payment_success', order_id=order_id))
        except Exception as e:
            db.session.rollback()
            print("Payment submission error:", e)
            msg = 'Could not save your payment submission due to a server error. Please try again.'
            if wants_json:
                return jsonify({"ok": False, "error": msg}), 500
            flash(msg, 'error')
            return redirect(url_for('payment_page', plan_id=plan_id))

    return render_template_string(PAYMENT_HTML, config=cfg, plan=plan, upi_logos=OFFICIAL_UPI_LOGOS, profile=profile, active_nav='plans')

@app.route('/success/<order_id>')
def payment_success(order_id):
    profile = get_or_create_user_profile()
    cfg = get_config()
    order = Order.query.filter_by(order_id=order_id).first_or_404()
    return render_template_string(SUCCESS_HTML, config=cfg, order=order, profile=profile, active_nav='profile')

@app.route('/static/uploads/<filename>')
def uploaded_file(filename):
    directory = '/tmp/uploads' if os.environ.get('VERCEL') else 'static/uploads'
    resp = send_from_directory(directory, filename)
    resp.headers['Cache-Control'] = 'public, max-age=86400'
    return resp

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    profile = get_or_create_user_profile()
    cfg = get_config()
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        admin = Admin.query.filter_by(username=username).first()
        if admin and check_password_hash(admin.password_hash, password):
            session['admin_logged'] = True
            return redirect(url_for('admin_dashboard'))
        flash('Invalid username or password!', 'error')
    return render_template_string(ADMIN_LOGIN_HTML, config=cfg, profile=profile, active_nav='home')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged', None)
    return redirect(url_for('admin_login'))

@app.route('/admin')
def admin_dashboard():
    if not session.get('admin_logged'):
        return redirect(url_for('admin_login'))
    profile = get_or_create_user_profile()
    cfg = get_config()
    orders = Order.query.order_by(Order.created_at.desc()).all()
    plans = [serialize_plan(p) for p in Plan.query.order_by(Plan.order_index.asc(), Plan.id.asc()).all()]
    analytics = Analytics.query.first()
    stats = {
        'visits': analytics.total_visits if analytics else 0,
        'pending': sum(1 for o in orders if o.status == 'Pending'),
        'approved': sum(1 for o in orders if o.status == 'Approved'),
        'revenue': sum(o.amount for o in orders if o.status == 'Approved')
    }
    return render_template_string(ADMIN_DASHBOARD_HTML, config=cfg, orders=orders, plans=plans, stats=stats, profile=profile, active_nav='home')

@app.route('/admin/upi/update', methods=['POST'])
def admin_update_upi():
    if not session.get('admin_logged'):
        return redirect(url_for('admin_login'))
    new_upi = (request.form.get('new_upi_id') or '').strip()
    upi_name = (request.form.get('upi_name') or '').strip()
    if not is_valid_upi_id(new_upi):
        flash('Invalid UPI ID format. Use a valid ID like name@bank.', 'error')
        return redirect(url_for('admin_dashboard'))

    row = Setting.query.filter_by(key='upi_id').first()
    if row:
        row.value = new_upi
    else:
        db.session.add(Setting(key='upi_id', value=new_upi))

    if upi_name:
        name_row = Setting.query.filter_by(key='upi_name').first()
        if name_row:
            name_row.value = upi_name
        else:
            db.session.add(Setting(key='upi_name', value=upi_name))

    db.session.commit()
    flash('UPI ID updated successfully! All new payments and QR codes will use the new UPI ID.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/plan/save', methods=['POST'])
def admin_save_plan():
    if not session.get('admin_logged'):
        return redirect(url_for('admin_login'))
    plan_id = (request.form.get('plan_id') or '').strip()
    title = (request.form.get('title') or '').strip()
    description = (request.form.get('description') or '').strip()
    price = int(request.form.get('price') or 49)
    original_price = round(price * 1.80)
    videos_count = (request.form.get('videos_count') or '50000+').strip()
    validity = (request.form.get('validity') or '180 days').strip()
    image_url = (request.form.get('image_url') or '').strip()
    demo_video_urls = (request.form.get('demo_video_urls') or '').strip()
    enabled = True if request.form.get('enabled') == 'on' else False

    if plan_id:
        plan = Plan.query.get_or_404(int(plan_id))
        plan.title = title
        plan.description = description
        plan.price = price
        plan.original_price = original_price
        plan.videos_count = videos_count
        plan.validity = validity
        plan.image_url = image_url
        plan.demo_video_urls = demo_video_urls
        plan.enabled = enabled
    else:
        max_idx = db.session.query(db.func.max(Plan.order_index)).scalar() or 0
        db.session.add(Plan(
            title=title,
            description=description,
            price=price,
            original_price=original_price,
            videos_count=videos_count,
            validity=validity,
            image_url=image_url,
            demo_video_urls=demo_video_urls,
            enabled=enabled,
            order_index=max_idx + 1
        ))
    db.session.commit()
    flash('Plan saved successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/plan/delete/<int:plan_id>')
def admin_delete_plan(plan_id):
    if not session.get('admin_logged'):
        return redirect(url_for('admin_login'))
    plan = Plan.query.get_or_404(plan_id)
    DemoLike.query.filter_by(plan_id=plan.id).delete()
    db.session.delete(plan)
    db.session.commit()
    flash('Plan deleted successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/order/status/<int:order_id>/<status>')
def admin_order_status(order_id, status):
    if not session.get('admin_logged'):
        return redirect(url_for('admin_login'))
    order = Order.query.get_or_404(order_id)
    if status in ['Pending', 'Approved', 'Rejected']:
        order.status = status
        db.session.commit()
    return redirect(url_for('admin_dashboard') + '#admin-payments-section')

# --- SHARED COMPONENTS & TEMPLATES ---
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
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
    <title>{{ config.site_name }}</title>
    <link rel="preconnect" href="https://cdn.tailwindcss.com" crossorigin>
    <link rel="preconnect" href="https://cdnjs.cloudflare.com" crossorigin>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        html, body { background-color: #060110; color: #f8fafc; font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; overflow-x: hidden; touch-action: manipulation; }
        .glass-card { background: linear-gradient(160deg, rgba(22, 7, 48, 0.94) 0%, rgba(10, 3, 24, 0.96) 100%); border: 1px solid rgba(139, 92, 246, 0.25); box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55); }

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
            width: 45%;
            height: 200%;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.28), transparent);
            animation: continuousShine 4s linear infinite;
            pointer-events: none;
        }
        .shiny-btn { background: linear-gradient(135deg, #7c3aed 0%, #2563eb 100%); }
        .shiny-red-btn { background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%); }

        .btn-bold {
            font-weight: 800;
            letter-spacing: 0.015em;
            border-radius: 0.85rem;
            transition: transform 0.12s ease, filter 0.14s ease, opacity 0.14s ease;
        }
        .btn-bold:hover:not(:disabled) { transform: translateY(-1px); filter: brightness(1.08); }
        .btn-bold:active:not(:disabled) { transform: scale(0.97); }
        .btn-bold:disabled { opacity: 0.55; cursor: not-allowed; }

        @keyframes popFadeIn {
            from { opacity: 0; transform: translateY(6px) scale(0.98); }
            to { opacity: 1; transform: translateY(0) scale(1); }
        }
        .pop-animate { animation: popFadeIn 0.16s ease-out forwards; }

        @keyframes drawCheck {
            0% { stroke-dashoffset: 48; }
            100% { stroke-dashoffset: 0; }
        }
        @keyframes scaleRing {
            0% { transform: scale(0.75); opacity: 0; }
            100% { transform: scale(1); opacity: 1; }
        }
        .check-ring { animation: scaleRing 0.22s ease-out forwards; }
        .check-path {
            stroke-dasharray: 48;
            stroke-dashoffset: 48;
            animation: drawCheck 0.4s cubic-bezier(0.22, 1, 0.36, 1) 0.1s forwards;
        }

        /* Sleek DockHive Bottom Navigation Bar */
        .bottom-nav-wrap {
            padding-bottom: max(0.45rem, env(safe-area-inset-bottom));
        }
        .nav-item {
            position: relative;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 0.45rem 0.25rem;
            border-radius: 1rem;
            transition: color 0.15s ease, background-color 0.15s ease;
        }
        .nav-item-active {
            background: linear-gradient(135deg, rgba(124, 58, 237, 0.26), rgba(37, 99, 235, 0.22));
            color: #ffffff;
            box-shadow: inset 0 0 0 1px rgba(167, 139, 250, 0.35);
        }
        .nav-item-active::after {
            content: '';
            position: absolute;
            top: 2px;
            width: 18px;
            height: 2.5px;
            border-radius: 999px;
            background: linear-gradient(90deg, #a855f7, #60a5fa);
        }
    </style>
</head>
<body class="min-h-screen flex flex-col {% if active_nav == 'shorts' %}pb-16{% else %}pb-24{% endif %} antialiased selection:bg-purple-500 selection:text-white">
    <header class="sticky top-0 z-30 border-b border-purple-500/20 bg-[#070112]/90 backdrop-blur-md">
        <div class="max-w-7xl mx-auto px-4 py-2.5 flex items-center justify-between gap-2">
            <a href="/" class="flex items-center gap-1.5 min-w-0">
                <span class="text-lg sm:text-xl font-black bg-gradient-to-r from-purple-400 via-indigo-200 to-blue-400 bg-clip-text text-transparent tracking-tight truncate">{{ config.site_name }}</span>
                """ + VERIFIED_TICK_SVG + """
            </a>
            {% if active_nav != 'shorts' %}
            <a href="/admin/login" class="px-2.5 py-1 rounded-lg text-[11px] font-bold text-purple-200/75 hover:text-white bg-purple-950/60 hover:bg-purple-900/70 border border-purple-500/25 flex items-center gap-1 transition shrink-0">
                <i class="fa-solid fa-lock text-[10px]"></i> Admin
            </a>
            {% endif %}
        </div>
    </header>

    <main class="flex-grow">{% block content %}{% endblock %}</main>

    {% if active_nav != 'shorts' %}
    <a href="{{ config.telegram_support }}" target="_blank" aria-label="Telegram Support" class="fixed bottom-20 right-4 sm:right-6 z-30 bg-blue-600 hover:bg-blue-500 text-white w-11 h-11 rounded-full flex items-center justify-center text-lg shadow-xl transition transform hover:scale-105 active:scale-95 border border-blue-400/40">
        <i class="fa-brands fa-telegram"></i>
    </a>
    <footer class="border-t border-purple-900/50 bg-[#060110] py-6 mt-12 text-center text-xs text-purple-300/60 px-4">
        <p>&copy; 2026 {{ config.site_name }}. All rights reserved.</p>
    </footer>
    {% endif %}

    <!-- Fixed Bottom Navigation Bar -->
    <nav aria-label="Bottom Navigation" class="bottom-nav-wrap fixed bottom-0 inset-x-0 z-40 border-t border-purple-500/25 bg-[#070113]/95 backdrop-blur-lg shadow-[0_-6px_24px_rgba(0,0,0,0.7)]">
        <div class="max-w-xl mx-auto grid grid-cols-4 gap-1 px-2 pt-1">
            <a href="/" class="nav-item {% if active_nav == 'home' %}nav-item-active font-extrabold{% else %}text-purple-200/60 hover:text-white font-semibold{% endif %}">
                <i class="fa-solid fa-house text-sm mb-0.5 {% if active_nav == 'home' %}text-purple-300{% endif %}"></i>
                <span class="text-[10px] tracking-tight leading-none">Home</span>
            </a>
            <a href="/plans" class="nav-item {% if active_nav == 'plans' %}nav-item-active font-extrabold{% else %}text-purple-200/60 hover:text-white font-semibold{% endif %}">
                <i class="fa-solid fa-layer-group text-sm mb-0.5 {% if active_nav == 'plans' %}text-blue-300{% endif %}"></i>
                <span class="text-[10px] tracking-tight leading-none">All Plans</span>
            </a>
            <a href="/shorts" class="nav-item {% if active_nav == 'shorts' %}nav-item-active font-extrabold{% else %}text-purple-200/60 hover:text-white font-semibold{% endif %}">
                <i class="fa-solid fa-clapperboard text-sm mb-0.5 {% if active_nav == 'shorts' %}text-purple-300{% endif %}"></i>
                <span class="text-[10px] tracking-tight leading-none">Demo Shorts</span>
            </a>
            <a href="/profile" class="nav-item {% if active_nav == 'profile' %}nav-item-active font-extrabold{% else %}text-purple-200/60 hover:text-white font-semibold{% endif %}">
                <i class="fa-solid fa-user text-sm mb-0.5 {% if active_nav == 'profile' %}text-blue-300{% endif %}"></i>
                <span class="text-[10px] tracking-tight leading-none">My Profile</span>
            </a>
        </div>
    </nav>

    <!-- 18+ Age Verification Popup -->
    <div id="age-gate-backdrop" class="fixed inset-0 z-50 hidden bg-black/85 backdrop-blur-sm flex items-center justify-center p-4">
        <div id="age-gate-card" class="glass-card max-w-md w-full rounded-3xl p-6 sm:p-8 border border-purple-500/45 text-center space-y-5 shadow-2xl pop-animate">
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
            <div id="under-18-block" class="hidden space-y-4">
                <div class="p-4 rounded-2xl bg-red-950/75 border border-red-500/40 text-red-200 text-sm font-bold">
                    This website is not for under 18.
                </div>
                <button type="button" onclick="resetAgeGateOptions()" class="btn-bold w-full py-3 px-4 bg-purple-800 hover:bg-purple-700 text-white text-xs sm:text-sm border border-purple-400/35">
                    <i class="fa-solid fa-arrow-left mr-1.5"></i> Back to Options
                </button>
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
            } else {
                if (btns) btns.classList.remove('hidden');
                if (msg) msg.classList.add('hidden');
            }
        }
        window.resetAgeGateOptions = function() {
            localStorage.removeItem(AGE_KEY);
            showAgeGate(false);
        };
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

PLAN_CARD_GRID = """
<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 md:gap-8">
    {% for plan in plans %}
    <div class="glass-card rounded-3xl overflow-hidden border border-purple-500/30 hover:border-purple-400 transition-colors duration-150 flex flex-col group shadow-2xl">
        <div class="relative w-full h-56 sm:h-60 bg-black/90 flex items-center justify-center p-3 overflow-hidden border-b border-purple-950">
            <img src="{{ plan.image_url }}" alt="{{ plan.title }}" loading="lazy" decoding="async" class="w-full h-full object-contain group-hover:scale-105 transition-transform duration-200 drop-shadow-md" onerror="this.src='https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=600'">
            <div class="absolute top-3 left-3 bg-gradient-to-r from-amber-500 to-orange-600 text-white text-[10px] font-black uppercase px-2.5 py-1 rounded-lg shadow-lg tracking-wider flex items-center gap-1 border border-amber-400/40">
                <i class="fa-solid fa-tag"></i> 70% OFF
            </div>
            <div class="absolute top-3 right-3 bg-purple-950/90 px-3 py-1 rounded-full text-xs font-semibold text-purple-200 border border-purple-500/40">
                <i class="fa-solid fa-video text-purple-400 mr-1"></i> {{ plan.videos_count }}
            </div>
        </div>
        <div class="p-5 sm:p-6 flex flex-col flex-grow">
            <h3 class="text-lg sm:text-xl font-black text-white group-hover:text-purple-300 transition-colors line-clamp-1">{{ plan.title }}</h3>
            <div class="mt-2 text-xs sm:text-sm text-purple-200/70 flex-grow line-clamp-3 leading-relaxed whitespace-pre-line">{{ plan.description }}</div>
            <div class="mt-3 p-2.5 rounded-xl bg-blue-950/50 border border-blue-500/30 text-[11px] text-blue-200 flex items-center gap-2">
                <i class="fa-brands fa-telegram text-blue-400 text-base shrink-0"></i>
                <span>You will get the Telegram channel link where all premium videos will be available.</span>
            </div>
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
"""

INDEX_HTML = BASE_HEAD.replace('{% block content %}{% endblock %}', """
<section class="py-10 md:py-14 px-4 text-center">
    <div class="max-w-4xl mx-auto space-y-3">
        <span class="inline-flex items-center gap-1.5 px-4 py-1.5 rounded-full text-xs font-bold uppercase tracking-wider bg-purple-950 text-purple-300 border border-purple-500/40">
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

        <!-- Sample / Demo Purchase Notification Ticker -->
        <div class="max-w-xl mx-auto pt-2">
            <div id="sample-order-slider" class="glass-card rounded-2xl px-4 py-3 border border-purple-500/35 flex flex-col sm:flex-row items-center justify-between gap-2 text-left">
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

<section class="max-w-7xl mx-auto px-4 pb-12">
""" + PLAN_CARD_GRID + """
</section>

<!-- Time-Based Offer Popup (3 Minutes Trigger) -->
<div id="offer-popup" class="fixed inset-0 z-50 hidden bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
    <div id="offer-card" class="glass-card max-w-md w-full rounded-3xl p-6 sm:p-8 border border-purple-500/50 shadow-2xl relative text-center space-y-4 pop-animate">
        <button type="button" onclick="closeOfferPopup()" class="absolute top-4 right-4 text-purple-400 hover:text-white text-xl"><i class="fa-solid fa-xmark"></i></button>
        <span class="px-3 py-1 rounded-full text-xs font-black uppercase bg-amber-500/20 text-amber-300 border border-amber-500/40">
            <i class="fa-solid fa-bolt mr-1"></i> Featured Recommendation
        </span>
        <div class="w-full h-40 bg-black/90 rounded-2xl flex items-center justify-center p-2 border border-purple-500/30">
            <img id="popup-img" src="" alt="Plan" class="w-full h-full object-contain">
        </div>
        <h3 id="popup-title" class="text-xl font-black text-white"></h3>
        <p class="text-xs text-purple-200/80">Explore this curated plan with verified resources and instant checkout.</p>
        <div class="flex items-center justify-center gap-3">
            <span id="popup-price" class="text-2xl font-black text-white"></span>
            <span id="popup-orig-price" class="text-sm text-purple-400 line-through"></span>
        </div>
        <a id="popup-buy-btn" href="" class="btn-bold w-full py-3.5 px-4 shiny-btn text-white text-center text-sm shadow-xl flex items-center justify-center gap-2 border border-purple-400/40">
            BUY NOW — UNLOCK ACCESS
        </a>
    </div>
</div>

<script>
const plansData = {{ plans | tojson | safe }};
const sampleNamesData = {{ sample_names | tojson | safe }};
let popupShown = false;

function updateSampleNotificationSlider() {
    const textEl = document.getElementById('sample-order-text');
    if (!textEl || !plansData.length || !sampleNamesData.length) return;
    const person = sampleNamesData[Math.floor(Math.random() * sampleNamesData.length)];
    const plan = plansData[Math.floor(Math.random() * plansData.length)];
    textEl.textContent = `${person} purchased ${plan.title} – ₹${plan.price}`;
}

function checkPopupTimer() {
    if (popupShown) return;
    const startTime = localStorage.getItem('dockhive_visit_time');
    if (!startTime) {
        localStorage.setItem('dockhive_visit_time', Date.now().toString());
        return;
    }
    if (Date.now() - parseInt(startTime, 10) >= 180000) {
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
setInterval(checkPopupTimer, 15000);
</script>
""")

ALL_PLANS_HTML = BASE_HEAD.replace('{% block content %}{% endblock %}', """
<section class="max-w-7xl mx-auto px-4 py-10 sm:py-12 pb-12">
    <div class="text-center max-w-3xl mx-auto mb-10 space-y-2">
        <h1 class="text-3xl sm:text-4xl font-black text-white">All Active Plans</h1>
        <p class="text-xs sm:text-sm text-purple-200/75">Browse every active plan available in our catalog.</p>
    </div>
""" + PLAN_CARD_GRID + """
</section>
""")

DEMO_HTML = BASE_HEAD.replace('{% block content %}{% endblock %}', """
<div class="max-w-4xl mx-auto px-4 py-8 sm:py-12">
    <a href="/plans" class="inline-flex items-center gap-2 text-xs sm:text-sm font-semibold text-purple-400 hover:text-purple-300 mb-6 transition">
        <i class="fa-solid fa-arrow-left"></i> Back to All Plans
    </a>
    <div class="glass-card rounded-3xl p-5 sm:p-8 md:p-10 border border-purple-500/40 flex flex-col gap-8 shadow-2xl">
        <div class="w-full rounded-2xl overflow-hidden border border-purple-500/40 h-72 sm:h-96 bg-black/90 flex items-center justify-center p-3 relative">
            <img src="{{ plan.image_url }}" alt="{{ plan.title }}" loading="lazy" decoding="async" class="w-full h-full object-contain drop-shadow-2xl" onerror="this.src='https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=800'">
            <div class="absolute top-4 left-4 bg-gradient-to-r from-amber-500 to-orange-600 text-white text-xs font-black uppercase px-3 py-1.5 rounded-xl shadow-lg border border-amber-400/40">
                <i class="fa-solid fa-tag mr-1"></i> 70% OFF Deal
            </div>
        </div>

        <div class="glass-card p-5 sm:p-6 rounded-2xl border border-purple-500/30 space-y-4">
            <h1 class="text-2xl sm:text-3xl font-black text-white leading-tight">{{ plan.title }}</h1>
            <div class="text-purple-200/80 text-xs sm:text-sm leading-relaxed whitespace-pre-line">{{ plan.description }}</div>
            <div class="p-3 rounded-xl bg-blue-950/50 border border-blue-500/30 text-xs text-blue-200 flex items-center gap-3">
                <i class="fa-brands fa-telegram text-blue-400 text-xl shrink-0"></i>
                <span>You will get the Telegram channel link where all premium videos will be available.</span>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-4 border-t border-purple-900/50 text-xs sm:text-sm">
                <div class="flex flex-col bg-purple-950/50 p-3 rounded-xl border border-purple-900/40">
                    <span class="text-purple-400 text-[10px] font-bold uppercase tracking-wider">Videos</span>
                    <span class="text-white font-bold mt-0.5">{{ plan.videos_count }}</span>
                </div>
                <div class="flex flex-col bg-purple-950/50 p-3 rounded-xl border border-purple-900/40">
                    <span class="text-purple-400 text-[10px] font-bold uppercase tracking-wider">Validity</span>
                    <span class="text-emerald-400 font-bold mt-0.5">{{ plan.validity }}</span>
                </div>
                <div class="flex flex-col bg-purple-950/50 p-3 rounded-xl border border-purple-900/40">
                    <span class="text-purple-400 text-[10px] font-bold uppercase tracking-wider">Access</span>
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

        {% if plan.demo_videos %}
        <div class="pt-4 border-t border-purple-900/40 flex flex-col gap-6">
            <h3 class="text-lg sm:text-xl font-bold text-white flex items-center gap-2">
                <i class="fa-solid fa-play-circle text-red-500"></i> Plan Preview & Demo Videos
            </h3>
            {% for v_url in plan.demo_videos %}
            <div class="flex flex-col gap-2">
                <span class="text-xs font-bold text-purple-300 uppercase tracking-wider">Demo Video {{ loop.index }}</span>
                <div class="w-full rounded-2xl overflow-hidden border border-purple-500/30 bg-black flex items-center justify-center shadow-2xl">
                    <video controls controlsList="nodownload" oncontextmenu="return false;" preload="metadata" playsinline class="w-full max-h-[450px] object-contain focus:outline-none">
                        <source src="{{ v_url }}" type="video/mp4">
                    </video>
                </div>
            </div>
            {% endfor %}
        </div>
        {% endif %}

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

    {% with messages = get_flashed_messages(with_categories=true) %}
      {% if messages %}
        <div class="mb-4 space-y-2">
          {% for category, message in messages %}
            <div class="p-3.5 rounded-xl text-xs sm:text-sm font-bold {% if category == 'error' %}bg-red-950/80 text-red-200 border border-red-500/40{% else %}bg-emerald-950/80 text-emerald-200 border border-emerald-500/40{% endif %}">
              {{ message }}
            </div>
          {% endfor %}
        </div>
      {% endif %}
    {% endwith %}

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
                {% for key, app_info in upi_logos.items() %}
                <button type="button" onclick="startUpiRedirect('{{ key }}', '{{ app_info.label }}')" class="btn-bold w-full py-3.5 px-4 bg-purple-950/90 hover:bg-purple-900 text-white border border-purple-400/35 flex items-center gap-3 text-left shadow-md">
                    <span class="w-11 h-11 rounded-xl bg-white p-1.5 flex items-center justify-center shrink-0 overflow-hidden">
                        <img
                            src="{{ app_info.logo_url }}"
                            data-fallback="{{ app_info.fallback_url }}"
                            alt="{{ app_info.label }} logo"
                            loading="eager"
                            decoding="async"
                            referrerpolicy="no-referrer"
                            class="w-full h-full object-contain"
                            onerror="handleUpiLogoError(this, '{{ app_info.label }}');"
                        >
                        <span class="hidden text-[10px] font-black text-slate-900 text-center leading-tight">{{ app_info.label }}</span>
                    </span>
                    <span class="text-xs sm:text-sm font-extrabold">{{ app_info.label }}</span>
                </button>
                {% endfor %}
            </div>
        </div>

        <!-- QR Fallback & UPI ID -->
        <div id="qr-fallback-box" class="my-6 text-center bg-purple-950/60 p-5 rounded-2xl border border-purple-500/30">
            <p class="text-xs font-semibold text-purple-300 mb-3">Scan QR code using GPay, PhonePe, Paytm, or BHIM</p>
            <div class="inline-block bg-white p-4 rounded-2xl shadow-xl">
                <img src="https://api.qrserver.com/v1/create-qr-code/?size=300x300&data=upi://pay?pa={{ config.upi_id | urlencode }}%26pn={{ config.upi_name | urlencode }}%26am={{ plan.price }}%26cu=INR" alt="UPI QR Code" loading="eager" decoding="async" width="224" height="224" class="w-48 h-48 sm:w-56 sm:h-56 mx-auto rounded-xl block object-contain" style="image-rendering: crisp-edges;">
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

        <form id="payment-form" action="/payment/{{ plan.id }}" method="POST" enctype="multipart/form-data" class="space-y-5" onsubmit="handlePaymentSubmit(event)">
            <div>
                <label class="block text-xs sm:text-sm font-bold text-purple-200 mb-2">12-Digit UTR / Transaction Reference Number *</label>
                <input type="text" id="utr-input" name="utr" required minlength="8" placeholder="e.g. 432156789012" class="w-full px-4 py-3 rounded-xl bg-purple-950/60 border border-purple-500/30 text-white text-sm focus:outline-none focus:border-purple-500 transition font-mono">
            </div>
            <div>
                <label class="block text-xs sm:text-sm font-bold text-purple-200 mb-2">Upload Payment Screenshot *</label>
                <input type="file" id="screenshot-input" name="screenshot" accept="image/*" required class="w-full px-3 py-2.5 rounded-xl bg-purple-950/60 border border-purple-500/30 text-xs text-purple-300 file:mr-3 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:text-xs file:font-bold file:bg-purple-800 file:text-white hover:file:bg-purple-700 transition">
            </div>
            <button type="submit" id="submit-payment-btn" class="btn-bold w-full py-4 px-5 shiny-btn text-white text-sm sm:text-base shadow-xl flex items-center justify-center gap-2 border border-purple-400/40">
                <i class="fa-solid fa-check-circle text-amber-300"></i> SUBMIT PAYMENT DETAILS
            </button>
        </form>
    </div>
</div>

<!-- UPI Redirection / Availability Modal -->
<div id="upi-redirect-modal" class="fixed inset-0 z-50 hidden bg-black/85 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="glass-card max-w-sm w-full rounded-3xl p-6 sm:p-7 border border-purple-500/45 text-center space-y-4 shadow-2xl pop-animate">
        <div class="w-16 h-16 mx-auto rounded-2xl bg-white p-2 flex items-center justify-center shadow-lg">
            <img id="upi-modal-logo-img" src="" data-fallback="" alt="UPI App" referrerpolicy="no-referrer" class="w-full h-full object-contain" onerror="handleUpiLogoError(this, '');">
            <span id="upi-modal-logo-fallback" class="hidden text-xs font-black text-slate-900">UPI</span>
        </div>
        <h3 id="upi-redirect-title" class="text-lg sm:text-xl font-black text-white">Redirecting to PhonePe...</h3>

        <div id="upi-loading-state" class="space-y-3">
            <div class="flex justify-center py-1">
                <div class="w-10 h-10 border-4 border-purple-900 border-t-purple-400 rounded-full animate-spin"></div>
            </div>
            <p class="text-xs text-purple-200/80 leading-relaxed">
                Opening your selected UPI app. Complete payment and return to submit your UTR number.
            </p>
        </div>

        <div id="upi-unavailable-state" class="hidden space-y-3">
            <p class="text-sm font-bold text-red-300">No Payment App Found</p>
            <p class="text-xs text-purple-200/80">
                Unable to launch the selected UPI app automatically on this device.
            </p>
            <div class="flex flex-col gap-2 pt-1">
                <button type="button" onclick="tryAnotherUpiApp()" class="btn-bold w-full py-3 px-4 bg-purple-700 hover:bg-purple-600 text-white text-xs sm:text-sm">
                    Try Another App
                </button>
                <button type="button" onclick="useQrCodeFallback()" class="btn-bold w-full py-3 px-4 bg-emerald-700 hover:bg-emerald-600 text-white text-xs sm:text-sm">
                    Pay Using QR Code
                </button>
            </div>
        </div>

        <div id="upi-cancel-wrap" class="pt-1">
            <button type="button" onclick="cancelUpiRedirect()" class="btn-bold w-full py-2.5 px-4 bg-purple-900/80 hover:bg-purple-800 text-purple-100 text-xs border border-purple-500/30">
                Cancel
            </button>
        </div>
    </div>
</div>

<!-- Step 1: Submitting Loading Popup -->
<div id="payment-loading-popup" class="fixed inset-0 z-50 hidden bg-black/85 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="glass-card max-w-sm w-full rounded-3xl p-8 border border-purple-500/45 text-center flex flex-col items-center gap-4 shadow-2xl pop-animate">
        <div class="w-14 h-14 border-4 border-purple-900 border-t-purple-400 rounded-full animate-spin"></div>
        <h3 class="text-xl font-black text-white">Submitting Your Payment...</h3>
        <p class="text-xs sm:text-sm text-purple-200/80">Please wait while we securely record your payment details.</p>
    </div>
</div>

<!-- Step 2A: Payment Success Popup with Animated Green Checkmark -->
<div id="payment-success-popup" class="fixed inset-0 z-50 hidden bg-black/85 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="glass-card max-w-sm w-full rounded-3xl p-7 border border-emerald-500/45 text-center flex flex-col items-center gap-4 shadow-2xl pop-animate">
        <div class="check-ring w-16 h-16 rounded-full bg-emerald-500/15 border border-emerald-400/50 flex items-center justify-center">
            <svg class="w-9 h-9 text-emerald-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                <path class="check-path" d="M5 13l4 4L19 7"></path>
            </svg>
        </div>
        <h3 class="text-xl font-black text-white">Payment Submitted Successfully!</h3>
        <p class="text-xs sm:text-sm text-purple-100/85 leading-relaxed">
            Your payment details have been submitted successfully. Your payment is now pending verification.
        </p>
        <p id="success-order-ref" class="text-[11px] font-mono text-emerald-300 bg-emerald-950/60 px-3 py-1 rounded-lg border border-emerald-500/30 hidden"></p>
        <button type="button" id="payment-done-btn" onclick="finishPaymentSuccess()" class="btn-bold w-full py-3.5 px-5 bg-emerald-600 hover:bg-emerald-500 text-white text-sm shadow-lg border border-emerald-400/40 mt-1">
            Done
        </button>
    </div>
</div>

<!-- Step 2B: Payment Error Popup -->
<div id="payment-error-popup" class="fixed inset-0 z-50 hidden bg-black/85 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="glass-card max-w-sm w-full rounded-3xl p-7 border border-red-500/45 text-center flex flex-col items-center gap-4 shadow-2xl pop-animate">
        <div class="w-14 h-14 rounded-full bg-red-500/15 border border-red-400/40 flex items-center justify-center text-red-400 text-2xl">
            <i class="fa-solid fa-triangle-exclamation"></i>
        </div>
        <h3 class="text-xl font-black text-white">Submission Failed</h3>
        <p id="payment-error-message" class="text-xs sm:text-sm text-red-200/90 leading-relaxed">
            Unable to submit payment details. Please check your inputs and try again.
        </p>
        <button type="button" onclick="closePaymentErrorPopup()" class="btn-bold w-full py-3 px-5 bg-red-600 hover:bg-red-500 text-white text-sm shadow-lg border border-red-400/40">
            Try Again
        </button>
    </div>
</div>

<script>
const UPI_APP_META = {{ upi_logos | tojson | safe }};
const UPI_ID_VAL = {{ config.upi_id | tojson | safe }};
const UPI_NAME_VAL = {{ config.upi_name | tojson | safe }};
const UPI_AMOUNT_VAL = {{ plan.price | tojson | safe }};
const PLAN_TITLE_VAL = {{ plan.title | tojson | safe }};

let upiTimer = null;
let upiDetectTimer = null;
let isSubmittingPayment = false;
let nextSuccessRedirect = '/profile';

function handleUpiLogoError(imgEl, label) {
    const fb = imgEl.getAttribute('data-fallback');
    if (fb && imgEl.src !== fb && !imgEl.dataset.fbTried) {
        imgEl.dataset.fbTried = '1';
        imgEl.src = fb;
        return;
    }
    imgEl.style.display = 'none';
    const nextSpan = imgEl.nextElementSibling;
    if (nextSpan) {
        if (label) nextSpan.textContent = label.split(' ')[0];
        nextSpan.classList.remove('hidden');
        nextSpan.style.display = 'inline';
    }
}

function buildUpiDeepLink(appKey) {
    const pa = encodeURIComponent(UPI_ID_VAL);
    const pn = encodeURIComponent(UPI_NAME_VAL);
    const am = encodeURIComponent(UPI_AMOUNT_VAL);
    const tr = encodeURIComponent('DH' + Date.now());
    const tn = encodeURIComponent(PLAN_TITLE_VAL);
    const q = `pa=${pa}&pn=${pn}&am=${am}&cu=INR&tr=${tr}&tn=${tn}`;
    if (appKey === 'phonepe') return `phonepe://pay?${q}`;
    if (appKey === 'gpay') return `tez://upi/pay?${q}`;
    if (appKey === 'paytm') return `paytmmp://pay?${q}`;
    return `upi://pay?${q}`;
}

function showNoAppFound() {
    document.getElementById('upi-loading-state').classList.add('hidden');
    document.getElementById('upi-cancel-wrap').classList.add('hidden');
    document.getElementById('upi-redirect-title').textContent = 'No Payment App Found';
    document.getElementById('upi-unavailable-state').classList.remove('hidden');
}

function startUpiRedirect(appKey, appLabel) {
    clearTimeout(upiTimer);
    clearTimeout(upiDetectTimer);
    const meta = UPI_APP_META[appKey] || UPI_APP_META.bhim;
    const modalImg = document.getElementById('upi-modal-logo-img');
    const modalFb = document.getElementById('upi-modal-logo-fallback');
    modalImg.style.display = 'block';
    modalImg.dataset.fbTried = '';
    modalImg.setAttribute('data-fallback', meta.fallback_url || '');
    modalImg.src = meta.logo_url;
    modalFb.classList.add('hidden');
    modalFb.style.display = 'none';

    document.getElementById('upi-redirect-title').textContent = `Redirecting to ${appLabel}...`;
    document.getElementById('upi-loading-state').classList.remove('hidden');
    document.getElementById('upi-cancel-wrap').classList.remove('hidden');
    document.getElementById('upi-unavailable-state').classList.add('hidden');
    document.getElementById('upi-redirect-modal').classList.remove('hidden');

    const targetUrl = buildUpiDeepLink(appKey);

    upiTimer = setTimeout(() => {
        let pageLeft = false;
        const onVisChange = () => {
            if (document.hidden) pageLeft = true;
        };
        document.addEventListener('visibilitychange', onVisChange, { once: true });

        try {
            window.location.href = targetUrl;
        } catch (e) {
            showNoAppFound();
            return;
        }

        upiDetectTimer = setTimeout(() => {
            document.removeEventListener('visibilitychange', onVisChange);
            if (!pageLeft) {
                showNoAppFound();
            } else {
                document.getElementById('upi-redirect-modal').classList.add('hidden');
            }
        }, 1800);
    }, 2200);
}

function tryAnotherUpiApp() {
    clearTimeout(upiTimer);
    clearTimeout(upiDetectTimer);
    document.getElementById('upi-redirect-modal').classList.add('hidden');
}

function useQrCodeFallback() {
    clearTimeout(upiTimer);
    clearTimeout(upiDetectTimer);
    document.getElementById('upi-redirect-modal').classList.add('hidden');
    document.getElementById('qr-fallback-box').scrollIntoView({ behavior: 'smooth', block: 'center' });
}

function cancelUpiRedirect() {
    clearTimeout(upiTimer);
    clearTimeout(upiDetectTimer);
    document.getElementById('upi-redirect-modal').classList.add('hidden');
}

function showPaymentErrorPopup(msg) {
    document.getElementById('payment-loading-popup').classList.add('hidden');
    document.getElementById('payment-success-popup').classList.add('hidden');
    document.getElementById('payment-error-message').textContent = msg || 'Unable to submit payment details. Please try again.';
    document.getElementById('payment-error-popup').classList.remove('hidden');
}

function closePaymentErrorPopup() {
    document.getElementById('payment-error-popup').classList.add('hidden');
}

function finishPaymentSuccess() {
    window.location.href = nextSuccessRedirect;
}

async function handlePaymentSubmit(e) {
    e.preventDefault();
    if (isSubmittingPayment) return;

    const form = e.currentTarget;
    const submitBtn = document.getElementById('submit-payment-btn');
    const utrVal = (document.getElementById('utr-input').value || '').trim();
    const fileInput = document.getElementById('screenshot-input');

    if (utrVal.length < 8) {
        showPaymentErrorPopup('Please enter a valid UTR / Transaction Reference Number (at least 8 characters).');
        return;
    }
    if (!fileInput.files || !fileInput.files.length) {
        showPaymentErrorPopup('Please select a payment screenshot before submitting.');
        return;
    }

    isSubmittingPayment = true;
    submitBtn.disabled = true;
    document.getElementById('payment-loading-popup').classList.remove('hidden');

    try {
        const formData = new FormData(form);
        const res = await fetch(form.action, {
            method: 'POST',
            body: formData,
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
                'Accept': 'application/json'
            }
        });

        const data = await res.json().catch(() => ({}));
        document.getElementById('payment-loading-popup').classList.add('hidden');

        if (!res.ok || !data.ok) {
            isSubmittingPayment = false;
            submitBtn.disabled = false;
            showPaymentErrorPopup(data.error || 'Payment submission could not be confirmed by the server.');
            return;
        }

        if (data.order_id) {
            const refEl = document.getElementById('success-order-ref');
            refEl.textContent = 'Order ID: ' + data.order_id;
            refEl.classList.remove('hidden');
        }
        if (data.redirect_url) {
            nextSuccessRedirect = data.redirect_url;
        }
        document.getElementById('payment-success-popup').classList.remove('hidden');
    } catch (err) {
        isSubmittingPayment = false;
        submitBtn.disabled = false;
        showPaymentErrorPopup('Network error while submitting payment. Please check your connection and try again.');
    }
}
</script>
""")

SHORTS_HTML = BASE_HEAD.replace('{% block content %}{% endblock %}', """
<style>
    .reels-viewport {
        height: calc(100dvh - 106px);
        overflow-y: auto;
        scroll-snap-type: y mandatory;
        scroll-behavior: smooth;
        -webkit-overflow-scrolling: touch;
        overscroll-behavior-y: contain;
        scrollbar-width: none;
    }
    .reels-viewport::-webkit-scrollbar { display: none; }
    .reel-slide {
        height: 100%;
        width: 100%;
        scroll-snap-align: start;
        scroll-snap-stop: always;
        transform: translate3d(0, 0, 0);
        will-change: transform;
    }
    @keyframes pausePulse {
        0% { opacity: 0; transform: scale(0.75); }
        25% { opacity: 1; transform: scale(1); }
        85% { opacity: 1; transform: scale(1); }
        100% { opacity: 0; transform: scale(1.12); }
    }
    .pause-anim-active {
        animation: pausePulse 0.75s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }
</style>

<div class="w-full flex justify-center bg-black">
    {% if shorts %}
    <div id="reels-viewport" class="reels-viewport w-full max-w-[460px] relative">
        {% for item in shorts %}
        <div class="reel-slide relative flex items-center justify-center bg-black select-none" onclick="togglePlayPause(this)">
            <video
                data-plan-id="{{ item.plan_id }}"
                data-src="{{ item.video_url }}"
                src="{{ item.video_url }}"
                playsinline
                webkit-playsinline
                loop
                muted
                preload="{% if loop.index0 == 0 %}auto{% else %}metadata{% endif %}"
                oncontextmenu="return false;"
                class="reels-video w-full h-full object-contain bg-black pointer-events-none"
            ></video>

            <!-- Center Pause / Play Animation Badge -->
            <div class="reel-state-badge pointer-events-none absolute inset-0 z-10 flex items-center justify-center opacity-0">
                <div class="w-16 h-16 rounded-full bg-black/70 border border-white/25 flex items-center justify-center text-white text-2xl shadow-2xl">
                    <i class="reel-state-icon fa-solid fa-pause"></i>
                </div>
            </div>

            <!-- Minimal Right Thumbs-Up Control -->
            <div class="absolute right-3 bottom-24 z-20 flex flex-col items-center gap-1" onclick="event.stopPropagation();">
                <button
                    type="button"
                    onclick="toggleReelLike({{ item.plan_id }}, this);"
                    aria-label="Thumbs up"
                    class="w-10 h-10 rounded-full flex items-center justify-center text-base transition-transform active:scale-90 {% if item.user_liked %}bg-purple-600 text-white shadow-lg{% else %}bg-black/65 text-white/90 border border-white/20{% endif %}"
                >
                    <i class="fa-solid fa-thumbs-up"></i>
                </button>
                <span class="reel-like-count text-[11px] font-extrabold text-white drop-shadow">{{ item.real_likes }}</span>
                <span class="text-[10px] font-bold text-amber-300 drop-shadow">{{ item.sample_count }}</span>
            </div>

            <!-- Minimal Bottom Bar: Plan Name, Price & Buy Now -->
            <div class="absolute inset-x-0 bottom-0 z-20 p-3.5 bg-gradient-to-t from-black/90 via-black/55 to-transparent flex items-center justify-between gap-3" onclick="event.stopPropagation();">
                <div class="min-w-0">
                    <div class="text-sm sm:text-base font-black text-white truncate drop-shadow">{{ item.title }}</div>
                    <div class="text-sm font-extrabold text-purple-200 drop-shadow">₹{{ item.price }}</div>
                </div>
                <a href="/payment/{{ item.plan_id }}" class="btn-bold px-4 py-2.5 shiny-btn text-white text-xs sm:text-sm shrink-0 shadow-xl border border-purple-400/40">
                    Buy Now
                </a>
            </div>
        </div>
        {% endfor %}
    </div>
    {% else %}
    <div class="py-20 px-4 text-center text-sm text-purple-200/75">
        No demo videos available.
    </div>
    {% endif %}
</div>

<script>
(function() {
    const viewport = document.getElementById('reels-viewport');
    const slides = Array.from(document.querySelectorAll('.reel-slide'));
    const videos = Array.from(document.querySelectorAll('.reels-video'));
    if (!viewport || !videos.length) return;

    let activeIndex = 0;

    function applyPlaybackState(idx) {
        activeIndex = Math.max(0, Math.min(videos.length - 1, idx));
        const nextIdx = activeIndex + 1;

        videos.forEach((vid, i) => {
            if (i === activeIndex) {
                vid.preload = 'auto';
                vid.play().catch(() => {});
            } else {
                vid.pause();
                vid.preload = (i === nextIdx) ? 'auto' : 'metadata';
            }
        });
    }

    const io = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
            if (entry.isIntersecting && entry.intersectionRatio >= 0.65) {
                const idx = slides.indexOf(entry.target);
                if (idx !== -1 && idx !== activeIndex) {
                    applyPlaybackState(idx);
                }
            }
        });
    }, { root: viewport, threshold: [0.65] });

    slides.forEach((s) => io.observe(s));
    applyPlaybackState(0);
})();

function triggerPauseAnimation(slideEl, isPaused) {
    const badge = slideEl.querySelector('.reel-state-badge');
    const icon = slideEl.querySelector('.reel-state-icon');
    if (!badge || !icon) return;
    icon.className = isPaused ? 'reel-state-icon fa-solid fa-pause' : 'reel-state-icon fa-solid fa-play';
    badge.classList.remove('pause-anim-active');
    void badge.offsetWidth;
    badge.classList.add('pause-anim-active');
}

function togglePlayPause(slideEl) {
    const vid = slideEl.querySelector('.reels-video');
    if (!vid) return;
    vid.muted = false;
    if (vid.paused) {
        vid.play().catch(() => {});
        triggerPauseAnimation(slideEl, false);
    } else {
        vid.pause();
        triggerPauseAnimation(slideEl, true);
    }
}

async function toggleReelLike(planId, btnEl) {
    try {
        const res = await fetch(`/api/shorts/like/${planId}`, { method: 'POST' });
        if (!res.ok) return;
        const data = await res.json();
        const wrap = btnEl.parentElement;
        const countEl = wrap.querySelector('.reel-like-count');
        if (countEl) countEl.textContent = data.real_likes;
        if (data.liked) {
            btnEl.className = 'w-10 h-10 rounded-full flex items-center justify-center text-base transition-transform active:scale-90 bg-purple-600 text-white shadow-lg';
        } else {
            btnEl.className = 'w-10 h-10 rounded-full flex items-center justify-center text-base transition-transform active:scale-90 bg-black/65 text-white/90 border border-white/20';
        }
    } catch (e) {
        console.error(e);
    }
}
</script>
""")

PROFILE_HTML = BASE_HEAD.replace('{% block content %}{% endblock %}', """
<section class="max-w-5xl mx-auto px-4 py-10 sm:py-12 pb-12 space-y-8">
    <!-- User Identity Card -->
    <div class="glass-card rounded-3xl p-6 sm:p-8 border border-purple-500/40 flex flex-col sm:flex-row items-center justify-between gap-6 shadow-2xl">
        <div class="flex flex-col sm:flex-row items-center gap-5 text-center sm:text-left">
            <img src="{{ avatar_url }}" alt="{{ profile.display_name }}" loading="lazy" decoding="async" class="w-20 h-20 sm:w-24 sm:h-24 rounded-2xl bg-purple-950 border border-purple-400/40 p-1 shrink-0">
            <div class="space-y-1">
                <h1 id="profile-username-display" class="text-2xl sm:text-3xl font-black text-white">{{ profile.display_name }}</h1>
                <p class="text-xs sm:text-sm font-mono text-purple-300">UID: <strong class="text-white">{{ profile.uid }}</strong></p>
                <p class="text-xs text-purple-200/70">Account Created: {{ profile.created_at.strftime('%Y-%m-%d %H:%M UTC') }}</p>
            </div>
        </div>
        <button type="button" onclick="openUsernameModal()" class="btn-bold px-4 py-2.5 shiny-btn text-white text-xs sm:text-sm shadow-lg border border-purple-400/40 shrink-0">
            Change Username
        </button>
    </div>

    <!-- Summary Stats -->
    <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div class="glass-card rounded-2xl p-5 border border-purple-500/35">
            <span class="text-xs uppercase font-bold text-purple-400">Total Purchased Plans</span>
            <p class="text-2xl sm:text-3xl font-black text-white mt-1">{{ total_purchased }}</p>
        </div>
        <div class="glass-card rounded-2xl p-5 border border-purple-500/35">
            <span class="text-xs uppercase font-bold text-emerald-400">Total Successful Payments</span>
            <p class="text-2xl sm:text-3xl font-black text-white mt-1">₹{{ total_successful_payments }}</p>
        </div>
    </div>

    <!-- Purchase History -->
    <div class="glass-card rounded-3xl border border-purple-500/40 overflow-hidden shadow-2xl">
        <div class="p-5 border-b border-purple-900/50 font-black text-white text-base">Purchase History</div>
        <div class="overflow-x-auto">
            <table class="w-full text-left border-collapse text-xs sm:text-sm">
                <thead>
                    <tr class="bg-purple-950/60 text-purple-300 text-[10px] sm:text-xs uppercase border-b border-purple-900/50">
                        <th class="p-3 sm:p-4">Plan Name</th>
                        <th class="p-3 sm:p-4">Purchase Date</th>
                        <th class="p-3 sm:p-4">Amount Paid</th>
                        <th class="p-3 sm:p-4">Payment Status</th>
                        <th class="p-3 sm:p-4">UTR Reference</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-purple-900/30">
                    {% for order in orders %}
                    <tr class="hover:bg-purple-900/10 transition">
                        <td class="p-3 sm:p-4 font-bold text-white">{{ order.plan_name }}</td>
                        <td class="p-3 sm:p-4 text-purple-200/80">{{ order.created_at.strftime('%Y-%m-%d %H:%M') }}</td>
                        <td class="p-3 sm:p-4 font-bold text-white">₹{{ order.amount }}</td>
                        <td class="p-3 sm:p-4">
                            <span class="px-2.5 py-1 rounded-full text-[11px] font-bold {% if order.status == 'Approved' %}bg-emerald-950 text-emerald-300 border border-emerald-500/30{% elif order.status == 'Rejected' %}bg-red-950 text-red-300 border border-red-500/30{% else %}bg-amber-950 text-amber-300 border border-amber-500/30{% endif %}">
                                {{ order.status }}
                            </span>
                        </td>
                        <td class="p-3 sm:p-4 font-mono text-purple-300">{{ order.utr }}</td>
                    </tr>
                    {% else %}
                    <tr>
                        <td colspan="5" class="p-8 text-center text-purple-300/60">No purchases recorded for this profile yet.</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</section>

<!-- Change Username Modal -->
<div id="username-modal" class="fixed inset-0 z-50 hidden bg-black/85 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="glass-card max-w-sm w-full rounded-3xl p-6 border border-purple-500/45 space-y-4 shadow-2xl pop-animate">
        <div class="flex items-center justify-between">
            <h2 class="text-lg font-black text-white">Change Username</h2>
            <button type="button" onclick="closeUsernameModal()" class="text-purple-300 hover:text-white text-xl"><i class="fa-solid fa-xmark"></i></button>
        </div>
        <div class="space-y-3">
            <input type="text" id="new-username-input" value="{{ profile.display_name }}" maxlength="24" class="w-full px-4 py-3 rounded-xl bg-purple-950/70 border border-purple-500/35 text-white text-sm font-mono focus:outline-none focus:border-purple-400">
            <p id="username-feedback" class="text-xs text-red-300 hidden"></p>
            <div class="flex gap-2.5 pt-1">
                <button type="button" onclick="submitNewUsername()" class="btn-bold flex-1 py-3 px-4 shiny-btn text-white text-xs sm:text-sm">Save</button>
                <button type="button" onclick="closeUsernameModal()" class="btn-bold py-3 px-4 bg-purple-950 text-purple-200 text-xs sm:text-sm">Cancel</button>
            </div>
        </div>
    </div>
</div>

<script>
function openUsernameModal() {
    const fb = document.getElementById('username-feedback');
    fb.classList.add('hidden');
    fb.textContent = '';
    document.getElementById('username-modal').classList.remove('hidden');
}
function closeUsernameModal() {
    document.getElementById('username-modal').classList.add('hidden');
}
async function submitNewUsername() {
    const inputEl = document.getElementById('new-username-input');
    const fb = document.getElementById('username-feedback');
    const uname = (inputEl.value || '').trim();
    try {
        const res = await fetch('/api/profile/username', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username: uname })
        });
        const data = await res.json();
        if (!res.ok || !data.ok) {
            fb.textContent = data.error || 'Could not update username.';
            fb.classList.remove('hidden');
            return;
        }
        document.getElementById('profile-username-display').textContent = data.username;
        closeUsernameModal();
    } catch (e) {
        fb.textContent = 'Network error while saving username.';
        fb.classList.remove('hidden');
    }
}
</script>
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
<div class="max-w-7xl mx-auto px-4 py-6 sm:py-8 overflow-hidden space-y-6">
    <div class="flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
            <h1 class="text-2xl sm:text-3xl font-black text-white">Admin Dashboard</h1>
            <p class="text-purple-300/70 text-xs sm:text-sm">Review payment orders first or manage UPI, plans, and demo videos.</p>
        </div>
        <div class="flex flex-wrap items-center gap-2">
            <a href="#admin-payments-section" class="btn-bold px-3.5 py-2 shiny-btn text-white text-xs shadow-md">
                <i class="fa-solid fa-receipt mr-1"></i> Payments ({{ stats.pending }} Pending)
            </a>
            <a href="#admin-upi-section" class="btn-bold px-3 py-2 bg-purple-900/70 hover:bg-purple-800 text-purple-100 text-xs border border-purple-500/30">
                UPI ID
            </a>
            <a href="#admin-plans-section" class="btn-bold px-3 py-2 bg-purple-900/70 hover:bg-purple-800 text-purple-100 text-xs border border-purple-500/30">
                Plans
            </a>
            <a href="/admin/logout" class="btn-bold px-3 py-2 bg-red-950/80 hover:bg-red-900 text-red-200 text-xs border border-red-500/30">
                Logout
            </a>
        </div>
    </div>

    {% with messages = get_flashed_messages(with_categories=true) %}
      {% if messages %}
        <div class="space-y-2">
          {% for category, message in messages %}
            <div class="p-3.5 rounded-xl text-xs sm:text-sm font-bold {% if category == 'error' %}bg-red-950/80 text-red-200 border border-red-500/40{% else %}bg-emerald-950/80 text-emerald-200 border border-emerald-500/40{% endif %}">
              {{ message }}
            </div>
          {% endfor %}
        </div>
      {% endif %}
    {% endwith %}

    <!-- Stats Grid -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-3 sm:gap-4">
        <div class="glass-card p-4 rounded-2xl border border-purple-500/30">
            <span class="text-[11px] text-purple-400 font-semibold uppercase">Total Visits</span>
            <h3 class="text-xl sm:text-2xl font-black text-white mt-1">{{ stats.visits }}</h3>
        </div>
        <a href="#admin-payments-section" class="glass-card p-4 rounded-2xl border border-amber-500/40 hover:border-amber-400 transition block">
            <span class="text-[11px] text-amber-400 font-semibold uppercase">Pending Payments</span>
            <h3 class="text-xl sm:text-2xl font-black text-white mt-1">{{ stats.pending }}</h3>
        </a>
        <div class="glass-card p-4 rounded-2xl border border-purple-500/30">
            <span class="text-[11px] text-emerald-400 font-semibold uppercase">Approved</span>
            <h3 class="text-xl sm:text-2xl font-black text-white mt-1">{{ stats.approved }}</h3>
        </div>
        <div class="glass-card p-4 rounded-2xl border border-purple-500/30">
            <span class="text-[11px] text-blue-400 font-semibold uppercase">Revenue</span>
            <h3 class="text-xl sm:text-2xl font-black text-white mt-1">₹{{ stats.revenue }}</h3>
        </div>
    </div>

    <!-- Payment Orders Table Placed Prominently for Fast Approval -->
    <div id="admin-payments-section" class="glass-card rounded-2xl border border-purple-500/40 overflow-hidden shadow-2xl scroll-mt-20">
        <div class="p-4 sm:p-5 border-b border-purple-900/50 flex items-center justify-between gap-2">
            <span class="font-black text-white text-sm sm:text-base">Plan Payment Orders & UTR Submissions</span>
            <span class="text-xs font-bold text-amber-300">{{ stats.pending }} Pending</span>
        </div>
        <div class="overflow-x-auto">
            <table class="w-full text-left border-collapse text-xs sm:text-sm">
                <thead>
                    <tr class="bg-purple-950/60 text-purple-300 text-[10px] sm:text-xs uppercase border-b border-purple-900/50">
                        <th class="p-3 sm:p-4">Order ID / Date</th>
                        <th class="p-3 sm:p-4">User UID</th>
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
                        <td class="p-3 sm:p-4 font-mono text-purple-200">{{ order.user_uid or '-' }}</td>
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
                    <tr><td colspan="8" class="p-8 text-center text-purple-400/60">No plan payment orders submitted yet.</td></tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>

    <!-- Change UPI ID Section -->
    <div id="admin-upi-section" class="glass-card rounded-3xl p-5 sm:p-6 border border-purple-500/40 shadow-xl space-y-4 scroll-mt-20">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
            <h2 class="text-lg sm:text-xl font-black text-white">Change UPI ID</h2>
            <span class="text-xs font-mono px-3 py-1.5 rounded-xl bg-purple-950 text-emerald-300 border border-emerald-500/30">
                Active UPI ID: <strong>{{ config.upi_id }}</strong>
            </span>
        </div>
        <form action="/admin/upi/update" method="POST" class="grid grid-cols-1 md:grid-cols-3 gap-4 items-end">
            <div>
                <label class="block text-xs font-bold uppercase text-purple-300 mb-1.5">New UPI ID *</label>
                <input type="text" name="new_upi_id" required placeholder="merchant@bank" class="w-full px-4 py-3 rounded-xl bg-purple-950/60 border border-purple-500/30 text-white text-sm font-mono">
            </div>
            <div>
                <label class="block text-xs font-bold uppercase text-purple-300 mb-1.5">Merchant / Payee Name</label>
                <input type="text" name="upi_name" value="{{ config.upi_name }}" class="w-full px-4 py-3 rounded-xl bg-purple-950/60 border border-purple-500/30 text-white text-sm">
            </div>
            <div>
                <button type="submit" class="btn-bold w-full py-3 px-5 shiny-btn text-white text-xs sm:text-sm shadow-lg border border-purple-400/40">
                    Save Changes
                </button>
            </div>
        </form>
    </div>

    <!-- Plans Management -->
    <div id="admin-plans-section" class="glass-card rounded-3xl p-5 sm:p-6 border border-purple-500/40 shadow-xl space-y-5 scroll-mt-20">
        <div class="flex items-center justify-between gap-2">
            <h2 class="text-lg sm:text-xl font-black text-white">Plans & Demo Videos ({{ plans|length }})</h2>
            <button type="button" onclick="openPlanModal()" class="btn-bold px-4 py-2.5 shiny-btn text-white text-xs sm:text-sm shadow-lg">
                <i class="fa-solid fa-plus mr-1"></i> Add Plan
            </button>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {% for p in plans %}
            <div class="glass-card rounded-2xl p-4 border border-purple-500/30 flex flex-col justify-between space-y-3">
                <div class="space-y-1.5">
                    <div class="flex items-center justify-between gap-2">
                        <span class="text-xs font-black px-2.5 py-0.5 rounded-full {% if p.enabled %}bg-emerald-950 text-emerald-300 border border-emerald-500/30{% else %}bg-red-950 text-red-300 border border-red-500/30{% endif %}">
                            {% if p.enabled %}Active{% else %}Inactive{% endif %}
                        </span>
                        <span class="text-sm font-black text-white">₹{{ p.price }}</span>
                    </div>
                    <h3 class="text-base font-black text-white">{{ p.title }}</h3>
                    <p class="text-xs text-purple-200/75">Videos: {{ p.videos_count }} • Validity: {{ p.validity }}</p>
                    <p class="text-[11px] font-mono text-purple-300/80 truncate">Demo URLs: {{ p.demo_video_urls or 'None' }}</p>
                </div>
                <div class="flex items-center gap-2 pt-2 border-t border-purple-900/40">
                    <button type="button" onclick='editPlan({{ p | tojson | safe }})' class="btn-bold flex-1 py-2 px-3 bg-purple-800 hover:bg-purple-700 text-white text-xs">
                        Edit Plan
                    </button>
                    <a href="/admin/plan/delete/{{ p.id }}" onclick="return confirm('Delete this plan?');" class="btn-bold py-2 px-3 bg-red-950 hover:bg-red-900 text-red-200 text-xs">
                        Delete
                    </a>
                </div>
            </div>
            {% endfor %}
        </div>
    </div>
</div>

<!-- Add / Edit Plan Modal -->
<div id="admin-plan-modal" class="fixed inset-0 z-50 hidden bg-black/85 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
    <div class="glass-card max-w-xl w-full rounded-3xl p-6 border border-purple-500/40 space-y-4 shadow-2xl pop-animate">
        <div class="flex items-center justify-between">
            <h3 id="admin-plan-modal-title" class="text-lg font-black text-white">Add Plan</h3>
            <button type="button" onclick="closePlanModal()" class="text-purple-300 hover:text-white text-xl"><i class="fa-solid fa-xmark"></i></button>
        </div>
        <form action="/admin/plan/save" method="POST" class="space-y-3.5">
            <input type="hidden" name="plan_id" id="admin_plan_id">
            <div>
                <label class="block text-xs font-bold uppercase text-purple-300 mb-1">Plan Name *</label>
                <input type="text" name="title" id="admin_plan_title" required class="w-full px-3.5 py-2.5 rounded-xl bg-purple-950/60 border border-purple-500/30 text-white text-sm">
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <div>
                    <label class="block text-xs font-bold uppercase text-purple-300 mb-1">Price (₹) *</label>
                    <input type="number" name="price" id="admin_plan_price" required class="w-full px-3.5 py-2.5 rounded-xl bg-purple-950/60 border border-purple-500/30 text-white text-sm">
                </div>
                <div>
                    <label class="block text-xs font-bold uppercase text-purple-300 mb-1">Videos *</label>
                    <input type="text" name="videos_count" id="admin_plan_videos" required class="w-full px-3.5 py-2.5 rounded-xl bg-purple-950/60 border border-purple-500/30 text-white text-sm">
                </div>
                <div>
                    <label class="block text-xs font-bold uppercase text-purple-300 mb-1">Validity *</label>
                    <input type="text" name="validity" id="admin_plan_validity" required class="w-full px-3.5 py-2.5 rounded-xl bg-purple-950/60 border border-purple-500/30 text-white text-sm">
                </div>
            </div>
            <div>
                <label class="block text-xs font-bold uppercase text-purple-300 mb-1">Image URL *</label>
                <input type="text" name="image_url" id="admin_plan_image" required class="w-full px-3.5 py-2.5 rounded-xl bg-purple-950/60 border border-purple-500/30 text-white text-sm">
            </div>
            <div>
                <label class="block text-xs font-bold uppercase text-purple-300 mb-1">Demo Video URLs (Comma-Separated)</label>
                <input type="text" name="demo_video_urls" id="admin_plan_demos" placeholder="https://.../demo1.mp4, https://.../demo2.mp4" class="w-full px-3.5 py-2.5 rounded-xl bg-purple-950/60 border border-purple-500/30 text-white text-xs font-mono">
            </div>
            <div>
                <label class="block text-xs font-bold uppercase text-purple-300 mb-1">Description *</label>
                <textarea name="description" id="admin_plan_desc" rows="3" required class="w-full px-3.5 py-2.5 rounded-xl bg-purple-950/60 border border-purple-500/30 text-white text-sm"></textarea>
            </div>
            <label class="flex items-center gap-2 text-xs font-bold text-purple-200">
                <input type="checkbox" name="enabled" id="admin_plan_enabled" checked class="w-4 h-4 accent-purple-600">
                Active Plan
            </label>
            <div class="flex gap-2.5 pt-2">
                <button type="submit" class="btn-bold flex-1 py-3 px-4 shiny-btn text-white text-sm">Save Plan</button>
                <button type="button" onclick="closePlanModal()" class="btn-bold py-3 px-4 bg-purple-950 text-purple-200 text-sm">Cancel</button>
            </div>
        </form>
    </div>
</div>

<script>
function openPlanModal() {
    document.getElementById('admin-plan-modal-title').textContent = 'Add Plan';
    document.getElementById('admin_plan_id').value = '';
    document.getElementById('admin_plan_title').value = '';
    document.getElementById('admin_plan_price').value = '99';
    document.getElementById('admin_plan_videos').value = '10000+';
    document.getElementById('admin_plan_validity').value = '180 days';
    document.getElementById('admin_plan_image').value = '';
    document.getElementById('admin_plan_demos').value = '';
    document.getElementById('admin_plan_desc').value = '';
    document.getElementById('admin_plan_enabled').checked = true;
    document.getElementById('admin-plan-modal').classList.remove('hidden');
}

function editPlan(p) {
    document.getElementById('admin-plan-modal-title').textContent = 'Edit Plan';
    document.getElementById('admin_plan_id').value = p.id;
    document.getElementById('admin_plan_title').value = p.title;
    document.getElementById('admin_plan_price').value = p.price;
    document.getElementById('admin_plan_videos').value = p.videos_count;
    document.getElementById('admin_plan_validity').value = p.validity;
    document.getElementById('admin_plan_image').value = p.image_url;
    document.getElementById('admin_plan_demos').value = p.demo_video_urls || '';
    document.getElementById('admin_plan_desc').value = p.description;
    document.getElementById('admin_plan_enabled').checked = !!p.enabled;
    document.getElementById('admin-plan-modal').classList.remove('hidden');
}

function closePlanModal() {
    document.getElementById('admin-plan-modal').classList.add('hidden');
}
</script>
""")

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
