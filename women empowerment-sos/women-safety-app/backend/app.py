from flask import Flask, jsonify, request
from twilio.rest import Client
from datetime import datetime

app = Flask(__name__)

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
client = Client(account_sid, auth_token)

@app.route('/')
def index():
    return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Women Safety App</title>
    <style>
/* Professional Hackathon-Grade Styling */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

* {
    box-sizing: border-box;
}

body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    margin: 0;
    background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 25%, #16213e 50%, #0f3460 75%, #1a1a2e 100%);
    background-attachment: fixed;
    color: #ffffff;
    overflow-x: hidden;
}

body::before {
    content: '';
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: radial-gradient(circle at 20% 80%, rgba(120, 119, 198, 0.3) 0%, transparent 50%),
                radial-gradient(circle at 80% 20%, rgba(255, 119, 198, 0.3) 0%, transparent 50%),
                radial-gradient(circle at 40% 40%, rgba(120, 255, 198, 0.2) 0%, transparent 50%);
    pointer-events: none;
    z-index: -1;
}

.container {
    text-align: center;
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    padding: 40px;
    border-radius: 24px;
    box-shadow: 0 25px 50px rgba(0,0,0,0.25),
                0 0 0 1px rgba(255,255,255,0.05);
    max-width: 600px;
    width: 95%;
    position: relative;
    overflow: hidden;
}

.container::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
    animation: shimmer 3s infinite;
}

@keyframes shimmer {
    0% { left: -100%; }
    100% { left: 100%; }
}

h1 {
    font-size: 2.5rem;
    font-weight: 700;
    margin-bottom: 10px;
    background: linear-gradient(135deg, #ff6b6b, #4ecdc4, #45b7d1, #96ceb4);
    background-size: 300% 300%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: gradientShift 4s ease-in-out infinite;
    text-shadow: 0 0 30px rgba(255, 107, 107, 0.3);
}

@keyframes gradientShift {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
}

p {
    font-size: 1.1rem;
    opacity: 0.9;
    margin-bottom: 30px;
    color: #e0e0e0;
}

.button-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 15px;
    margin-bottom: 30px;
}

button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    padding: 18px 25px;
    font-size: 16px;
    font-weight: 600;
    border-radius: 16px;
    cursor: pointer;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3),
                0 4px 10px rgba(0, 0, 0, 0.1);
    position: relative;
    overflow: hidden;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

button::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
    transition: left 0.5s;
}

button:hover::before {
    left: 100%;
}

button:hover {
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 12px 35px rgba(102, 126, 234, 0.4),
                0 6px 15px rgba(0, 0, 0, 0.2);
}

button:active {
    transform: translateY(-1px);
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
}

#sos-button {
    background: linear-gradient(135deg, #ff4757 0%, #ff3838 100%);
    box-shadow: 0 8px 25px rgba(255, 71, 87, 0.3);
}

#sos-button:hover {
    box-shadow: 0 12px 35px rgba(255, 71, 87, 0.4);
}

#police-button {
    background: linear-gradient(135deg, #3742fa 0%, #2f3542 100%);
    box-shadow: 0 8px 25px rgba(55, 66, 250, 0.3);
}

#police-button:hover {
    box-shadow: 0 12px 35px rgba(55, 66, 250, 0.4);
}

#voice-detect-button {
    background: linear-gradient(135deg, #ffa726 0%, #fb8c00 100%);
    box-shadow: 0 8px 25px rgba(255, 167, 38, 0.3);
}

#voice-detect-button:hover {
    box-shadow: 0 12px 35px rgba(255, 167, 38, 0.4);
}

#voice-detect-button[style*="background-color: #ff4444"] {
    background: linear-gradient(135deg, #ff4444 0%, #cc0000 100%) !important;
    animation: pulse 1.5s infinite;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.8; }
}

#status {
    margin-top: 25px;
    font-weight: 600;
    min-height: 30px;
    padding: 15px;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(10px);
    font-size: 14px;
    line-height: 1.4;
    transition: all 0.3s ease;
    word-wrap: break-word;
}

#status:empty {
    display: none;
}

h2 {
    margin-top: 40px;
    font-size: 1.5rem;
    font-weight: 600;
    color: #ffffff;
    margin-bottom: 20px;
}

form {
    margin-top: 15px;
    display: flex;
    flex-direction: column;
    gap: 15px;
    align-items: center;
}

