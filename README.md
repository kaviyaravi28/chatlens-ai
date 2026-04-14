# 🚀 ChatLens AI — AI-Powered Chat Forensic Analyzer

See the Threat Behind Every Message

ChatLens AI is a cybersecurity-focused web application that analyzes chat conversations and detects potential threats such as scams, fraud, and blackmail using a hybrid approach of rule-based detection and machine learning.

------------------------------------------------

## 📖 Description

With the rapid increase in cybercrime through messaging platforms like WhatsApp and Telegram, analyzing chat data has become essential in digital investigations.

ChatLens AI helps:

- Detect suspicious messages automatically  
- Identify cyber threats (scam, fraud, blackmail)  
- Assist investigators with structured forensic reports  
- Reduce manual analysis effort  

------------------------------------------------

## ✨ Features

- Chat file upload and parsing  
- AI-based message classification (TF-IDF + Logistic Regression)  
- Scam / Fraud / Blackmail detection  
- Hinglish & Tanglish support  
- Risk scoring system  
- Timeline analysis  
- PDF forensic report generation  
- Secure system with input validation  

------------------------------------------------

## 🧠 Technologies Used

- Python, Flask  
- HTML, CSS, JavaScript  
- Scikit-learn (Machine Learning)  
- SQLite / MySQL  
- ReportLab  

------------------------------------------------

## ⚙️ Installation Guide

1. Clone the repository:

git clone https://github.com/kaviyaravi28/chatlens-ai.git

cd chatlens-ai

2. Create virtual environment:

python3 -m venv venv

3. Activate environment:

source venv/bin/activate

4. Install dependencies:

pip install -r requirements.txt

------------------------------------------------

## ▶️ How to Run

python app.py

Open browser:
http://127.0.0.1:5000

------------------------------------------------

## 📂 Project Structure

chatlens-ai/
├── app/                        # Main Application Package
│   ├── __init__.py             # App Factory & Extension Init
│   ├── models/                 # SQLAlchemy Data Models
│   ├── routes/                 # Blueprints (Controllers)
│   │   ├── analysis.py         # Chat Analysis logic
│   │   ├── auth.py             # User Login/Registration
│   │   ├── dashboard.py        # SOC Dashboard
│   │   ├── image_forensic.py   # Image analysis endpoints
│   │   └── upload.py           # File handling
│   ├── services/               # Business Logic (The "Engine")
│   │   ├── analyzer.py         # AI Threat Detection
│   │   ├── image_analyzer.py   # Forensic image processing
│   │   ├── parser.py           # Chat export parsing (txt/json)
│   │   └── report_generator.py # PDF/HTML forensic reports
│   ├── static/                 # Frontend Assets (CSS/JS/Images)
│   ├── templates/              # HTML Templates (organized by module)
│   └── utils/                  # Helper functions & validators
├── config/                     # Environment Configurations
├── reports_output/             # Generated forensic reports
├── tests/                      # Unit & Functional Tests
├── uploads/                    # Temp storage for forensic files
├── .env                        # Environment Variables (Secrets)
├── requirements.txt            # Python Dependencies
└── run.py                      # Application Entry Point


------------------------------------------------

## 🧪 Usage

1. Login to the system  
2. Upload chat file (.txt)  
3. Run analysis  
4. View detected threats  
5. Generate forensic report  

------------------------------------------------

## 📊 Example Output

- Risk Score: 85% (High Risk)  
- Detected Messages:
  "Send OTP now" → Scam  
  "I will leak your photos" → Blackmail  

- PDF report generated with analysis  

------------------------------------------------

## 🔐 Security Features

- Input validation  
- Secure file handling  
- Password hashing (bcrypt)  
- Protection against:
  - XSS  
  - SQL Injection  
  - CSRF  

------------------------------------------------

## 🚀 Future Improvements

- Deep learning-based detection  
- Real-time monitoring  
- Advanced image forensics  

------------------------------------------------

## 👨‍💻 Author

Kaviyaravi

------------------------------------------------

## 📜 License

MIT License

------------------------------------------------

## ⭐ Final Note

This project demonstrates cybersecurity concepts, digital forensics, and machine learning integration.

Suitable for academic, portfolio, and practical learning use.
