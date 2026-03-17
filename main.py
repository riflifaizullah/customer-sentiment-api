from fastapi import FastAPI
from pydantic import BaseModel
from transformers import pipeline

import sqlite3

print("loading AI MODEL")
sentiment_model = pipeline("sentiment-analysis")
print("Model Loaded")

def setup_database():
    conn = sqlite3.connect("tickets.db")
    cursor = conn.cursor()
    
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS support_tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_text TEXT,
    sentiment TEXT,
    confidence REAL)
    ''')
        
    conn.commit()
    conn.close()

setup_database()
    

#1 start APi
app = FastAPI()

print("loading AI Model...")
sentiment_model = pipeline("sentiment-analysis")

class CustomerReview(BaseModel):
    text: str

@app.post("/analyze")
def analyze_sentiment(review: CustomerReview):

    ai_result = sentiment_model(review.text)
    sentiment_label = ai_result[0]['label']
    confidence_score = ai_result[0]['score']

    conn = sqlite3.connect("tickets.db")
    cursor = conn.cursor()

    cursor.execute('''
    INSERT INTO support_tickets (ticket_text, sentiment, confidence)
    VALUES (?, ?, ?)
    ''', (review.text, sentiment_label, confidence_score))

    conn.commit()
    conn.close()


    return {
        "status": "success",
        "received_text": review.text,
        "ai_sentiment": sentiment_label,
        "confidence": round(confidence_score, 4)
    }

@app.get("/tickets")
def view_all_tickets():

    conn = sqlite3.connect("tickets.db")


    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    # Tell the database to SELECT (grab) everything FROM our table
    cursor.execute("SELECT * FROM support_tickets")
    
    # Fetch all the rows it found
    saved_tickets = cursor.fetchall()
    
    # Close the connection
    conn.close()
    
    # Return the tickets back to the browser!
    return {
        "total_tickets": len(saved_tickets),
        "data": saved_tickets
    }