.input-group {
    display: flex;
    gap: 10px;
    width: 100%;
    max-width: 400px;
    flex-wrap: wrap;
    justify-content: center;
}

input {
    padding: 12px 16px;
    border: 2px solid rgba(255, 255, 255, 0.2);
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(10px);
    color: #ffffff;
    font-size: 16px;
    font-family: inherit;
    transition: all 0.3s ease;
    flex: 1;
    min-width: 150px;
}

input::placeholder {
    color: rgba(255, 255, 255, 0.6);
}

input:focus {
    outline: none;
    border-color: #667eea;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.2);
    background: rgba(255, 255, 255, 0.08);
}

input[type="submit"], form button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border: none;
    padding: 12px 24px;
    font-size: 14px;
    font-weight: 600;
    border-radius: 12px;
    cursor: pointer;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
    text-transform: uppercase;
    letter-spacing: 0.5px;
    align-self: center;
}

input[type="submit"]:hover, form button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
}

ul {
    list-style-type: none;
    padding: 0;
    margin-top: 20px;
    max-width: 500px;
    margin-left: auto;
    margin-right: auto;
}

li {
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    padding: 15px 20px;
    margin: 8px 0;
    border-radius: 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    transition: all 0.3s ease;
    font-size: 15px;
}

li:hover {
    background: rgba(255, 255, 255, 0.08);
    transform: translateX(5px);
}

@media (max-width: 768px) {
    .container {
        padding: 25px;
        margin: 10px;
    }

    h1 {
        font-size: 2rem;
    }

    .button-grid {
        grid-template-columns: 1fr;
        gap: 12px;
    }

    button {
        padding: 16px 20px;
        font-size: 14px;
    }

    .input-group {
        flex-direction: column;
        align-items: stretch;
    }

    input {
        min-width: auto;
    }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
    }
}
    </style>
</head>
<body>
    <div class="container">
        <h1>🛡️ Women Safety App</h1>
        <p>Your safety is our priority. Shake your device to trigger SOS automatically.</p>
        <div class="button-grid">
            <button id="sos-button">🚨 SOS - Send Alert</button>
            <button id="police-button">🚔 Call Police</button>
            <button id="voice-detect-button">🎤 Voice Detection</button>
            <button id="live-location-button">📍 Live Location</button>
        </div>
        <div id="status"></div>

        <h2>Emergency Contacts</h2>
        <form id="contact-form">
            <div class="input-group">
                <input type="text" id="contact-name" placeholder="Contact Name" required>
                <input type="tel" id="contact-phone" placeholder="Phone Number" required>
            </div>
            <button type="submit">Add Contact</button>
        </form>
        <ul id="contact-list"></ul>
    </div>
    <script>
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, initializing app...');
    loadContacts();
    requestNotificationPermission();
    setupShakeDetection();
});

let voiceDetectionActive = false;
let recognition = null;
let liveLocationActive = false;
let liveLocationInterval = null;
let liveLocationSessionId = null;

document.getElementById('voice-detect-button').addEventListener('click', function() {
    const statusDiv = document.getElementById('status');
    const button = document.getElementById('voice-detect-button');

    if (!voiceDetectionActive) {
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
            recognition.continuous = true;
            recognition.interimResults = false;
            recognition.lang = 'en-US';

            recognition.onstart = function() {
                voiceDetectionActive = true;
                statusDiv.textContent = '🎤 Voice Detection Active - Say "help", "emergency", or "danger" to trigger SOS';
                button.textContent = '🔴 Stop Voice Detection';
                button.style.backgroundColor = '#ff4444';
            };

            recognition.onresult = function(event) {
                const transcript = event.results[event.results.length - 1][0].transcript.toLowerCase();
                statusDiv.textContent = `Heard: "${transcript}"`;

                if (transcript.includes('help') || transcript.includes('emergency') || transcript.includes('danger') ||
                    transcript.includes('sos') || transcript.includes('police') || transcript.includes('attack')) {
                    statusDiv.textContent = '🚨 EMERGENCY DETECTED! Calling police and sending alerts...';
                    document.getElementById('police-button').click();
                    setTimeout(() => document.getElementById('sos-button').click(), 500);
                    setTimeout(() => {
                        if ('speechSynthesis' in window) {
                            const utterance = new SpeechSynthesisUtterance();
                            utterance.text = 'Emergency detected. Police and emergency contacts notified. Help is on the way. Stay calm and find a safe place.';
                            speechSynthesis.speak(utterance);
                        }
                    }, 1000);
                }
            };

            recognition.onerror = function(event) {
                statusDiv.textContent = 'Voice Detection Error: ' + event.error;
                stopVoiceDetection();
            };

            recognition.onend = function() {
                if (voiceDetectionActive) {
                    statusDiv.textContent = 'Voice Detection ended. Click to restart.';
                    stopVoiceDetection();
                }
            };

            recognition.start();
        } else {
            statusDiv.textContent = 'Voice Detection: Speech recognition not supported in this browser.';
        }
    } else {
        stopVoiceDetection();
    }

    function stopVoiceDetection() {
        voiceDetectionActive = false;
        if (recognition) {
            recognition.stop();
            recognition = null;
        }
        button.textContent = '🎤 Voice Detection';
        button.style.backgroundColor = '';
        statusDiv.textContent = 'Voice Detection stopped.';
    }
});

