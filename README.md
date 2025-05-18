# Firebase Auth UI with Flask

A modern authentication interface built using HTML, CSS, and Flask, integrated with Firebase for secure authentication. This project provides a simple and clean user experience for login and signup flows, intended for academic use as part of a PFE (Projet de Fin d'Études).

## Table of Contents

* Introduction
* Features
* Tech Stack
* Folder Structure
* Getting Started
* Firebase Setup
* Environment Variables

## Introduction

This project aims to provide a lightweight and modular authentication interface using Firebase Authentication. The frontend is styled with HTML and CSS, and the backend is powered by Flask, offering a clear separation between presentation and logic layers.

## Features

* Firebase Authentication (Email/Password)
* Clean, responsive UI
* Login and Signup support
* Frontend form validation
* Flask integration for routing and static file serving

## Tech Stack

* **Frontend:** HTML5, CSS3, JavaScript
* **Backend:** Python (Flask)
* **Authentication:** Firebase Authentication

## Folder Structure

```
flask-project/
├── static/
│   └── CSS/
│       └── style.css           # Custom styles
|   └── JS/
|       └── config/
|           └── firebase.config.js
|       └── index.js
├── templates/
│   ├── index.html              # Login/Register page
├── app.py                      # Flask application
├── .env                        # Environment variables (optional)
└── README.md                   # Project documentation
└── requirements.txt            # All python libraries
```

## Getting Started

### Prerequisites

* Python 3.8+
* pip (Python package manager)
* A Firebase project with Email/Password auth enabled

### Installation

1. Clone the repository:

```bash
git clone https://github.com/yasserfedsi/flask-project.git
cd flask-project
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure Firebase:

* Create a Firebase project at [https://console.firebase.google.com/](https://console.firebase.google.com/)
* Enable Email/Password authentication
* Generate Web App credentials
* Add your Firebase config to `.env`

```javascript
export async function loadFirebaseConfig() {
  const response = await fetch("/firebase-config"); // Handling the request from Flask server
  if (!response.ok) {
    throw new Error("Failed to load Firebase config");
  }
  return await response.json();
}
```

4. Run the application:

```bash
python app.py
```

Visit `http://localhost:5000` in your browser.

## Firebase Setup

1. Go to your Firebase project settings.
2. Under the "Web Apps" section, register a new app.
3. Copy the configuration and replace the placeholders in `firebase_config.js`.
4. Ensure Firebase Authentication > Sign-in method > Email/Password is enabled.

## Environment Variables

Create a `.env` file at the root of the project to manage sensitive keys more securely:

```
FIREBASE_API_KEY=your_api_key
FIREBASE_AUTH_DOMAIN=your_project_id.firebaseapp.com
FIREBASE_PROJECT_ID=your_project_id
FIREBASE_STORAGE_BUCKET=your_project_id.appspot.com
FIREBASE_MESSAGING_SENDER_ID=your_sender_id
FIREBASE_APP_ID=your_app_id
```

Example usage in `app.py`:

```python
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv("FIREBASE_API_KEY")
```
