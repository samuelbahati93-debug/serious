from flask import Flask, request, jsonify, render_template
import psycopg2

app = Flask(__name__)

# 🔗 Supabase connection (POOLER)
def connect_db():
    return psycopg2.connect(
        host="aws-1-eu-central-2.pooler.supabase.com",
        database="postgres",
        user="postgres.otkymvicsflelgrmktii",
        password="deadz4g1p0ssword",
        port=6543,
        sslmode="require"
    )

# 🏠 Login page
@app.route("/")
def home():
    return render_template("index.html")

# 📝 Register page
@app.route("/register-page")
def register_page():
    return render_template("register.html")

# 🔐 LOGIN
@app.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json()
        email = data.get("email")
        password = data.get("password")

        conn = connect_db()
        cur = conn.cursor()

        cur.execute(
            "SELECT id, email FROM users WHERE email = %s AND password = %s",
            (email, password)
        )

        user = cur.fetchone()

        cur.close()
        conn.close()

        if not user:
            return jsonify({"status": "error", "message": "Invalid login"})

        return jsonify({
            "status": "success",
            "user": {"id": user[0], "email": user[1]}
        })

    except Exception as e:
        print("ERROR:", e)
        return jsonify({"status": "error", "message": str(e)})

# ➕ REGISTER
@app.route("/register", methods=["POST"])
def register():
    try:
        data = request.get_json()
        email = data.get("email")
        password = data.get("password")

        conn = connect_db()
        cur = conn.cursor()

        # prevent duplicate emails
        cur.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cur.fetchone():
            return jsonify({"status": "error", "message": "Email already exists"})

        cur.execute(
            "INSERT INTO users (email, password) VALUES (%s, %s) RETURNING id",
            (email, password)
        )

        user_id = cur.fetchone()[0]

        conn.commit()
        cur.close()
        conn.close()

        return jsonify({"status": "success", "user_id": user_id})

    except Exception as e:
        print("ERROR:", e)
        return jsonify({"status": "error", "message": str(e)})

if __name__ == "__main__":
    app.run(debug=True)