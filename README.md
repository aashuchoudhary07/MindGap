# 🧠 MindGap AI

**MindGap AI** is an AI-powered learning analysis platform designed to
identify gaps in a student's conceptual understanding.

## ✨ Features

-   👨‍🎓 Student registration and login
-   👨‍🏫 Teacher login and dashboard
-   📚 Subject-based concept analysis
-   ❓ Concept question management
-   📊 Student performance and understanding scores
-   🌙 Dark/Light mode
-   📱 Responsive web interface

## 🛠️ Tech Stack

-   **Frontend:** HTML5, CSS3, JavaScript
-   **Backend:** Python, Flask, Jinja2
-   **Database:** SQLite
-   **Deployment:** GitHub + Render

## 📁 Project Structure

``` text
MindGap/
├── app.py
├── database.db
├── requirements.txt
├── static/
└── templates/
```

## 🚀 Run Locally

``` bash
git clone https://github.com/aashuchoudhary07/MindGap.git
cd MindGap
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## 🌐 Render Deployment

**Build Command**

``` bash
pip install -r requirements.txt
```

**Start Command**

``` bash
gunicorn app:app
```

## 🎯 Project Goal

MindGap focuses on understanding **which concepts a student understands
and where conceptual gaps may exist**, helping make learning analysis
more meaningful.

## 🔮 Future Improvements

-   AI-generated concept questions
-   Personalized learning recommendations
-   Progress charts and analytics
-   Detailed teacher reports
-   Production-grade persistent database
-   Custom domain and improved mobile experience

## 👨‍💻 Author

**Aashu Choudhary**\
B.Tech CSE Student

⭐ If you like the project, consider starring the repository!
