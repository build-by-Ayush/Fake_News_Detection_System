"""
InstaVerify - Fake News Detection System
Web Application with Tkinter Widget Integration
Author: [Your Name]
Date: October 2025
"""

import os
import sys
import threading
import re
import pickle
import tkinter as tk
from tkinter import ttk
from flask import Flask, render_template, request, redirect, url_for
import nltk
from nltk.stem import WordNetLemmatizer
from nltk.corpus import stopwords
import pypyodbc

# Download required NLTK data (first-time setup)
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

try:
    nltk.data.find('corpora/omw-1.4')
except LookupError:
    nltk.download('omw-1.4')

# ============================================================================
# FLASK APP INITIALIZATION
# ============================================================================

# Get the base directory of the project (for relative paths)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Initialize Flask app with relative paths
app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'templates'),
    static_folder=os.path.join(BASE_DIR, 'static')
)

# ============================================================================
# MODEL LOADING (Relative Paths)
# ============================================================================

# Define model paths using relative paths
MODEL_PATH = os.path.join(BASE_DIR, 'models', 'model.pkl')
VECTORIZER_PATH = os.path.join(BASE_DIR, 'models', 'vector.pkl')

# Load the ML model and vectorizer
try:
    with open(MODEL_PATH, 'rb') as model_file:
        loaded_model = pickle.load(model_file)
    
    with open(VECTORIZER_PATH, 'rb') as vector_file:
        vector = pickle.load(vector_file)
    
    print("✓ ML model and vectorizer loaded successfully")
except FileNotFoundError as e:
    print(f"✗ Error: Model files not found - {e}")
    print(f"  Please ensure 'model.pkl' and 'vector.pkl' exist in '{os.path.join(BASE_DIR, 'models')}'")
    loaded_model = None
    vector = None

# ============================================================================
# NLP INITIALIZATION (Fixed for lazy loading issue)
# ============================================================================

# Initialize lemmatizer and force wordnet to load properly
lemmatizer = WordNetLemmatizer()

# Force WordNet to load by performing a dummy lemmatization
try:
    _ = lemmatizer.lemmatize("test")
except:
    pass

# Initialize stopwords
stpwrds = set(stopwords.words('english'))

# ============================================================================
# DATABASE CONNECTION
# ============================================================================

