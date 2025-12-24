import React, { useState, useEffect } from 'react';
import './App.css';

function App() {
  const [contacts, setContacts] = useState([]);
  const [status, setStatus] = useState('');
  const [contactName, setContactName] = useState('');
  const [contactPhone, setContactPhone] = useState('');
  const [voiceDetectionActive, setVoiceDetectionActive] = useState(false);
  const [liveLocationActive, setLiveLocationActive] = useState(false);
  const [recognition, setRecognition] = useState(null);
  const [liveLocationInterval, setLiveLocationInterval] = useState(null);
  const [currentSessionId, setCurrentSessionId] = useState(null);

  useEffect(() => {
    loadContacts();
    requestNotificationPermission();
    setupShakeDetection();
  }, []);

  const loadContacts = async () => {
    try {
      const response = await fetch('/contacts');
      const data = await response.json();
      setContacts(data || []);
    } catch (error) {
      console.error('Load contacts error:', error);
      setContacts([]);
    }
  };

  const requestNotificationPermission = () => {
    if ('Notification' in window) {
      Notification.requestPermission();
    }
  };

  const showNotification = (title, body) => {
    if ('Notification' in window && Notification.permission === 'granted') {
      new Notification(title, { body });
    }
  };

  const setupShakeDetection = () => {
    let lastShake = 0;
    const shakeThreshold = 15;

    window.addEventListener('devicemotion', (event) => {
      const acc = event.accelerationIncludingGravity;
      const now = Date.now();

      if (now - lastShake < 1000) return;

      const shake = Math.abs(acc.x) + Math.abs(acc.y) + Math.abs(acc.z);
      if (shake > shakeThreshold) {
        lastShake = now;
        handleSOS();
        showNotification('Shake Detected', 'SOS Alert Triggered');
      }
    });
  };

  const handleSOS = async () => {
    setStatus('Getting location for SOS alert...');
    try {
      const position = await getCurrentPosition();
      const location = `${position.coords.latitude},${position.coords.longitude}`;
      const response = await fetch('/sos', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ location }),
      });
      const data = await response.json();
      setStatus(data.status);
      showNotification('SOS Alert Sent', data.status);
    } catch (error) {
      setStatus('Error sending SOS: ' + error.message);
    }
  };

  const handlePolice = async () => {
    setStatus('Getting location for police notification...');
    try {
      const position = await getCurrentPosition();
      const location = `${position.coords.latitude},${position.coords.longitude}`;
      const response = await fetch('/call_police', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ location }),
      });
      const data = await response.json();
      setStatus(`${data.status}<br><a href="${data.maps_link}" target="_blank">📍 View Location on Maps</a>`);
      showNotification('Police Notified', data.status);
    } catch (error) {
      setStatus('Error notifying police: ' + error.message);
    }
  };

  const handleLiveLocation = async () => {
    if (!liveLocationActive) {
      setStatus('Starting live location sharing...');
      try {
        const sessionId = 'session_' + Date.now();
        setCurrentSessionId(sessionId);
        const response = await fetch('/start_live_location', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ session_id: sessionId, duration: 30 }),
        });
        const data = await response.json();
        setLiveLocationActive(true);
        setStatus('Live location sharing active - Contacts notified');

        const interval = setInterval(async () => {
          try {
            const position = await getCurrentPosition();
            const location = `${position.coords.latitude},${position.coords.longitude}`;
            await fetch('/update_live_location', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ session_id: sessionId, location }),
            });
          } catch (error) {
            console.error('Update location error:', error);
          }
        }, 30000);
        setLiveLocationInterval(interval);
      } catch (error) {
        setStatus('Error starting live location sharing');
      }
    } else {
      setStatus('Stopping live location sharing...');
      try {
        await fetch('/stop_live_location', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ session_id: currentSessionId }),
        });
        setLiveLocationActive(false);
        if (liveLocationInterval) {
          clearInterval(liveLocationInterval);
          setLiveLocationInterval(null);
        }
        setCurrentSessionId(null);
        setStatus('Live location sharing stopped');
      } catch (error) {
        setStatus('Error stopping live location sharing');
      }
    }
  };

  const handleVoiceDetect = () => {
    if (!voiceDetectionActive) {
      setStatus('🎤 Voice Detection Active - Say "help", "emergency", or "danger" to trigger SOS');
      if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        const rec = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
        rec.continuous = true;
        rec.interimResults = false;
        rec.lang = 'en-US';

        rec.onresult = (event) => {
          const transcript = event.results[event.results.length - 1][0].transcript.toLowerCase();
          setStatus(`Heard: "${transcript}"`);

          if (transcript.includes('help') || transcript.includes('emergency') || transcript.includes('danger') ||
              transcript.includes('sos') || transcript.includes('police') || transcript.includes('attack')) {
            setStatus('🚨 EMERGENCY DETECTED! Calling police and sending alerts...');
            handlePolice();
            setTimeout(() => handleSOS(), 500);
            if ('speechSynthesis' in window) {
              const utterance = new SpeechSynthesisUtterance();
              utterance.text = 'Emergency detected. Police and emergency contacts notified. Help is on the way. Stay calm and find a safe place.';
              speechSynthesis.speak(utterance);
            }
          }
        };

        rec.onerror = (event) => {
          setStatus('Voice Detection Error: ' + event.error);
          stopVoiceDetection();
        };

        rec.onend = () => {
          if (voiceDetectionActive) {
            setStatus('Voice Detection ended. Click to restart.');
            stopVoiceDetection();
          }
        };

        rec.start();
        setRecognition(rec);
        setVoiceDetectionActive(true);
      } else {
        setStatus('Voice Detection: Speech recognition not supported in this browser.');
      }
    } else {
      stopVoiceDetection();
    }
  };

  const stopVoiceDetection = () => {
    setVoiceDetectionActive(false);
    if (recognition) {
      recognition.stop();
      setRecognition(null);
    }
    setStatus('Voice Detection stopped.');
  };

  const getCurrentPosition = () => {
    return new Promise((resolve, reject) => {
      if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(resolve, (error) => {
          console.error('Geolocation error:', error);
          // Fallback
          resolve({ coords: { latitude: 12.9716, longitude: 77.5946 } });
        });
      } else {
        reject(new Error('Geolocation not supported'));
      }
    });
  };

  const handleContactSubmit = async (e) => {
    e.preventDefault();
    if (!contactName.trim() || !contactPhone.trim()) {
      setStatus('Please enter both name and phone number');
      return;
    }
    try {
      await fetch('/add_contact', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: contactName, phone: contactPhone }),
      });
      setContactName('');
      setContactPhone('');
      loadContacts();
      setStatus('✅ Contact added successfully!');
    } catch (error) {
      setStatus('❌ Error: ' + error.message);
    }
  };

  return (
    <div className="App">
      <div className="container">
      <h1>🛡️ Women Safety and Empowerment</h1>
      <p>Your safety is our priority. Shake your device to trigger SOS automatically.</p>
      <div className="button-grid">
        <button onClick={handleSOS}>🚨 SOS - Send Alert</button>
        <button onClick={handlePolice}>🚔 Call Police</button>
        <button onClick={handleLiveLocation}>
          {liveLocationActive ? '🔴 Stop Live Location' : '📍 Start Live Location'}
        </button>
        <button onClick={handleVoiceDetect}>
          {voiceDetectionActive ? '🔴 Stop Voice Detection' : '🎤 Voice Detection'}
        </button>
      </div>
      <div className="status" dangerouslySetInnerHTML={{ __html: status }}></div>

      <h2>Emergency Contacts</h2>
      <form onSubmit={handleContactSubmit} className="contact-form">
        <div className="input-group">
          <input
            type="text"
            value={contactName}
            onChange={(e) => setContactName(e.target.value)}
            placeholder="Contact Name"
            required
          />
          <input
            type="tel"
            value={contactPhone}
            onChange={(e) => setContactPhone(e.target.value)}
            placeholder="Phone Number"
            required
          />
        </div>
        <button type="submit">Add Contact</button>
      </form>
      <ul className="contact-list">
        {contacts.length === 0 ? (
          <li style={{ color: '#666', fontStyle: 'italic' }}>No contacts added yet</li>
        ) : (
          contacts.map((contact, index) => (
            <li key={index}>{contact.name || 'Unknown'}: {contact.phone || 'No phone'}</li>
          ))
        )}
      </ul>
      </div>
    </div>
  );
}

export default App;
