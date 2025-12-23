import os
from flask import Flask, jsonify, request, send_from_directory
from twilio.rest import Client
from datetime import datetime
from flask_cors import CORS

app = Flask(__name__,
            static_folder='../frontend',
            static_url_path='')
CORS(app)  # Enable CORS for all routes

contacts = [
    {'name': 'Emergency Contact 1', 'phone': '+911234567890'},
    {'name': 'Emergency Contact 2', 'phone': '+919876543210'}
]  # Pre-loaded demo contacts
emergency_numbers = ['+91100', '+91101', '+91102']  # Police, Fire, Ambulance (India)

# Live location tracking
live_location_sessions = {}  # session_id: {'locations': [], 'start_time': datetime, 'contacts': []}

# Twilio credentials (demo mode)
account_sid = 'your_account_sid'
auth_token = 'your_auth_token'
from_number = 'your_twilio_number'
# client = Client(account_sid, auth_token)
client = None

@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')


@app.route('/contacts', methods=['GET'])
def get_contacts():
    return jsonify(contacts)

@app.route('/add_contact', methods=['POST'])
def add_contact():
    data = request.get_json()
    print(f"Received contact data: {data}")
    name = data.get('name')
    phone = data.get('phone')
    print(f"Name: {name}, Phone: {phone}")
    if name and phone:
        contacts.append({'name': name, 'phone': phone})
        print(f"Contact added. Total contacts: {len(contacts)}")
        return jsonify({"status": "Contact added"})
    return jsonify({"status": "Error"}), 400

@app.route('/sos', methods=['POST'])
def sos():
    data = request.get_json()
    location = data.get('location')
    # Parse location coordinates
    try:
        lat, lng = location.split(',')
        lat, lng = lat.strip(), lng.strip()
    except ValueError:
        lat, lng = "12.9716", "77.5946"  # Default Bangalore coordinates
    sent_count = 0
    if account_sid == 'your_account_sid':
        # Demo mode without Twilio
        for contact in contacts:
            print(f"DEMO: SMS would be sent to {contact['name']} at {contact['phone']}: SOS alert! Location: {location}")
            sent_count += 1
        for num in emergency_numbers:
            print(f"DEMO: SMS would be sent to emergency {num}: SOS alert! Location: {location}")
            sent_count += 1
    else:
        for contact in contacts:
            try:
                message = client.messages.create(
                    body=f"SOS alert from Women Safety App! Location: {location}",
                    from_=from_number,
                    to=contact['phone']
                )
                print(f"SMS sent to {contact['name']} at {contact['phone']}: {message.sid}")
                sent_count += 1
            except Exception as e:
                print(f"Failed to send SMS to {contact['name']}: {e}")
        for num in emergency_numbers:
            try:
                message = client.messages.create(
                    body=f"Emergency SOS alert! Location: {location}",
                    from_=from_number,
                    to=num
                )
                print(f"SMS sent to emergency {num}: {message.sid}")
                sent_count += 1
            except Exception as e:
                print(f"Failed to send SMS to emergency {num}: {e}")
    contact_count = len(contacts)
    emergency_count = len(emergency_numbers)
    return jsonify({"status": f"SOS alert sent to {contact_count} contacts and {emergency_count} emergency services", "location": location})