document.getElementById('police-button').addEventListener('click', function() {
    const statusDiv = document.getElementById('status');
    statusDiv.textContent = 'Notifying police...';
    console.log('Police button clicked');

    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(function(position) {
            const lat = position.coords.latitude;
            const lng = position.coords.longitude;
            const location = `${lat}, ${lng}`;
            console.log('Police location obtained:', location);

            fetch('/call_police', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ location: location }),
            })
            .then(response => response.json())
            .then(data => {
                console.log('Police data:', data);
                statusDiv.innerHTML = `${data.status}<br><a href="${data.maps_link}" target="_blank">📍 View Location on Maps</a>`;
                showNotification('Police Notified', data.status);
            })
            .catch(error => {
                console.error('Police error:', error);
                statusDiv.textContent = 'Error notifying police: ' + error.message;
            });
        }, function(error) {
            console.error('Police location error:', error);
            statusDiv.textContent = 'Error getting location: ' + error.message;
        });
    } else {
        statusDiv.textContent = 'Geolocation is not supported.';
    }
});

document.getElementById('sos-button').addEventListener('click', function() {
    const statusDiv = document.getElementById('status');
    statusDiv.textContent = 'Getting location...';
    console.log('SOS button clicked');

    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(function(position) {
            const lat = position.coords.latitude;
            const lng = position.coords.longitude;
            const location = `${lat}, ${lng}`;
            console.log('Location obtained:', location);

            fetch('/sos', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ location: location }),
            })
            .then(response => response.json())
            .then(data => {
                console.log('SOS data:', data);
                statusDiv.textContent = data.status;
                showNotification('SOS Alert Sent', data.status);
            })
            .catch(error => {
                console.error('SOS error:', error);
                statusDiv.textContent = 'Error sending SOS: ' + error.message;
            });
        }, function(error) {
            console.error('Location error:', error);
            statusDiv.textContent = 'Error getting location: ' + error.message;
        });
    } else {
        statusDiv.textContent = 'Geolocation is not supported by this browser.';
    }
});

document.getElementById('contact-form').addEventListener('submit', function(e) {
    e.preventDefault();
    console.log('Contact form submitted');

    const nameInput = document.getElementById('contact-name');
    const phoneInput = document.getElementById('contact-phone');

    if (!nameInput || !phoneInput) {
        console.error('Form inputs not found');
        return;
    }

    const name = nameInput.value.trim();
    const phone = phoneInput.value.trim();

    console.log('Name:', name, 'Phone:', phone);

    if (!name || !phone) {
        console.error('Name or phone is empty');
        document.getElementById('status').textContent = 'Please enter both name and phone number';
        return;
    }

    console.log('Sending to /add_contact...');

    fetch('/add_contact', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ name: name, phone: phone }),
    })
    .then(response => {
        console.log('Response received:', response.status);
        return response.json();
    })
    .then(data => {
        console.log('Success:', data);
        nameInput.value = '';
        phoneInput.value = '';
        loadContacts();
        document.getElementById('status').textContent = '✅ Contact added successfully!';
    })
    .catch(error => {
        console.error('Error:', error);
        document.getElementById('status').textContent = '❌ Error: ' + error.message;
    });
});

