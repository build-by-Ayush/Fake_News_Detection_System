# InstaVerify - Fake News Detection System

**InstaVerify** is an AI-powered fake news detection system that identifies misinformation in news headlines with **93% accuracy**. Built using Machine Learning and Natural Language Processing, it provides both a web interface and a desktop widget for real-time news verification.

---

## 🌟 Features

- **High Accuracy**: Achieves 93% accuracy using Passive Aggressive Classifier
- **Dual Interface**:
  - Web application for detailed verification
  - Desktop widget for quick, on-the-go checks
- **Smart Database Integration**: Stores user feedback for faster future predictions
- **Real-time Prediction**: Instant results using TF-IDF vectorization
- **User Feedback System**: Continuous learning through user corrections
- **SQL Server Integration**: Persistent storage of verified headlines

---

## 📋 Table of Contents

- [Problem Statement](#problem-statement)
- [System Architecture](#system-architecture)
- [Technologies Used](#technologies-used)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Model Performance](#model-performance)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Problem Statement

In today's digital age, the rapid spread of fake news through social media and online platforms has become a critical challenge. Misinformation can influence public opinion, create social unrest, and undermine trust in credible sources. **InstaVerify** addresses this by providing:

- An accessible tool to verify news authenticity in real-time
- A simple interface suitable for both technical and non-technical users
- High accuracy predictions backed by machine learning
- A feedback-driven system that improves over time

---

## 🏗️ System Architecture

The system consists of three main components:

### 1. **User Interface Layer**
- **Web Application**: Flask-based interface for comprehensive news verification
- **Desktop Widget**: Tkinter-based tool for quick headline checks

### 2. **Processing Layer**
- **Text Preprocessing**: Tokenization, lemmatization, stopword removal
- **ML Model**: Passive Aggressive Classifier with TF-IDF vectorization
- **Database Query Module**: Fast retrieval of previously verified headlines

### 3. **Data Layer**
- **SQL Server Database**: Stores user feedback and verified headlines
- **Training Dataset**: Labeled news articles for model training

### Workflow

```
User Input → Text Preprocessing → Database Check
                                       ↓
                                  Match Found?
                                   ↙        ↘
                                 Yes         No
                                  ↓           ↓
                          Return Result   ML Prediction
                                  ↓           ↓
                           Display Result → Store Feedback
```

---

## 🛠️ Technologies Used

### Backend
- **Python 3.8+**: Core programming language
- **Flask 2.2.3**: Web framework
- **scikit-learn 1.2.2**: Machine learning library
- **NLTK 3.8.1**: Natural language processing

### Frontend
- **HTML5/CSS3**: Web interface
- **Bootstrap 5.1.0**: Responsive design
- **Tailwind CSS**: Utility-first styling
- **Tkinter**: Desktop widget GUI

### Database
- **SQL Server**: Feedback and headline storage
- **pypyodbc 1.3.6**: Database connectivity

### ML Components
- **Passive Aggressive Classifier**: Binary classification
- **TF-IDF Vectorizer**: Feature extraction
- **pandas, numpy**: Data manipulation

---

## 📦 Installation

### Prerequisites

Before starting, ensure you have:
- **Python 3.8 or higher** - [Download](https://www.python.org/downloads/)
- **SQL Server** (or SQL Server Express) - [Download](https://www.microsoft.com/en-us/sql-server/sql-server-downloads)
- **ODBC Driver 18 for SQL Server** - [Download](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)
- **Git** - [Download](https://git-scm.com/downloads)

---

### Step 1: Clone the Repository

```
git clone https://github.com/build-by-Ayush/Fake_News_Detection_System.git
cd Fake_News_Detection_System
```

---

### Step 2: Create Virtual Environment

#### On Windows:
```
python -m venv myenv
myenv\Scripts\activate
```

#### On macOS/Linux:
```
python3 -m venv myenv
source myenv/bin/activate
```

---

### Step 3: Install Dependencies

```
pip install --upgrade pip
pip install -r requirements.txt
```

**Required packages:**
- Flask==2.2.3
- pandas==2.0.0
- scikit-learn==1.2.2
- numpy==1.24.2
- nltk==3.8.1
- pypyodbc==1.3.6
- matplotlib==3.7.1
- seaborn==0.12.2

---

### Step 4: Download NLTK Data

Run these commands to download required NLTK datasets:

```
python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt'); nltk.download('wordnet'); nltk.download('omw-1.4')"
```

Or in Python:
```
import nltk
nltk.download('stopwords')
nltk.download('punkt')
nltk.download('wordnet')
nltk.download('omw-1.4')
```

---

### Step 5: Setup SQL Server Database

#### 5.1 Open SQL Server Management Studio (SSMS)

#### 5.2 Run the Database Setup Script

Execute `LOG.sql` to create the database and table:

```
-- Creates database 'instaverify'
-- Creates table 'Feedback' with columns: id, title, author, label
```

**Or manually run:**

```
-- Create database
CREATE DATABASE instaverify;
GO

USE instaverify;
GO

-- Create table
CREATE TABLE Feedback (
    id INT IDENTITY(1,1) PRIMARY KEY,
    title NVARCHAR(255) NOT NULL UNIQUE,
    author NVARCHAR(255),
    label BIT NOT NULL
);
GO
```

---

## ⚙️ Configuration

### **IMPORTANT: Update Database Connection**

Open `app.py` and modify the database connection string (around **line 112**):

```
def get_db_connection():
    try:
        connection_string = (
            "Driver={ODBC Driver 18 for SQL Server};"
            "Server=YOUR_SERVER_NAME\\SQLEXPRESS;"  # ← CHANGE THIS
            "Database=instaverify;"
            "Trusted_Connection=yes;"
            "Encrypt=no;"
            "TrustServerCertificate=yes;"
        )
        connection = pypyodbc.connect(connection_string)
        return connection
    except pypyodbc.DatabaseError as e:
        print(f"✗ Database connection failed: {e}")
        return None
```

**How to find your server name:**

#### Windows:
1. Open **SQL Server Management Studio (SSMS)**
2. Look at the **Server name** field in the connection dialog
3. Common formats:
   - `localhost` (default installation)
   - `YOUR_PC_NAME\SQLEXPRESS` (SQL Server Express)
   - `.\SQLEXPRESS` (local SQL Server Express)
   - `(local)\SQLEXPRESS`

**Example:**
```
"Server=DESKTOP-ABC123\\SQLEXPRESS;"  # For SQL Server Express
"Server=localhost;"                   # For default SQL Server
```

---

### Step 6: Add Model Files

Ensure your trained models are in the `models/` folder:

```
models/
├── model.pkl         ← Your trained Passive Aggressive Classifier
└── vector.pkl        ← Your TF-IDF vectorizer
```

**If you don't have these files**, you need to train the model first using the Jupyter notebook or training script.

---

## 🚀 Usage

### Option 1: Web Application Only

```
python app.py
```

Then open your browser and navigate to:
```
http://localhost:5000
```

**Features:**
- Enter news headline in the text box
- Click "Predict" to check authenticity
- View result: "Real News" or "Fake News"
- Submit feedback if prediction is incorrect

---

### Option 2: Desktop Widget Only

```
python app.py widget
```

**Features:**
- Lightweight desktop application
- Quick headline verification
- Feedback submission
- No browser required

---

### Option 3: Both Interfaces Simultaneously

```
python app.py both
```

Runs both web app and widget at the same time.

---

## 📁 Project Structure

```
Fake_News_Detection_System/
│
├── datasets/                   # Training and test data
│   ├── train.csv
│   ├── test.csv
│   └── submit.csv
│
├── models/                     # Trained ML models
│   ├── model.pkl              # Passive Aggressive Classifier
│   └── vector.pkl             # TF-IDF Vectorizer
│
├── static/                     # Static files (images, icons)
│   ├── icons8-facebook-ios-16-filled-32.png
│   ├── icons8-facebook-ios-16-filled-96.png
│   └── hero_img.svg
│
├── templates/                  # HTML templates
│   ├── index.html             # Landing page
│   └── prediction.html        # Results page
│
├── app.py                      # Main Flask application
├── LOG.sql                     # Database setup script
├── requirements.txt            # Python dependencies
├── .gitignore                  # Git ignore rules
└── README.md                   # This file
```

---

## 📊 Model Performance

The Passive Aggressive Classifier demonstrates excellent performance on the test dataset:

| Metric | Score |
|--------|-------|
| **Accuracy** | 93% |
| **Precision** | 92% |
| **Recall** | 93% |
| **F1-Score** | 92.5% |

### Key Strengths
✅ High accuracy across diverse news articles  
✅ Efficient training and prediction time  
✅ Robust to various writing styles  
✅ Continuous improvement through user feedback  

---

## 🔍 How It Works

### 1. Text Preprocessing
- Removes special characters and numbers
- Converts text to lowercase
- Tokenizes into words
- Removes stopwords (common words like "the", "is", "a")
- Applies lemmatization (converts words to root form)

### 2. Feature Extraction
- Uses **TF-IDF (Term Frequency-Inverse Document Frequency)** to convert text to numerical features
- Creates feature vectors that represent word importance

### 3. Classification
- **Passive Aggressive Classifier** predicts if news is real or fake
- Binary classification: 0 = Real News, 1 = Fake News

### 4. Database Integration
- Checks database first for previously verified headlines
- If found, returns stored result instantly
- If not found, uses ML model for prediction
- Stores user feedback for future reference

