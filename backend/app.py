import os

print("DATABASE PATH:",
      os.path.abspath("users.db"))

from flask import Flask, request, jsonify, session, render_template, redirect
from flask_cors import CORS
from datetime import datetime
import requests
import sqlite3
from traffic_service import get_traffic_data, TOMTOM_API_KEY
from route_logic import classify_traffic
from database import init_db
app = Flask(__name__)
app.secret_key = "supersecretkey"
CORS(app)
# ---------------- TEMP HISTORY STORAGE ----------------
#traffic_history = []
# ---------------- HOME ----------------
@app.route("/")
def home():
    return redirect("/login")

# ---------------- PAGE ROUTES ----------------
@app.route("/login", methods=["GET"])
def login_page():
    return render_template("login.html")

@app.route("/register", methods=["GET"])
def register_page():
    return render_template("register.html")

@app.route("/dashboard", methods=["GET"])
def dashboard():
    if "user" not in session:
        return redirect("/login")
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT title, severity, location
        FROM posts
        ORDER BY id DESC
        LIMIT 5
    """)
    recent_reports = cursor.fetchall()
    conn.close()
    return render_template(
        "dashboard.html",
        recent_reports=recent_reports,
        username=session["user"]
    )

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

# ---------------- REGISTER API ----------------
@app.route("/register", methods=["POST"])
def register():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({
            "error": "User already exists"
        }), 400
    conn.close()
    return jsonify({
        "message": "Registered successfully"
    })


# ---------------- LOGIN API ----------------
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )
    user = cursor.fetchone()
    conn.close()
    if user:
        session["user"] = username
        return jsonify({
            "message": "Login successful"
        })
    return jsonify({
        "error": "Invalid credentials"
    }), 401

# ---------------- TRAFFIC API ----------------
@app.route("/traffic", methods=["POST"])
def traffic_status():

    if "user" not in session:
        return jsonify({
            "error": "Unauthorized"
        }), 401

    data = request.json

    lat = data.get("latitude")
    lon = data.get("longitude")

    traffic_data = get_traffic_data(lat, lon)

    if not traffic_data:
        return jsonify({
            "error": "Traffic data not available"
        }), 500

    flow = traffic_data["flowSegmentData"]

    current_speed = flow["currentSpeed"]
    free_flow_speed = flow["freeFlowSpeed"]

    status = classify_traffic(
        current_speed,
        free_flow_speed
    )

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO traffic_history
    (username, source, destination, status)
    VALUES (?, ?, ?, ?)
    """, (
        session["user"],
        "Traffic Check",
        "Traffic Check",
        status
    ))

    conn.commit()
    conn.close()

    return jsonify({
        "current_speed": current_speed,
        "free_flow_speed": free_flow_speed,
        "traffic_status": status
    })