function loadContacts() {
    console.log('Loading contacts...');
    const contactList = document.getElementById('contact-list');
    if (!contactList) {
        console.error('contact-list element not found!');
        return;
    }

    fetch('/contacts')
    .then(response => {
        console.log('Contacts response status:', response.status);
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return response.json();
    })
    .then(data => {
        console.log('Contacts data received:', data);
        contactList.innerHTML = '';
        if (!data || data.length === 0) {
            contactList.innerHTML = '<li style="color: #666; font-style: italic;">No contacts added yet</li>';
            console.log('No contacts to display');
        } else {
            console.log('Displaying', data.length, 'contacts');
            data.forEach((contact, index) => {
                const li = document.createElement('li');
                li.textContent = `${contact.name || 'Unknown'}: ${contact.phone || 'No phone'}`;
                contactList.appendChild(li);
                console.log('Added contact', index + 1, ':', contact);
            });
        }
    })
    .catch(error => {
        console.error('Load contacts error:', error);
        contactList.innerHTML = '<li style="color: #ff4444; font-style: italic;">Error loading contacts</li>';
    });
}

function requestNotificationPermission() {
    if ('Notification' in window) {
        Notification.requestPermission();
    }
}

function showNotification(title, body) {
    if ('Notification' in window && Notification.permission === 'granted') {
        new Notification(title, { body: body });
    }
}

document.getElementById('live-location-button').addEventListener('click', function() {
    const statusDiv = document.getElementById('status');
    const button = document.getElementById('live-location-button');

    if (!liveLocationActive) {
        // Start live location sharing
        console.log('Starting live location sharing...');

        fetch('/start_live_location', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                session_id: 'user-session-' + Date.now(),
                duration: 60  // 60 minutes
            }),
        })
        .then(response => response.json())
        .then(data => {
            console.log('Live location started:', data);
            liveLocationSessionId = data.session_id;
            liveLocationActive = true;
            button.textContent = '🛑 Stop Live Location';
            button.style.background = 'linear-gradient(135deg, #ff6b6b 0%, #ee5a52 100%)';
            statusDiv.textContent = '📍 Live location sharing active - Contacts can track your location';

            // Start sending location updates every 30 seconds
            liveLocationInterval = setInterval(() => {
                if (navigator.geolocation) {
                    navigator.geolocation.getCurrentPosition(function(position) {
                        const lat = position.coords.latitude;
                        const lng = position.coords.longitude;
                        const location = `${lat}, ${lng}`;

                        fetch('/update_live_location', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                            },
                            body: JSON.stringify({
                                session_id: liveLocationSessionId,
                                location: location
                            }),
                        })
                        .then(response => response.json())
                        .then(data => {
                            console.log('Location updated:', data);
                        })
                        .catch(error => {
                            console.error('Failed to update location:', error);
                        });
                    });
                }
            }, 30000); // Update every 30 seconds

            showNotification('Live Location Started', 'Your location is now being shared with emergency contacts');
        })
        .catch(error => {
            console.error('Failed to start live location:', error);
            statusDiv.textContent = '❌ Failed to start live location sharing';
        });
    } else {
        // Stop live location sharing
        console.log('Stopping live location sharing...');

        fetch('/stop_live_location', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                session_id: liveLocationSessionId
            }),
        })
        .then(response => response.json())
        .then(data => {
            console.log('Live location stopped:', data);
            liveLocationActive = false;
            clearInterval(liveLocationInterval);
            liveLocationInterval = null;
            liveLocationSessionId = null;

            button.textContent = '📍 Live Location';
            button.style.background = '';
            statusDiv.textContent = '📍 Live location sharing stopped';

            showNotification('Live Location Stopped', 'Location sharing has been disabled');
        })
        .catch(error => {
            console.error('Failed to stop live location:', error);
            statusDiv.textContent = '❌ Error stopping live location sharing';
        });
    }
});

function setupShakeDetection() {
    let lastShake = 0;
    const shakeThreshold = 15;

    window.addEventListener('devicemotion', function(event) {
        const acc = event.accelerationIncludingGravity;
        const now = Date.now();

        if (now - lastShake < 1000) return;

        const shake = Math.abs(acc.x) + Math.abs(acc.y) + Math.abs(acc.z);
        if (shake > shakeThreshold) {
            lastShake = now;
            document.getElementById('sos-button').click();
            showNotification('Shake Detected', 'SOS Alert Triggered');
        }
    });
}
    </script>
</body>
</html>
"""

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
    lat, lng = location.split(', ')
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
                lat, lng = latest['location'].split(', ')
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
    app.run(debug=True)
