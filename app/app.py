from flask import Flask, request, jsonify, render_template_string
import subprocess

app = Flask(__name__)

# ==============================
# 💬 HTML PAGE (UI inside Python)
# ==============================
HTML_PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Chat — DevOps ChatApp</title>
  <style>
    :root{
      --bg:#0f1724;
      --panel:#0b1220;
      --accent:#7c3aed;
      --muted:#9aa4b2;
      --you:#e6f0ff;
      --glass: rgba(255,255,255,0.03);
    }
    *{box-sizing:border-box}
    html,body{height:100%;margin:0;font-family:Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial; background:linear-gradient(180deg,var(--bg),#071021 120%); color:#e6eef7}

    .app{max-width:900px;margin:40px auto;padding:20px;background:var(--panel);border-radius:14px;box-shadow:0 4px 30px rgba(0,0,0,0.3);display:flex;flex-direction:column;height:80vh}
    h2{text-align:center;margin:0;padding-bottom:10px;border-bottom:1px solid rgba(255,255,255,0.05);color:var(--you)}
    #chat{flex:1;overflow-y:auto;padding:10px;display:flex;flex-direction:column;gap:10px;margin-top:10px}
    .bubble{max-width:75%;padding:10px 14px;border-radius:14px;line-height:1.4}
    .from-me{align-self:flex-end;background:linear-gradient(180deg,var(--accent),#5b21b6);color:white;border-bottom-right-radius:6px}
    .from-you{align-self:flex-start;background:var(--glass);color:var(--you);border-bottom-left-radius:6px;border:1px solid rgba(255,255,255,0.02)}
    .composer{display:flex;gap:10px;border-top:1px solid rgba(255,255,255,0.05);padding-top:10px}
    textarea{flex:1;background:transparent;border:1px solid rgba(255,255,255,0.1);border-radius:10px;padding:10px;color:inherit;font-size:15px;resize:none}
    button{background:linear-gradient(180deg, var(--accent), #5b21b6);border:none;color:white;padding:10px 16px;border-radius:10px;cursor:pointer}
    button:hover{opacity:0.9}
    .typing{display:flex;gap:4px;padding:4px 0}
    .dot{width:6px;height:6px;background:rgba(255,255,255,0.2);border-radius:50%;animation:blink 1s infinite}
    .dot:nth-child(2){animation-delay:0.2s}
    .dot:nth-child(3){animation-delay:0.4s}
    @keyframes blink{0%{opacity:0.2}50%{opacity:1}100%{opacity:0.2}}
  </style>
</head>
<body>
  <div class="app">
    <h2>🚀 DevOps ChatApp (Flask + Docker + Jenkins)</h2>
    <div id="chat">
      <div style="text-align:center;opacity:0.6;">Welcome! Type a message below 👇</div>
    </div>

    <div class="composer">
      <textarea id="message" rows="1" placeholder="Type a message..."></textarea>
      <button id="sendBtn">Send</button>
    </div>
  </div>

  <script>
    const chat = document.getElementById('chat');
    const input = document.getElementById('message');
    const sendBtn = document.getElementById('sendBtn');

    function addMessage(text, from='you') {
      const div = document.createElement('div');
      div.className = 'bubble ' + (from === 'me' ? 'from-me' : 'from-you');
      div.innerText = text;
      chat.appendChild(div);
      chat.scrollTop = chat.scrollHeight;
    }

    function addTyping() {
      const t = document.createElement('div');
      t.className = 'typing';
      t.id = 'typing';
      t.innerHTML = '<div class="dot"></div><div class="dot"></div><div class="dot"></div>';
      chat.appendChild(t);
      chat.scrollTop = chat.scrollHeight;
    }

    function removeTyping() {
      const t = document.getElementById('typing');
      if (t) t.remove();
    }

    async function sendMessage() {
      const text = input.value.trim();
      if (!text) return;
      addMessage(text, 'me');
      input.value = '';
      addTyping();
      try {
        const res = await fetch('/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ message: text })
        });
        removeTyping();
        const data = await res.json();
        addMessage(data.reply || JSON.stringify(data), 'you');
      } catch (err) {
        removeTyping();
        addMessage('Error: ' + err.message, 'you');
      }
    }

    sendBtn.addEventListener('click', sendMessage);
    input.addEventListener('keydown', e => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
      }
    });
  </script>
</body>
</html>
"""

# ==============================
# 💬 Backend (Flask + Ollama optional)
# ==============================
def ask_ollama(prompt):
    """Call Ollama locally with a full path for Windows compatibility."""
    OLLAMA_PATH = r"C:\Users\John Israel\AppData\Local\Programs\Ollama\ollama.exe"  # 👈 update if different

    try:
        result = subprocess.run(
            [OLLAMA_PATH, "run", "llama3", prompt],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=60
        )
        if result.returncode == 0:
            return result.stdout.strip()
        else:
            return f"(Ollama error: {result.stderr.strip()})"
    except Exception as e:
        return f"⚠️ Could not reach Ollama: {e}"


@app.route("/")
def index():
    return render_template_string(HTML_PAGE)

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    user_message = data.get("message", "")
    bot_reply = ask_ollama(user_message)
    return jsonify({"reply": bot_reply})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