# ---------------- ROUTE API ----------------
@app.route("/route", methods=["POST"])
def route():

    data = request.json
    start_place = data.get("start")
    end_place = data.get("end")

    # ---------- GEOCODE START ----------

    start_geo_url = (
        f"https://api.tomtom.com/search/2/geocode/"
        f"{start_place}.json?key={TOMTOM_API_KEY}"
    )

    end_geo_url = (
        f"https://api.tomtom.com/search/2/geocode/"
        f"{end_place}.json?key={TOMTOM_API_KEY}"
    )

    start_response = requests.get(start_geo_url).json()
    end_response = requests.get(end_geo_url).json()

    if not start_response["results"] or not end_response["results"]:

        return jsonify({
            "error": "Location not found"
        })

    start_pos = start_response["results"][0]["position"]
    end_pos = end_response["results"][0]["position"]

    start_lat = start_pos["lat"]
    start_lon = start_pos["lon"]

    end_lat = end_pos["lat"]
    end_lon = end_pos["lon"]

    # ---------- ROUTING ----------

    route_url = (
        f"https://api.tomtom.com/routing/1/calculateRoute/"
        f"{start_lat},{start_lon}:{end_lat},{end_lon}/json"
        f"?maxAlternatives=2"
        f"&traffic=true"
        f"&travelMode=car"
        f"&key={TOMTOM_API_KEY}"
    )

    response = requests.get(route_url).json()

    if "routes" not in response:
        return jsonify({
            "error": "Route not found"
        })

    colors = ["red", "blue", "green"]

    names = [
        "Fastest Route",
        "Safest Route",
        "Balanced Route"
    ]

    routes_data = []
    for i, route in enumerate(response["routes"]):
        points = route["legs"][0]["points"]
        coordinates = []
        for point in points:
            coordinates.append([
                point["latitude"],
                point["longitude"]
            ])
        summary = route["summary"]
        routes_data.append({
            "type": names[i],
            "color": colors[i],
            "distance":
                round(summary["lengthInMeters"] / 1000, 2),
            "time":
                round(summary["travelTimeInSeconds"] / 60),
            "coordinates": coordinates
        })
    # SAVE HISTORY
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO traffic_history
    (username, source, destination, status)
    VALUES (?, ?, ?, ?)
    """, (
        session["user"],
        start_place,
        end_place,
        "LOW"
    ))

    conn.commit()
    conn.close()
    return jsonify({
        "routes": routes_data
    })

# ---------------- HISTORY API ----------------
@app.route("/history")
def history():

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM traffic_history
    WHERE username=?
    ORDER BY id DESC
    """, (session["user"],))
    history = cursor.fetchall()
    conn.close()
    return jsonify(history)

@app.route("/history-page")
def history_page():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
    id,
    username,
    source,
    destination,
    status,
    timestamp
    FROM traffic_history
    WHERE username=?
    ORDER BY id DESC
    """, (session["user"],))
    history = cursor.fetchall()
    conn.close()
    return render_template(
        "history.html",
        history=history
    )
#----------------------Posts----------------------
@app.route("/posts")
def posts():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("""
    SELECT
    p.id,
    p.username,
    p.title,
    p.location,
    p.severity,
    p.content,
    p.created_at,
    COUNT(c.id) as comment_count
    FROM posts p
    LEFT JOIN comments c
    ON p.id = c.post_id
    GROUP BY p.id
    ORDER BY p.id DESC
""")

    posts = cursor.fetchall()

    conn.close()

    return render_template(
        "posts.html",
        posts=posts
    )

#-----------------Create Post-------------------
@app.route("/create-post")
def create_post_page():

    if "user" not in session:
        return redirect("/login")

    return render_template("create_post.html")

#----------------------Save Post---------------
@app.route("/create-post", methods=["POST"])
def create_post():

    if "user" not in session:
        return jsonify({
            "error": "Login required"
        })

    data = request.json

    title = data.get("title")
    location = data.get("location")
    severity = data.get("severity")
    content = data.get("content")

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO posts
        (username,title,location,severity,content)
        VALUES(?,?,?,?,?)
        """,(
        session["user"],
        title,
        location,
        severity,
        content
    ))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Post created"
    })

@app.route("/delete-post/<int:post_id>", methods=["DELETE"])
def delete_post(post_id):

    if "user" not in session:
        return jsonify({
            "error": "Login required"
        }), 401

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute(
    """
    DELETE FROM posts
    WHERE id=? AND username=?
    """,
    (post_id, session["user"])
)
    conn.commit()
    if cursor.rowcount == 0:
        conn.close()
        return jsonify({
        "message": "You cannot delete another user's post"
    }), 403
    conn.close()
    return jsonify({
    "message": "Post deleted successfully"
    })

