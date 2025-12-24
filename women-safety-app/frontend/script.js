document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM loaded, initializing app...');
    loadContacts();
    requestNotificationPermission();
    setupShakeDetection();
});






let voiceDetectionActive = false;
let recognition = null;

document.getElementById('voice-detect-button').addEventListener('click', function() {
    const statusDiv = document.getElementById('status');
    statusDiv.textContent = 'Voice Agent activated...';

    // Voice Agent: Provide emergency guidance using speech synthesis
    if ('speechSynthesis' in window) {
        const utterance = new SpeechSynthesisUtterance();
        utterance.text = 'Emergency Voice Agent activated. Stay calm. I am here to help. If you are in danger, press the SOS button immediately. Help is on the way. Please stay on the line and follow my instructions. Are you safe right now?';
        utterance.lang = 'en-US'; // Set language
        utterance.rate = 0.8; // Slower speed for clarity
        utterance.pitch = 1;

        speechSynthesis.speak(utterance);

        utterance.onend = function() {
            statusDiv.textContent = 'Voice Agent: Guidance provided. Press SOS if needed.';
        };

        utterance.onerror = function() {
            statusDiv.textContent = 'Voice Agent: Speech synthesis not available.';
        };
    } else {
        statusDiv.textContent = 'Voice Agent: Speech synthesis not supported in this browser.';
    }
});

document.getElementById('voice-detect-button').addEventListener('click', function() {
    const statusDiv = document.getElementById('status');
    const button = document.getElementById('voice-detect-button');

    if (!voiceDetectionActive) {
        // Start voice detection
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

                // Check for emergency keywords
                if (transcript.includes('help') || transcript.includes('emergency') || transcript.includes('danger') ||
                    transcript.includes('sos') || transcript.includes('police') || transcript.includes('attack')) {
                    statusDiv.textContent = '🚨 EMERGENCY DETECTED! Calling police and sending alerts...';
                    // Automatically trigger police call and SOS
                    document.getElementById('police-button').click();
                    setTimeout(() => document.getElementById('sos-button').click(), 500);
                    // Trigger voice agent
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
        // Stop voice detection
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
    statusDiv.textContent = 'Getting location for police notification...';
    console.log('Police button clicked');

    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(function(position) {
            const lat = position.coords.latitude;
            const lng = position.coords.longitude;
            const location = `${lat},${lng}`;
            console.log('Police location obtained:', location);

            fetch('https://women-safety-and-empowerment-1.onrender.com/call_police', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ location: location }),
            })
            .then(response => {
                console.log('Police response:', response);
                return response.json();
            })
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
            // Fallback to demo location
            const location = "12.9716,77.5946";
            console.log('Using fallback location:', location);
            fetch('https://women-safety-and-empowerment-1.onrender.com/call_police', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ location: location }),
            })
            .then(response => response.json())
            .then(data => {
                statusDiv.innerHTML = `${data.status} (Demo Location)<br><a href="${data.maps_link}" target="_blank">📍 View Location on Maps</a>`;
                showNotification('Police Notified', data.status);
            })
            .catch(error => {
                statusDiv.textContent = 'Error notifying police: ' + error.message;
            });
        });
    } else {
        // Fallback to demo location
        const location = "12.9716,77.5946";
        console.log('Geolocation not supported, using fallback location:', location);
        fetch('/call_police', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ location: location }),
        })
        .then(response => response.json())
        .then(data => {
            statusDiv.innerHTML = `${data.status} (Demo Location)<br><a href="${data.maps_link}" target="_blank">📍 View Location on Maps</a>`;
            showNotification('Police Notified', data.status);
        })
        .catch(error => {
            statusDiv.textContent = 'Error notifying police: ' + error.message;
        });
    }
});

let liveLocationActive = false;
let liveLocationInterval = null;
let currentSessionId = null;

