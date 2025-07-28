# Final Year Project: Automated Robot with Camera Detection via Flask

## Project Overview

This project is a collaborative final year engineering project that integrates a Flask-based web interface for real-time camera detection with an autonomous robot controlled by a Jetson Nano. The goal of the project is to monitor and visualize the robot's environment using a web-based dashboard while the robot navigates autonomously.

## Features

* Real-time camera feed accessible through a web interface
* Flask-based video streaming
* Autonomous robot movement managed by Jetson Nano
* Firebase integration for logging or remote access (if applicable)
* Modular and extensible design for future development

## Technologies Used

* **Backend:** Python, Flask
* **Frontend:** HTML, CSS, JavaScript (Bootstrap)
* **Robot Control:** Python on Jetson Nano
* **Hardware:** Jetson Nano, Motor Drivers, Sensors, Camera Module
* **Other:** Firebase (via serviceAccountKey.json)

## Project Structure

```
FINAL-YEAR-GRAD-PROJECT/
├── static/                     # Static files (CSS, JS)
├── templates/                  # HTML templates for Flask
├── .env                        # Environment variables
├── app.py                      # Main Flask application
├── jetson-nano.py              # Jetson Nano logic with Flask
├── package.json                # JS dependencies (if any frontend packages used)
├── readme.md                   # Project documentation
├── requirements.txt            # Python dependencies
```

## Getting Started

### Prerequisites

* Python 3.x
* Flask
* Jetson Nano with proper GPIO and camera libraries installed

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/yasserfedsi/final-year-grad-project.git
   cd final-year-grad-project
   ```
2. Create a virtual environment and activate it:

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```
4. Run the Flask server:

   ```bash
   python app.py
   ```
5. Open your browser and navigate to:

   ```
   http://localhost:5000
   ```

## Notes on Robot Behavior

The robot runs autonomously using code deployed separately on the Jetson Nano. The Flask web interface only serves to display the live camera feed for monitoring purposes.

## Contributing

This project was created for academic purposes. Contributions or suggestions for improvement are welcome.

## License

This project is licensed under the MIT License.

## Acknowledgments

* Flask Documentation
* NVIDIA Jetson Nano Resources
* Firebase Documentation
* Open source community for libraries and guidance

---

Developed by \[Fedsi Yasser] and \[Zaoui Mohamed Lamine] as part of the Final Year Project.