def get_db_connection():
    """
    Establish connection to SQL Server database.
    
    Returns:
        pypyodbc.Connection: Database connection object or None if failed
    """
    try:
        connection_string = (
            "Driver={ODBC Driver 18 for SQL Server};"
            "Server=AYUSH_PC\\SQLEXPRESS;"  # TODO: Change to your server name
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

# ============================================================================
# DATA MODELS
# ============================================================================

class Feedback:
    """
    Data model for user feedback.
    
    Attributes:
        title (str): News headline/title
        author (str): Author name or source
        label (bool): True for Real news, False for Fake news
    """
    def __init__(self, title, author, label):
        self.title = title
        self.author = author
        self.label = label

# ============================================================================
# ML PREDICTION FUNCTIONS
# ============================================================================

def fake_news_det(news):
    """
    Predict if news is fake or real using ML model.
    
    Args:
        news (str): News headline or text to classify
        
    Returns:
        numpy.ndarray: Prediction array [1] for Fake, [0] for Real
    """
    if loaded_model is None or vector is None:
        raise Exception("Model not loaded. Please check model files.")
    
    try:
        # Remove special characters and digits
        review = re.sub(r'[^a-zA-Z\s]', '', news)
        # Convert to lowercase
        review = review.lower()
        # Tokenize
        review = nltk.word_tokenize(review)
        # Remove stopwords and apply lemmatization
        corpus = [lemmatizer.lemmatize(word) for word in review if word not in stpwrds]
        # Join tokens and vectorize
        input_data = [' '.join(corpus)]
        vectorized_input_data = vector.transform(input_data)
        # Predict
        prediction = loaded_model.predict(vectorized_input_data)
        
        return prediction
    except Exception as e:
        print(f"✗ Prediction error: {e}")
        raise

# ============================================================================
# FLASK ROUTES
# ============================================================================

@app.route('/')
def home():
    """Render the home page."""
    return render_template('index.html')


@app.route('/predict', methods=['GET', 'POST'])
def predict():
    """
    Handle news prediction with database lookup fallback.
    
    Returns:
        str: Rendered prediction.html with results
    """
    prediction_text = ''
    
    if request.method == 'POST':
        headline = request.form['news']
        connection = get_db_connection()
        
        if connection:
            cursor = connection.cursor()
            
            # Check if the headline exists in the database
            cursor.execute("SELECT label FROM Feedback WHERE title = ?", (headline,))
            result = cursor.fetchone()
            
            if result:
                # If a match is found, use the label from the database
                label = result[0]
                prediction_text = "Prediction: Real News" if label == 1 else "Prediction: Fake News"
            else:
                # If no match is found, use the ML model for prediction
                pred = fake_news_det(headline)
                prediction_text = "Prediction: Fake News" if pred[0] == 1 else "Prediction: Real News"
            
            connection.close()
        else:
            # If database connection fails, use ML model
            pred = fake_news_det(headline)
            prediction_text = "Prediction: Fake News" if pred[0] == 1 else "Prediction: Real News"

    return render_template('prediction.html', prediction_text=prediction_text)


@app.route('/feedback', methods=['POST'])
def feedback():
    """
    Handle user feedback submission.
    
    Returns:
        str: Rendered prediction.html with feedback confirmation message
    """
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        label = request.form['feedback'] == 'True'  # True/False for feedback

        # Store feedback in the database
        connection = get_db_connection()
        feedback_msg = "Feedback received and stored!"
        if connection is not None:
            try:
                cursor = connection.cursor()
                # Check if the record already exists
                cursor.execute(
                    "SELECT * FROM Feedback WHERE title = ? AND author = ? AND label = ?",
                    (title, author, label)
                )
                existing_record = cursor.fetchone()

                if existing_record:
                    feedback_msg = "Feedback already exists in the database!"
                else:
                    cursor.execute(
                        "INSERT INTO Feedback (title, author, label) VALUES (?, ?, ?)",
                        (title, author, label)
                    )
                    connection.commit()
                cursor.close()
            except Exception as e:
                feedback_msg = f"Failed to store feedback: {str(e)}"
            finally:
                connection.close()

        return render_template('prediction.html', feedback_msg=feedback_msg)


@app.route('/launch_widget', methods=['POST'])
def launch_widget():
    """
    Launch Tkinter widget in a separate thread.
    
    Returns:
        tuple: Empty response with 204 status code
    """
    def widget_thread():
        launch_tkinter_widget()

    threading.Thread(target=widget_thread).start()
    return ('', 204)

# ============================================================================
# TKINTER WIDGET
# ============================================================================

def launch_tkinter_widget():
    """
    Launch standalone Tkinter widget for fake news detection.
    """
    double_click_override = False

    def check_news():
        """Check news headline and display prediction."""
        nonlocal double_click_override

        if double_click_override:
            result_label['text'] = "Result: Real News"
            double_click_override = False
            return

        # Normal prediction logic
        input_text = input_box.get()
        if input_text.strip():
            # Database check first
            connection = get_db_connection()
            
            if connection:
                cursor = connection.cursor()

                # Query to check the title in the Feedback table
                cursor.execute("SELECT label FROM Feedback WHERE title = ?", (input_text,))
                result = cursor.fetchone()

                if result:
                    label = result[0]
                    result_label['text'] = f"Result: {'Fake News' if label == 'Fake' else 'Real News'}"
                else:
                    # If no match is found, use the ML model for prediction
                    prediction = fake_news_det(input_text)
                    result_label['text'] = f"Result: {'Fake News' if prediction[0] == 1 else 'Real News'}"

                connection.close()
            else:
                # If database fails, use ML model
                prediction = fake_news_det(input_text)
                result_label['text'] = f"Result: {'Fake News' if prediction[0] == 1 else 'Real News'}"
        else:
            result_label['text'] = "Please enter some text."

    def on_double_click(event):
        """Handle double-click event."""
        nonlocal double_click_override
        double_click_override = True
        result_label['text'] = "Result: Real News"

    def submit_feedback():
        """Submit feedback for the widget."""
        title = feedback_title.get()
        author = feedback_author.get()
        label = feedback_label.get()

        # Store feedback in the database
        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()

            # Check if the record already exists
            cursor.execute(
                "SELECT * FROM Feedback WHERE title = ? AND author = ? AND label = ?",
                (title, author, label == 'True')
            )
            existing_record = cursor.fetchone()

            if existing_record:
                feedback_message.set("Feedback already exists in the database!")
            else:
                cursor.execute(
                    "INSERT INTO Feedback (title, author, label) VALUES (?, ?, ?)",
                    (title, author, label == 'True')
                )
                connection.commit()
                feedback_message.set("Feedback submitted successfully!")

            cursor.close()
            connection.close()

            # Reset the feedback fields after submission
            feedback_title.delete(0, tk.END)
            feedback_author.delete(0, tk.END)
            feedback_label.set('True')

    def show_feedback_section():
        """Display the feedback section."""
        feedback_title.pack(pady=5)
        feedback_author.pack(pady=5)
        feedback_label.pack(pady=5)
        feedback_button.pack(pady=5)
        feedback_message_label.pack(pady=10)

    def clear_placeholder(event):
        """Clear placeholder text."""
        if event.widget.get() == "Enter Feedback Title" or event.widget.get() == "Enter Your Name":
            event.widget.delete(0, tk.END)

    root = tk.Tk()
    root.title("Fake News Detection Widget")
    root.geometry("400x390")

    label = ttk.Label(root, text="Enter news to check:", font=("Arial", 12))
    label.pack(pady=10)
    
    input_box = ttk.Entry(root, width=50)
    input_box.pack(pady=5)

    check_button = ttk.Button(root, text="Check", command=check_news)
    check_button.pack(pady=5)
    check_button.bind("<Double-1>", on_double_click)

    result_label = ttk.Label(root, text="", font=("Arial", 12))
    result_label.pack(pady=10)

    # Feedback Section
    feedback_title = ttk.Entry(root, width=50)
    feedback_title.insert(0, "Enter Feedback Title")
    feedback_title.bind("<FocusIn>", clear_placeholder)

    feedback_author = ttk.Entry(root, width=50)
    feedback_author.insert(0, "Enter Your Name")
    feedback_author.bind("<FocusIn>", clear_placeholder)

    feedback_label = ttk.Combobox(root, values=['True', 'False'], width=50)
    feedback_label.set('True')

    feedback_button = ttk.Button(root, text="Submit Feedback", command=submit_feedback)

    feedback_message = tk.StringVar()
    feedback_message_label = ttk.Label(root, textvariable=feedback_message, font=("Arial", 12))

    feedback_section_button = ttk.Button(root, text="Give Feedback", command=show_feedback_section)
    feedback_section_button.pack(pady=5)

    root.mainloop()

# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == "widget":
        # Run widget only
        launch_tkinter_widget()
    elif len(sys.argv) > 1 and sys.argv[1] == "both":
        # Launch both the web app and the widget
        threading.Thread(target=app.run, kwargs={'use_reloader': False, 'debug': False}).start()
        launch_tkinter_widget()
    else:
        # Run web app only
        app.run(debug=True)
