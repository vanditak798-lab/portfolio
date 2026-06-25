import os
import sqlite3
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
DB_PATH = 'bookings.db'

def init_db():
    """Initialize the SQLite database for storing tasting bookings."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    """Serve the main coffee portfolio page."""
    return render_template('index.html')

@app.route('/admin')
def admin():
    """Render a mobile-friendly dashboard of all booking reservations."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, name, email, date, time, notes, created_at 
        FROM bookings 
        ORDER BY date DESC, time DESC
    ''')
    bookings = cursor.fetchall()
    conn.close()
    
    # Map row tuples to dictionaries for cleaner template rendering
    bookings_list = []
    for row in bookings:
        bookings_list.append({
            'id': row[0],
            'name': row[1],
            'email': row[2],
            'date': row[3],
            'time': row[4],
            'notes': row[5],
            'created_at': row[6]
        })
    return render_template('admin.html', bookings=bookings_list)

@app.route('/api/book', methods=['POST'])
def book():
    """Endpoint for reserving a tasting session."""
    data = request.get_json()
    if not data:
        return jsonify({'status': 'error', 'message': 'No registration details provided.'}), 400
    
    name = data.get('name')
    email = data.get('email')
    date = data.get('date')
    time = data.get('time')
    notes = data.get('notes', '')

    if not name or not email or not date or not time:
        return jsonify({'status': 'error', 'message': 'Please fill out all required fields.'}), 400

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO bookings (name, email, date, time, notes)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, email, date, time, notes))
        conn.commit()
        conn.close()
        return jsonify({'status': 'success', 'message': f'Thank you, {name}! Your tasting session has been reserved.'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Database error: {str(e)}'}), 500

@app.route('/api/match', methods=['POST'])
def match():
    """Calculate the coffee profile recommendation on the backend based on preferences."""
    data = request.get_json()
    if not data:
        return jsonify({'status': 'error', 'message': 'No survey inputs received.'}), 400
    
    body_pref = data.get('q1')      # light or heavy
    flavor_pref = data.get('q2')    # fruity or chocolaty
    brew_pref = data.get('q3')      # filter or espresso

    # Matchmaker decision tree
    if body_pref == 'light' and flavor_pref == 'fruity':
        recommendation = {
            "name": "Ethiopian Yirgacheffe",
            "roast": "Light Roast Single Origin",
            "image": "static/assets/coffee_light.png",
            "desc": "A stunning jasmine and citrus profile with a delicate tea-like body. Since you enjoy light, fruity cups, this matches you perfectly!",
            "badges": ["Jasmine", "Citrus", "Washed"],
            "modalId": "#coffee1Modal"
        }
    elif body_pref == 'heavy' and flavor_pref == 'chocolaty' and brew_pref == 'espresso':
        recommendation = {
            "name": "Crema Gold Espresso",
            "roast": "Medium Roast Signature Blend",
            "image": "static/assets/coffee_medium.png",
            "desc": "Our creamy, full-bodied signature blend. Boasts sweet milk chocolate and toasted hazelnut profiles, ideal for espresso extractions.",
            "badges": ["Chocolate", "Caramel", "Espresso Blend"],
            "modalId": "#coffee2Modal"
        }
    elif body_pref == 'heavy' and flavor_pref == 'chocolaty' and brew_pref == 'filter':
        recommendation = {
            "name": "Black Amber Nitro",
            "roast": "Specialty Dark Roast",
            "image": "static/assets/coffee_dark.png",
            "desc": "A bold, dark-roasted profile. Slow-steeped with nitrogen for an ultra-smooth molasses and bitter-sweet chocolate mouthfeel.",
            "badges": ["Cocoa", "Smoky Notes", "Nitro Steep"],
            "modalId": "#coffee3Modal"
        }
    else:
        # Default Balanced Option: Crema Gold Espresso
        recommendation = {
            "name": "Crema Gold Espresso",
            "roast": "Medium Roast Signature Blend",
            "image": "static/assets/coffee_medium.png",
            "desc": "The perfect middle ground. Our gold standard blend balanced with milk chocolate sweetness, smooth acidity, and full caramel finish.",
            "badges": ["Balanced", "Hazelnut", "House Favorite"],
            "modalId": "#coffee2Modal"
        }
    
    return jsonify(recommendation)

if __name__ == '__main__':
    init_db()
    # Bind to all interfaces for local network/mobile testing
    app.run(host='0.0.0.0', port=5000, debug=True)
