# 🧠 MindGap AI

### AI-Powered Concept Gap Detection & Learning Analysis Platform

MindGap AI is a learning analysis platform designed to help identify **what students understand and where conceptual gaps exist**.

## 🚀 Live Demo

**[🌐 Open MindGap AI](https://mindgap-learning.onrender.com)**

## ✨ Features

### 👨‍🎓 Student

* Student registration and login
* Concept-based learning analysis
* Understanding score
* Performance tracking
* Concept gap identification

### 👨‍🏫 Teacher

* Teacher authentication
* Class-level intelligence dashboard
* Student performance overview
* Concept confusion analysis
* Subject and question management

### 🎨 User Experience

* Modern responsive interface
* Dark / Light mode
* Animated Student / Teacher switch
* Animated Login / Register switch
* Password visibility toggle
* Login loading animation
* Interactive input and button effects

## 🛠️ Tech Stack

| Technology | Purpose             |
| ---------- | ------------------- |
| Python     | Backend programming |
| Flask      | Web framework       |
| SQLite     | Database            |
| HTML5      | Page structure      |
| CSS3       | UI & animations     |
| JavaScript | Interactions        |
| Jinja2     | Dynamic templates   |
| GitHub     | Source control      |
| Render     | Deployment          |

## 📸 Screenshots

### 🔐 Login & Authentication

<p align="center">
  <img src="screenshots/login.png" alt="MindGap Login" width="850">
</p>

### 👨‍🎓 Student Dashboard

<p align="center">
  <img src="screenshots/student-dashboard.png" alt="MindGap Student Dashboard" width="850">
</p>

### 👨‍🏫 Teacher Intelligence Dashboard

<p align="center">
  <img src="screenshots/teacher-dashboard.png" alt="MindGap Teacher Dashboard" width="850">
</p>

## 📁 Project Structure

```text
MindGap/
├── app.py
├── database.db
├── requirements.txt
├── static/
│   └── style.css
└── templates/
    ├── index.html
    └── ...
```

## ⚙️ Run Locally

```bash
git clone https://github.com/aashuchoudhary07/MindGap.git
cd MindGap

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt

python app.py
```

Then open the local Flask address shown in the terminal.

## 🌐 Deployment

MindGap is deployed as a Python Web Service on Render.

**Build Command**

```bash
pip install -r requirements.txt
```

**Start Command**

```bash
gunicorn app:app
```

## 🎯 Project Objective

MindGap focuses on identifying **conceptual understanding gaps**, helping students understand their weak areas and giving teachers class-level insight into concepts that may require additional attention.

## 🔮 Future Improvements

* AI-generated concept questions
* Personalized learning recommendations
* Advanced progress visualization
* Detailed teacher reports
* Production-grade persistent database
* Email notifications
* Custom domain
* Improved mobile experience

## 👨‍💻 Author

**Aashu Choudhary**

B.Tech CSE Student

---

⭐ If you find MindGap useful, consider starring the repository.

**🌐 Live Demo:** https://mindgap-learning.onrender.com
