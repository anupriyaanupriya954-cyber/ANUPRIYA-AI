ANUPRIYA AI — PREMIUM PERSONAL ASSISTANT WEBSITE

RUN ON WINDOWS (VS CODE TERMINAL)
1. Open this project folder in VS Code.
2. In Terminal, run:
   py -m venv .venv
   .venv\\Scripts\\activate
   py -m pip install -r requirements.txt
   py app.py
3. Open http://127.0.0.1:5000

RUN ON LINUX / macOS
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   python app.py

UI/UX INCLUDED
- Premium dark purple and black dashboard
- Responsive sidebar and mobile navigation
- Dashboard overview cards
- Personal profile page populated from personal_data.json
- Chat interface with suggested prompts
- Typing indicator and message timestamps
- Recent conversation history stored in this browser
- Clear chat history confirmation
- Dark/light theme saved in this browser
- Responsive mobile layout and accessibility labels

AI DESIGN / LIMITATIONS
This version uses a Python personal-data retrieval system. It does not use a pretrained model, fine-tuning, or neural-network training. It answers supported personal questions from personal_data.json and states when information is missing. The UI's chat history is stored in browser localStorage; it is not model training data.

PRIVACY
The profile API hides email and phone. The local assistant may answer personal contact questions through the chat API. Run locally unless you add authentication, HTTPS, rate limiting and appropriate privacy controls before deployment.
