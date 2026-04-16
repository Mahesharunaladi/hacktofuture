// Capture keystroke dynamics
let keystrokes = [];
let lastKeyTime = Date.now();

document.addEventListener('keydown', (e) => {
  const now = Date.now();
  const dwell = 0; // simple mock, standard dwell would require keyup
  
  keystrokes.push({
    key: e.key,
    time: now,
    dwell: dwell,
    flight: now - lastKeyTime
  });
  lastKeyTime = now;
  
  // Send mostly batches to avoid spamming or per key for real-time
  sendTelemetry("human.keystroke", { data: keystrokes.slice(-10) });
});

// Capture mouse movements with simple throttling
let lastMouseTime = 0;
document.addEventListener('mousemove', (e) => {
  const now = Date.now();
  if (now - lastMouseTime > 200) { // Throttle to 5Hz
      sendTelemetry("human.mouse", { x: e.clientX, y: e.clientY, time: now });
      lastMouseTime = now;
  }
});

function sendTelemetry(type, payload) {
  fetch('/otel', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ type, payload, userId: "user-123", timestamp: Date.now() })
  });
}
