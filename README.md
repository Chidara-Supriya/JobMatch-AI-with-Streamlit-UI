# 🤖 JobMatch AI – Resume Screening System

An intelligent AI-powered Resume Screening System that automates candidate evaluation using **LLMs, LangGraph workflows, and real-time web search**.

---

## 📌 Project Overview

Hiring the right candidate is time-consuming and manual. Recruiters often need to:

* Review resumes one by one
* Search candidate profiles online
* Match skills with job descriptions

👉 **JobMatch AI solves this by automating the entire screening pipeline.**

It acts like an **AI recruiter assistant** that:

1. Searches candidate information online
2. Analyzes their skills using AI
3. Scores them against a job role
4. Stores results in a database
5. Displays everything in a clean dashboard

---

## ⚙️ How It Works (Architecture)

The system follows an **Agentic Workflow (ReAct Pattern)**:

### Step-by-step flow:

1️⃣ **User Input**

* HR enters candidate details OR uploads resumes

2️⃣ **Web Search Tool**

* Finds candidate profiles (GitHub, LinkedIn, portfolio)

3️⃣ **LLM Evaluation (JD Scorer)**

* Compares candidate skills with job description
* Generates:

  * Score (0–100)
  * Strengths
  * Gaps
  * Hiring decision

4️⃣ **Database Storage**

* Saves candidate data into SQLite

5️⃣ **Verification**

* Retrieves stored data to ensure correctness

6️⃣ **Dashboard Display**

* Results shown in Streamlit UI

---

## 🚀 Features

* 🔍 Automated Candidate Evaluation
* 🌐 Real-time Web Profile Search
* 📊 AI-based Scoring System
* 🧠 Strength & Gap Analysis
* 🗄️ SQLite Database Integration
* 📂 Bulk Resume Processing
* 🖥️ Interactive Streamlit Dashboard

---

## 🏗️ Tech Stack

* Python
* LangGraph (Agent Workflow)
* Google Gemini (LLM)
* Streamlit (Frontend UI)
* SQLite (Database)
* Tavily API (Web Search)

---

## 📁 Project Structure

```id="r9o2df"
jobmatchai/
│── main.py              # LangGraph agent workflow
│── stream.py            # Streamlit dashboard
│── requirements.txt     # Dependencies
│── jobmatch.db          # Database
│── .env                 # API keys (ignored)
```

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the repository

```id="v77y02"
git clone https://github.com/yourusername/jobmatch-ai.git
cd jobmatchai
```

### 2️⃣ Create virtual environment

```id="0xv4w4"
python -m venv env
```

Activate:

**Windows**

```id="h3zqol"
env\\Scripts\\activate
```

**Mac/Linux**

```id="1oycbh"
source env/bin/activate
```

---

### 3️⃣ Install dependencies

```id="u9bl1s"
pip install -r requirements.txt
```

---

### 4️⃣ Add API Keys

Create `.env` file:

```id="3nixaj"
TAVILY_API_KEY=your_key
GOOGLE_API_KEY=your_key
```

---

### 5️⃣ Run the App

```id="t8t1k7"
streamlit run stream.py
```

---

## 📊 Example Output

* **Score:** 82/100
* **Strengths:** FastAPI, PostgreSQL
* **Gaps:** Docker, CI/CD
* **Decision:** Shortlist

---

## 🎯 Use Cases

* HR resume screening automation
* Campus hiring shortlisting
* Startup hiring pipelines
* Technical candidate evaluation

---

## 🔮 Future Enhancements

* 📄 PDF Resume Parsing
* 📊 Advanced Analytics Dashboard
* 📧 Email Automation
* 🎯 Skill-based Filtering
* 🌍 Multi-role evaluation

---

## 🤝 Contributing

Feel free to fork and contribute!

---

## 📜 License

Apache 2.0 License

---

## 👩‍💻 Author

**Chidara Supriya**

---

## ⭐ Support

If you like this project, give it a ⭐ on GitHub!
