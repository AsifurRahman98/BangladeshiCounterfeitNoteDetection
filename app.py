from flask import Flask, redirect, url_for, session, render_template, request
from authlib.integrations.flask_client import OAuth
import os

# Initialize Flask app
app = Flask(__name__)

# Set secret key for Flask sessions
app.secret_key = os.urandom(24)

# Initialize OAuth object
oauth = OAuth(app)

# Configure Google OAuth with Authlib
google = oauth.register(
    'google',
    client_id='YOUR_GOOGLE_CLIENT_ID',
    client_secret='YOUR_GOOGLE_CLIENT_SECRET',
    authorize_url='https://accounts.google.com/o/oauth2/auth',
    access_token_url='https://accounts.google.com/o/oauth2/token',
    client_kwargs={'scope': 'openid profile email'},
)

# This function will manually retrieve the token from session
def get_google_oauth_token():
    return session.get('google_token')

# This will use the tokengetter function if needed in later requests
google.tokengetter(get_google_oauth_token)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login')
def login():
    # Redirect to Google's login page
    redirect_uri = url_for('auth', _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route('/auth')
def auth():
    # Get the token after successful login
    token = google.authorize_access_token()
    session['google_token'] = token  # Store the token in session
    user_info = google.parse_id_token(token)
    
    # Store user information in session
    session['user'] = user_info
    return redirect('/home')

@app.route('/home')
def home():
    if 'user' in session:
        return render_template('home.html', user=session['user'])
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