@app.route("/post/<int:post_id>")
def post_details(post_id):

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
        id,
        username,
        title,
        location,
        severity,
        content,
        created_at
        FROM posts
        WHERE id=?
    """,(post_id,))

    post = cursor.fetchone()

    cursor.execute("""
        SELECT
        post_id,
        username,
        comment,
        created_at
        FROM comments
        WHERE post_id=?
        ORDER BY id DESC
    """,(post_id,))

    comments = cursor.fetchall()

    conn.close()

    return render_template(
        "post_details.html",
        post=post,
        comments=comments
    )

@app.route("/add-comment", methods=["POST"])
def add_comment():

    if "user" not in session:
        return jsonify({
            "error":"Login required"
        })

    data = request.json
    post_id = data.get("post_id")
    comment = data.get("comment")
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO comments
        (post_id, username, comment)
        VALUES (?, ?, ?)
    """,(
        post_id,
        session["user"],
        comment
    ))
    conn.commit()
    conn.close()
    return jsonify({
        "message":"Comment added"
    })

@app.route("/edit-post/<int:post_id>")
def edit_post_page(post_id):

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
    id,
    username,
    title,
    location,
    severity,
    content,
    created_at
    FROM posts
    WHERE id=? AND username=?
""", (post_id, session["user"]))

    post = cursor.fetchone()
    if not post:
        return "Unauthorized", 403
    conn.close()
    return render_template(
        "edit_post.html",
        post=post
    )


@app.route("/edit-post/<int:post_id>", methods=["POST"])
def update_post(post_id):
    if "user" not in session:
        return jsonify({
            "error":"Login required"
        })

    data = request.json
    title = data.get("title")
    location = data.get("location")
    severity = data.get("severity")
    content = data.get("content")
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE posts
        SET
        title=?,
        location=?,
        severity=?,
        content=?
        WHERE id=? AND username=?
    """,(
        title,
        location,
        severity,
        content,
        post_id,
        session["user"]
    ))
    conn.commit()
    conn.close()
    return jsonify({
        "message":"Post updated successfully"
    })

@app.route("/analytics")
def analytics():

    if "user" not in session:
        return jsonify({"error":"Login required"})

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM posts")
    total_posts = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM posts WHERE severity='HIGH'"
    )
    high = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM posts WHERE severity='MEDIUM'"
    )
    medium = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM posts WHERE severity='LOW'"
    )
    low = cursor.fetchone()[0]

    conn.close()

    return jsonify({
        "total": total_posts,
        "high": high,
        "medium": medium,
        "low": low
    })
@app.route("/report-analytics")
def report_analytics():

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM posts")
    total = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM posts WHERE severity='HIGH'"
    )
    high = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM posts WHERE severity='MEDIUM'"
    )
    medium = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM posts WHERE severity='LOW'"
    )
    low = cursor.fetchone()[0]

    conn.close()

    return jsonify({
        "total": total,
        "high": high,
        "medium": medium,
        "low": low
    })

@app.route("/delete-history/<int:history_id>",
methods=["DELETE"])
def delete_history(history_id):

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM traffic_history WHERE id=?",
        (history_id,)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message":"History deleted successfully"
    })
@app.route("/submit-feedback", methods=["POST"])
def submit_feedback():

    try:

        data = request.json

        print("DATA RECEIVED:", data)

        conn = sqlite3.connect("users.db")
        cur = conn.cursor()

        cur.execute("""
        INSERT INTO route_feedback
        (username, source, destination,
         rating, feedback)
        VALUES (?, ?, ?, ?, ?)
        """, (

            session.get("user", "Guest"),
            data["source"],
            data["destination"],
            data["rating"],
            data["feedback"]

        ))

        conn.commit()
        conn.close()

        return jsonify({
            "message": "Feedback submitted"
        })

    except Exception as e:

        print("ERROR:", e)

        return jsonify({
            "message": str(e)
        }), 500
    
@app.route("/feedbacks")
def feedbacks():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
    id,
    username,
    source,
    destination,
    rating,
    feedback,
    created_at
    FROM route_feedback
    ORDER BY id DESC
    """)

    feedbacks = cursor.fetchall()

    conn.close()

    return render_template(
        "feedbacks.html",
        feedbacks=feedbacks
    )

# ---------------- START SERVER ----------------
if __name__ == "__main__":

    init_db()

    app.run(debug=True)