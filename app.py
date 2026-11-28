from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sys
import os
from dotenv import load_dotenv

load_dotenv()

if sys.platform.startswith("win"):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

from pipeline import run

app = Flask(__name__)
CORS(app)

@app.route('/api/route', methods=['POST'])
def route_query():
    data = request.json or {}
    query = data.get('query', '')
    model_name = data.get('model', 'mistral')
    query_lower = query.strip().lower()
    if not query_lower:
        return jsonify({'intent': 'CHAT'})
    
    # Fast path for obvious chat intents to save LLM calls
    if query_lower in ['hi', 'hello', 'hey', 'how are you', 'test', 'ping'] or len(query_lower) < 3:
        return jsonify({'intent': 'CHAT'})

    from router import get_router_chain
    try:
        router_chain = get_router_chain(model_name)
        intent_raw = router_chain.invoke({'query': query}).strip()
        intent = 'CHAT' if 'CHAT' in intent_raw.upper() else 'RESEARCH'
        return jsonify({'intent': intent})
    except Exception as e:
        print(f"Router LLM failed: {e}")
        return jsonify({'intent': 'CHAT'})

@app.route('/api/research', methods=['POST'])
def research():
    data = request.json or {}
    print(f"DEBUG DATA RECEIVED: {data}", flush=True)
    query = data.get('query', '')
    model_name = data.get('model', 'mistral')
    intent = 'RESEARCH' if str(data.get('intent') or '').strip().upper() == 'RESEARCH' else 'CHAT'
    
    print(f"DEBUG MODEL: {model_name}, INTENT: {intent}", flush=True)
    if not query:
        return jsonify({'error': 'Query is required'}), 400

    try:
        result = run(query, model_name=model_name, intent=intent)
        return jsonify({'result': result, 'intent': intent})
    except Exception as e:
        print(f"Pipeline error: {e}")
        return jsonify({'error': str(e)}), 500

from functools import wraps
from db import verify_token, register_user, authenticate_user, save_user_chats, get_user_chats

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            token = auth_header.split(" ")[1] if len(auth_header.split(" ")) > 1 else None
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        email = verify_token(token)
        if not email:
            return jsonify({'error': 'Token is invalid or expired'}), 401
            
        return f(email, *args, **kwargs)
    return decorated

@app.route('/api/auth/register', methods=['POST'])
def register():
    try:
        data = request.json or {}
        email = data.get('email')
        password = data.get('password')
        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400
            
        success, result = register_user(email, password)
        if success:
            return jsonify({'token': result})
        else:
            return jsonify({'error': result}), 400
    except Exception as e:
        return jsonify({'error': f"Database error: {str(e)}"}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.json or {}
        email = data.get('email')
        password = data.get('password')
        if not email or not password:
            return jsonify({'error': 'Email and password required'}), 400
            
        success, result = authenticate_user(email, password)
        if success:
            return jsonify({'token': result})
        else:
            return jsonify({'error': result}), 401
    except Exception as e:
        return jsonify({'error': f"Database error: {str(e)}"}), 500

@app.route('/api/sync', methods=['POST'])
@token_required
def sync_chats(email):
    data = request.json or {}
    threads = data.get('threads', [])
    success = save_user_chats(email, threads)
    if success:
        return jsonify({'status': 'success'})
    else:
        return jsonify({'error': 'Failed to save'}), 500

@app.route('/api/sync', methods=['GET'])
@token_required
def fetch_chats(email):
    threads = get_user_chats(email)
    return jsonify({'threads': threads})

# Serve frontend static files explicitly
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'frontend', 'dist'))
    if path != "" and os.path.exists(os.path.join(static_dir, path)):
        return send_from_directory(static_dir, path)
    return send_from_directory(static_dir, 'index.html')

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') != 'production'
    app.run(host='0.0.0.0', port=port, debug=debug)
