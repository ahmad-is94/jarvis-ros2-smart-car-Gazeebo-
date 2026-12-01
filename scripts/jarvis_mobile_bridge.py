#!/usr/bin/env python3
import os
import ssl
import socket
import json
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from ament_index_python.packages import get_package_share_directory

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>JARVIS AI Smart Car</title>
<style>
  body { background: #0b0f19; color: #00f0ff; font-family: 'Segoe UI', sans-serif; text-align: center; margin: 0; padding: 20px; }
  h1 { letter-spacing: 3px; text-shadow: 0 0 12px #00f0ff; margin-bottom: 5px; }
  .status { color: #8899aa; font-size: 14px; margin-bottom: 20px; }
  #micBtn {
    width: 130px; height: 130px; border-radius: 50%; border: 3px solid #00f0ff;
    background: radial-gradient(circle, #102a43 0%, #0b0f19 100%);
    color: #00f0ff; font-size: 18px; font-weight: bold; cursor: pointer;
    box-shadow: 0 0 25px rgba(0, 240, 255, 0.4); transition: 0.2s;
  }
  #micBtn.listening { border-color: #ff2a55; color: #ff2a55; box-shadow: 0 0 35px rgba(255, 42, 85, 0.8); transform: scale(1.06); }
  #transcript { margin: 18px auto; padding: 12px; max-width: 340px; background: #131b2e; border-radius: 10px; min-height: 24px; color: #fff; font-size: 16px; border: 1px solid #1e2d4a; }
  .grid { display: grid; grid-template-columns: repeat(3, 95px); gap: 12px; justify-content: center; margin-top: 20px; }
  button.ctrl {
    padding: 18px 10px; font-size: 15px; font-weight: bold; border-radius: 12px;
    border: 1px solid #00f0ff; background: #111a2e; color: #00f0ff; cursor: pointer;
  }
  button.ctrl:active { background: #00f0ff; color: #0b0f19; }
  button.stop { border-color: #ff2a55; color: #ff2a55; }
  button.auto { grid-column: span 3; border-color: #00ff88; color: #00ff88; padding: 14px; }
  .text-box { margin-top: 20px; }
  input { padding: 10px; border-radius: 8px; border: 1px solid #00f0ff; background: #131b2e; color: #fff; width: 200px; }
  button.send { padding: 10px 15px; border-radius: 8px; border: none; background: #00f0ff; color: #000; font-weight: bold; }
</style>
</head>
<body>
  <h1>J.A.R.V.I.S.</h1>
  <div class="status" id="status">Tap Mic & Speak Command</div>

  <button id="micBtn" onclick="toggleMic()">🎤 SPEAK</button>
  <div id="transcript">Waiting for voice...</div>

  <div class="grid">
    <div></div>
    <button class="ctrl" onclick="sendCmd('Jarvis move forward')">▲ FWD</button>
    <div></div>
    <button class="ctrl" onclick="sendCmd('Turn left')">◀ LEFT</button>
    <button class="ctrl stop" onclick="sendCmd('Stop')">■ STOP</button>
    <button class="ctrl" onclick="sendCmd('Turn right')">RIGHT ▶</button>
    <div></div>
    <button class="ctrl" onclick="sendCmd('Go backward')">▼ BACK</button>
    <div></div>
    <button class="ctrl auto" onclick="sendCmd('Activate auto mode')">🤖 AUTO OBSTACLE AVOIDANCE</button>
  </div>

  <div class="text-box">
    <input type="text" id="txtCmd" placeholder="Or type command...">
    <button class="send" onclick="sendText()">Send</button>
  </div>

<script>
  function sendCmd(text) {
    document.getElementById('transcript').innerText = 'Sent: "' + text + '"';
    fetch('/cmd', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({command: text})
    });
  }

  function sendText() {
    const val = document.getElementById('txtCmd').value;
    if (val.trim()) { sendCmd(val); document.getElementById('txtCmd').value = ''; }
  }

  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  let recognition = null;
  if (SpeechRecognition) {
    recognition = new SpeechRecognition();
    recognition.lang = 'en-US';
    recognition.interimResults = false;
    recognition.onstart = () => {
      document.getElementById('micBtn').classList.add('listening');
      document.getElementById('status').innerText = 'Listening...';
    };
    recognition.onend = () => {
      document.getElementById('micBtn').classList.remove('listening');
      document.getElementById('status').innerText = 'Tap Mic & Speak Command';
    };
    recognition.onresult = (e) => {
      const speech = e.results[0][0].transcript;
      sendCmd(speech);
    };
    recognition.onerror = (e) => {
      document.getElementById('status').innerText = 'Mic Error: ' + e.error + ' (Use buttons below)';
    };
  } else {
    document.getElementById('status').innerText = 'Speech API unavailable - Use Touch Buttons';
  }

  function toggleMic() {
    if (recognition) { try { recognition.start(); } catch(e) {} }
  }
</script>
</body>
</html>
"""

class JarvisMobileNode(Node):
    def __init__(self):
        super().__init__('jarvis_mobile_bridge')
        self.pub = self.create_publisher(String, '/jarvis/voice_command', 10)

    def publish_command(self, text: str):
        msg = String()
        msg.data = text
        self.pub.publish(msg)
        self.get_logger().info(f'Phone Command -> "{text}"')

ros_node = None

class RequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode('utf-8'))

    def do_POST(self):
        if self.path == '/cmd':
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length).decode('utf-8')
            data = json.loads(body)
            cmd = data.get('command', '')
            if cmd and ros_node:
                ros_node.publish_command(cmd)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"ok":true}')

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

def main(args=None):
    global ros_node
    rclpy.init(args=args)
    ros_node = JarvisMobileNode()

    pkg_share = get_package_share_directory('jarvis_car')
    cert_file = os.path.join(pkg_share, 'certs', 'cert.pem')
    key_file = os.path.join(pkg_share, 'certs', 'key.pem')

    server = HTTPServer(('0.0.0.0', 8443), RequestHandler)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(certfile=cert_file, keyfile=key_file)
    server.socket = ctx.wrap_socket(server.socket, server_side=True)

    ip = get_local_ip()
    print("\n====================================================")
    print("  JARVIS MOBILE PHONE CONTROLLER READY!")
    print(f"  Open this URL on your Phone Browser (Same Wi-Fi):")
    print(f"  -->  https://{ip}:8443")
    print("  (Click 'Advanced -> Proceed' on security warning)")
    print("====================================================\n")

    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        rclpy.spin(ros_node)
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        ros_node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()