document.getElementById('live-location-button').addEventListener('click', function() {
    const statusDiv = document.getElementById('status');
    const button = document.getElementById('live-location-button');

    if (!liveLocationActive) {
        // Start live location sharing
        statusDiv.textContent = 'Starting live location sharing...';
        console.log('Starting live location sharing');

        // Generate a session ID
        currentSessionId = 'session_' + Date.now();

        // Start session
        fetch('https://women-safety-and-empowerment-1.onrender.com/start_live_location', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ session_id: currentSessionId, duration: 30 }), // 30 minutes
        })
        .then(response => response.json())
        .then(data => {
            console.log('Live location started:', data);
            liveLocationActive = true;
            button.textContent = '🔴 Stop Live Location';
            button.style.backgroundColor = '#ff4444';
            statusDiv.textContent = 'Live location sharing active - Contacts notified';

            // Start updating location every 30 seconds
            liveLocationInterval = setInterval(() => {
                if (navigator.geolocation) {
                    navigator.geolocation.getCurrentPosition(position => {
                        const lat = position.coords.latitude;
                        const lng = position.coords.longitude;
                        const location = `${lat},${lng}`;

                        fetch('https://women-safety-and-empowerment-1.onrender.com/update_live_location', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                            },
                            body: JSON.stringify({ session_id: currentSessionId, location: location }),
                        })
                        .then(response => response.json())
                        .then(data => {
                            console.log('Location updated:', data);
                        })
                        .catch(error => {
                            console.error('Update location error:', error);
                        });
                    }, error => {
                        console.error('Geolocation error during update:', error);
                        // Use fallback location
                        const location = "12.9716,77.5946";
                        fetch('/update_live_location', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                            },
                            body: JSON.stringify({ session_id: currentSessionId, location: location }),
                        });
                    });
                }
            }, 30000); // Update every 30 seconds
        })
        .catch(error => {
            console.error('Start live location error:', error);
            statusDiv.textContent = 'Error starting live location sharing';
        });
    } else {
        // Stop live location sharing
        statusDiv.textContent = 'Stopping live location sharing...';
        console.log('Stopping live location sharing');

        fetch('/stop_live_location', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ session_id: currentSessionId }),
        })
        .then(response => response.json())
        .then(data => {
            console.log('Live location stopped:', data);
            liveLocationActive = false;
            if (liveLocationInterval) {
                clearInterval(liveLocationInterval);
                liveLocationInterval = null;
            }
            button.textContent = '📍 Start Live Location';
            button.style.backgroundColor = '';
            statusDiv.textContent = 'Live location sharing stopped';
            currentSessionId = null;
        })
        .catch(error => {
            console.error('Stop live location error:', error);
            statusDiv.textContent = 'Error stopping live location sharing';
        });
    }
});

document.getElementById('sos-button').addEventListener('click', function() {
    alert('SOS button clicked');
    const statusDiv = document.getElementById('status');
    statusDiv.textContent = 'Getting location for SOS alert...';
    console.log('SOS button clicked');

    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(function(position) {
            const lat = position.coords.latitude;
            const lng = position.coords.longitude;
            const location = `${lat},${lng}`;
            console.log('SOS location obtained:', location);

            fetch('/sos', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ location: location }),
            })
            .then(response => {
                console.log('SOS response:', response);
                return response.json();
            })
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
            console.error('SOS location error:', error);
            // Fallback to demo location
            const location = "12.9716,77.5946";
            console.log('Using fallback location:', location);
            fetch('/sos', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ location: location }),
            })
            .then(response => response.json())
            .then(data => {
                statusDiv.textContent = data.status + ' (Demo Location)';
                showNotification('SOS Alert Sent', data.status);
            })
            .catch(error => {
                statusDiv.textContent = 'Error sending SOS: ' + error.message;
            });
        });
    } else {
        // Fallback to demo location
        const location = "12.9716,77.5946";
        console.log('Geolocation not supported, using fallback location:', location);
        fetch('/sos', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ location: location }),
        })
        .then(response => response.json())
        .then(data => {
            statusDiv.textContent = data.status + ' (Demo Location)';
            showNotification('SOS Alert Sent', data.status);
        })
        .catch(error => {
            statusDiv.textContent = 'Error sending SOS: ' + error.message;
        });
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

function setupShakeDetection() {
    let lastShake = 0;
    const shakeThreshold = 15; // Adjust sensitivity

    window.addEventListener('devicemotion', function(event) {
        const acc = event.accelerationIncludingGravity;
        const now = Date.now();

        if (now - lastShake < 1000) return; // Prevent multiple triggers

        const shake = Math.abs(acc.x) + Math.abs(acc.y) + Math.abs(acc.z);
        if (shake > shakeThreshold) {
            lastShake = now;
            // Trigger SOS automatically
            document.getElementById('sos-button').click();
            showNotification('Shake Detected', 'SOS Alert Triggered');
        }
    });
}