@app.route('/call_police', methods=['POST'])
def call_police():
    data = request.get_json()
    location = data.get('location')
    lat, lng = location.split(',')
    lat, lng = lat.strip(), lng.strip()
    maps_link = f"https://www.google.com/maps?q={lat},{lng}"

    # Advanced: Send detailed alert with maps link
    if account_sid == 'your_account_sid':
        # Demo mode - print detailed info
        print(f"DEMO: Calling police with location: {location}")
        print(f"DEMO: Maps link: {maps_link}")
        print("DEMO: Emergency details - Immediate assistance required at the location above")
        # Simulate sending to all emergency numbers
        for num in emergency_numbers:
            print(f"DEMO: Calling {num} with emergency alert")
    else:
        # Real mode - make Twilio calls
        for num in emergency_numbers:
            try:
                call = client.calls.create(
                    twiml=f'<Response><Say>Emergency alert from Women Safety App. Urgent assistance required. Location: {maps_link}. Please respond immediately.</Say></Response>',
                    to=num,
                    from_=from_number
                )
                print(f"Emergency call made to {num}: {call.sid}")
            except Exception as e:
                print(f"Failed to call emergency {num}: {e}")

        # Also send SMS with details
        for num in emergency_numbers:
            try:
                message = client.messages.create(
                    body=f"🚨 EMERGENCY ALERT 🚨\nUrgent assistance required!\nLocation: {maps_link}\nCoordinates: {location}\nTime: {datetime.now()}",
                    from_=from_number,
                    to=num
                )
                print(f"Emergency SMS sent to {num}: {message.sid}")
            except Exception as e:
                print(f"Failed to send SMS to emergency {num}: {e}")

    return jsonify({"status": "Advanced Police Notification Sent - Location shared via Maps link", "location": location, "maps_link": maps_link})

@app.route('/start_live_location', methods=['POST'])
def start_live_location():
    data = request.get_json()
    session_id = data.get('session_id', 'default')
    duration = data.get('duration', 30)  # minutes

    live_location_sessions[session_id] = {
        'locations': [],
        'start_time': datetime.now(),
        'contacts': contacts.copy(),
        'duration': duration,
        'active': True
    }

    print(f"Started live location sharing for session: {session_id}")

    # Send initial alert to contacts
    if account_sid == 'your_account_sid':
        for contact in contacts:
            print(f"DEMO: Live location sharing started for {contact['name']} - Session: {session_id}")
    else:
        for contact in contacts:
            try:
                message = client.messages.create(
                    body=f"🚨 LIVE LOCATION SHARING STARTED 🚨\n{contact['name']}, I'm sharing my live location for safety.\nSession ID: {session_id}\nDuration: {duration} minutes",
                    from_=from_number,
                    to=contact['phone']
                )
                print(f"Live location alert sent to {contact['name']}: {message.sid}")
            except Exception as e:
                print(f"Failed to send live location alert to {contact['name']}: {e}")

    return jsonify({"status": f"Live location sharing started for {duration} minutes", "session_id": session_id})

@app.route('/update_live_location', methods=['POST'])
def update_live_location():
    data = request.get_json()
    session_id = data.get('session_id', 'default')
    location = data.get('location')

    if session_id not in live_location_sessions or not live_location_sessions[session_id]['active']:
        return jsonify({"status": "Session not active"}), 400

    session = live_location_sessions[session_id]
    session['locations'].append({
        'location': location,
        'timestamp': datetime.now()
    })

    # Keep only last 10 locations to save memory
    if len(session['locations']) > 10:
        session['locations'] = session['locations'][-10:]

    print(f"Updated live location for session {session_id}: {location}")

    return jsonify({"status": "Location updated", "session_id": session_id})

@app.route('/stop_live_location', methods=['POST'])
def stop_live_location():
    data = request.get_json()
    session_id = data.get('session_id', 'default')

    if session_id in live_location_sessions:
        live_location_sessions[session_id]['active'] = False
        print(f"Stopped live location sharing for session: {session_id}")
        return jsonify({"status": "Live location sharing stopped", "session_id": session_id})

    return jsonify({"status": "Session not found"}), 404

@app.route('/get_live_location/<session_id>', methods=['GET'])
def get_live_location(session_id):
    if session_id in live_location_sessions:
        session = live_location_sessions[session_id]
        if session['active']:
            # Return latest location
            if session['locations']:
                latest = session['locations'][-1]
                lat, lng = latest['location'].split(',')
                lat, lng = lat.strip(), lng.strip()
                maps_link = f"https://www.google.com/maps?q={lat},{lng}"
                return jsonify({
                    "active": True,
                    "latest_location": latest['location'],
                    "maps_link": maps_link,
                    "timestamp": latest['timestamp'].isoformat(),
                    "start_time": session['start_time'].isoformat(),
                    "duration": session['duration']
                })

    return jsonify({"active": False, "status": "Session not active or not found"})



if __name__ == '__main__':
    # For production deployment
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
