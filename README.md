# IntelliRoute - Smart Traffic & Safe Route System

## Overview

IntelliRoute is a Full Stack Web Application developed using Flask, SQLite, HTML, CSS, JavaScript, and TomTom APIs. The system helps users find smart, safe, and efficient travel routes based on real-time traffic information.

The application also provides community-based traffic reporting, route feedback collection, traffic analytics, and personalized route history management.

---

## Objectives

- Provide real-time traffic information.
- Suggest safer and faster travel routes.
- Allow users to report traffic incidents.
- Enable community interaction through comments and reports.
- Maintain route search history.
- Collect user feedback for route recommendations.
- Display traffic analytics and statistics.

---

## Features

### 1. User Authentication

- User Registration
- User Login
- User Logout
- Session Management
- Protected Routes

### 2. Smart Route Recommendation

- Source and Destination Search
- Multiple Route Suggestions
  - Fastest Route
  - Safest Route
  - Balanced Route
- Interactive Route Visualization

### 3. Real-Time Traffic Monitoring

- Live Traffic Status Check
- Traffic Classification:
  - Low Traffic
  - Medium Traffic
  - High Traffic

### 4. Route History

- Stores Route Searches
- Stores Traffic Checks
- Personal User History
- Delete History Records

### 5. Community Reports

Users can:

- Create Reports
- View Reports
- Edit Own Reports
- Delete Own Reports
- Comment on Reports

Severity Levels:

- High
- Medium
- Low

### 6. Feedback System

Users can:

- Rate Routes
- Submit Feedback
- View Feedback History

### 7. Analytics Dashboard

Displays:

- Total Traffic Checks
- High Traffic Count
- Low Traffic Count
- Total Community Reports
- High Severity Reports
- Medium Severity Reports
- Low Severity Reports

---

## Technologies Used

### Frontend

- HTML5
- CSS3
- JavaScript
- Leaflet.js

### Backend

- Python
- Flask

### Database

- SQLite

### APIs

- TomTom Traffic API
- TomTom Routing API

---

## Project Architecture

User Interface (HTML, CSS, JavaScript)

↓

Flask Backend

↓

Business Logic

↓

SQLite Database

↓

TomTom APIs

---

## Database Tables

### Users

Stores:

- User ID
- Username
- Password

### Traffic History

Stores:

- User
- Source
- Destination
- Traffic Status
- Timestamp

### Posts

Stores:

- Username
- Title
- Location
- Severity
- Description
- Created Date

### Comments

Stores:

- Post ID
- Username
- Comment
- Timestamp

### Route Feedback

Stores:

- Username
- Source
- Destination
- Rating
- Feedback

---

## Project Structure

traffic-route-system/

├── backend/

│   ├── app.py

│   ├── database.py

│   ├── route_logic.py

│   ├── traffic_service.py

│   ├── users.db

│   ├── traffic.db

│

│   ├── static/

│   │   ├── style.css

│   │   └── blog.js

│

│   └── templates/

│       ├── login.html

│       ├── register.html

│       ├── dashboard.html

│       ├── history.html

│       ├── posts.html

│       ├── create_post.html

│       ├── edit_post.html

│       ├── post_details.html

│       └── feedbacks.html

│

├── requirements.txt

├── README.md

└── .gitignore

---

## Installation

### Step 1: Clone Repository

```bash
git clone <repository-url>
cd traffic-route-system
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv
```

### Step 3: Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

### Step 4: Install Required Packages

```bash
pip install -r requirements.txt
```

### Step 5: Run Application

```bash
python backend/app.py
```

### Step 6: Open Browser

```text
http://127.0.0.1:5000
```

---

## Security Features

- Session-Based Authentication
- Protected Pages
- Unauthorized Access Prevention
- Personal Route History
- Users Can Edit Only Their Own Reports
- Users Can Delete Only Their Own Reports

---

## Expected Outcomes

- Improved route planning
- Better traffic awareness
- Community-driven traffic updates
- Real-time traffic insights
- Enhanced travel safety

---

## Future Enhancements

- Traffic Prediction using Machine Learning
- Email Notifications
- Mobile Application
- User Profile Management
- Real-Time Alerts
- Advanced Route Optimization

---

## Learning Outcomes

This project demonstrates:

- Full Stack Web Development
- Flask Framework
- REST API Integration
- Database Management
- User Authentication
- CRUD Operations
- Session Management
- Interactive Maps
- Third-Party API Integration
- Community-Based Reporting Systems

---

## Author

**IntelliRoute - Smart Traffic & Safe Route System**

Developed as a Full Stack Web Development Project using Flask, SQLite, HTML, CSS, JavaScript, Leaflet.js, and TomTom APIs.