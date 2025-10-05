# 🕺 Dance Frenzy AI: Pose Analysis Engine

A comprehensive Python application that analyzes dance videos to perform single and multi-person body pose estimation. The project includes a standalone desktop GUI for local analysis and a containerized Flask API server for remote processing and deployment.

---

## ✨ Features

- **Multi-Person Pose Estimation**: Detects and analyzes the body keypoints of multiple people in a single video.
- **Rich Data Analysis**: Extracts detailed parameters for each person, including all 33 body landmarks, visibility scores, and bounding boxes.
- **Standalone Desktop GUI**: An all-in-one `customtkinter` application for a polished user experience, featuring:
    - Sidebar navigation.
    - A loading screen during processing to prevent UI lag.
    - Real-time video playback with skeleton overlays.
    - An analysis dashboard with a data summary and a graph of movement over time.
- **Flask API Server**: A robust server backend (`app.py`) for processing video uploads remotely.
- **Dockerized for Deployment**: The server is fully containerized with Docker, making it easy to deploy on any cloud platform.

---

## 📂 Project Structure
```
.
├── models/               # (Auto-generated) AI models for person detection
├── analyze_video.py      # Original core analysis script (used by app.py)
├── app.py                # The Flask API server
├── professional_gui.py   # The main standalone desktop application
├── server_gui.py         # A control panel GUI for the Flask server
├── test_api.py           # A client script to test the Flask API
├── Dockerfile            # Blueprint for building the server's Docker image
├── requirements.txt      # All Python dependencies for the project
└── README.md             # This documentation file
```

---

## 🛠️ Setup and Installation

### Prerequisites
- Python 3.10+
- Git
- Docker Desktop (for containerizing and running the server)

### Installation Steps
1.  **Clone the Repository:**
    ```bash
    git clone <your-repository-url>
    cd <your-repository-name>
    ```

2.  **Create and Activate a Virtual Environment:**
    ```bash
    # For Windows
    python -m venv venv
    .\venv\Scripts\activate

    # For macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

---

## 🚀 Usage

This project contains two main applications: a standalone GUI and a web server.

### 1. Running the Standalone Desktop GUI
This is the all-in-one application for local use. It does not require the server to be running.
```bash
python professional_gui.py
```
Click the "Select Video to Analyze" button to begin.

### 2. Running the Server
The server can be run in multiple ways for API-based analysis.

#### Method A: Using the Server Control Panel (Recommended)
This GUI starts the server and shows its logs in a console window.
```bash
python server_gui.py
```
Click the "Start Server" button inside the application.

#### Method B: Using Docker (for Deployment & Testing)
This runs the server inside a container, just like it would be in the cloud.
1.  **Build the image:**
    ```bash
    docker build -t dance-frenzy-api .
    ```
2.  **Run the container:**
    ```bash
    docker run -p 5000:5000 --rm --name dance-api dance-frenzy-api
    ```

#### Testing the Server API
Once the server is running (using either method), open a **new terminal** and use the `test_api.py` script to send it a video.
> **Note:** You may need to edit the `VIDEO_PATH` variable inside `test_api.py`.
```bash
python test_api.py
```

---

## ☁️ Deployment

The Flask server is designed for cloud deployment. The high-level steps are:
1.  **Push the Docker Image:** Tag and push your `dance-frenzy-api` image to a container registry like Docker Hub.
2.  **Launch a Cloud Server:** Create a virtual server (e.g., a free-tier `t2.micro` on AWS EC2) running Ubuntu.
3.  **Configure Security:** Open ports 22 (for SSH), 80 (for HTTP), and 5000 (for testing) in your server's firewall/security group.
4.  **Deploy:** SSH into the server, install Docker, pull your image from the registry, and run it with `docker run -d -p 80:5000 your-image-name`. Your API will be live at the server's public IP address.