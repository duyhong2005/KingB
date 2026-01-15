from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "badminton_secret"

# ================= DỮ LIỆU GIẢ =================
users = []   # Lưu tài khoản
courts = ["Sân 1", "Sân 2", "Sân 3"]
bookings = []

# ================= TRANG CHỦ =================
@app.route("/")
def index():
    return render_template("index.html", bookings=bookings)

# ================= ĐĂNG KÝ =================
@app.route("/register", methods=["GET", "POST"])
def register():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Kiểm tra trùng tài khoản
        for u in users:
            if u["username"] == username:
                error = "Tài khoản đã tồn tại!"
                return render_template("register.html", error=error)

        # Mã hóa mật khẩu
        password_hash = generate_password_hash(password)

        users.append({
            "username": username,
            "password": password_hash
        })

        return redirect("/login")

    return render_template("register.html")

# ================= ĐĂNG NHẬP =================
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        for u in users:
            if u["username"] == username:
                # Kiểm tra mật khẩu
                if check_password_hash(u["password"], password):
                    session["user"] = username
                    return redirect("/")
                else:
                    error = "Sai mật khẩu!"
                    break
        else:
            error = "Tài khoản không tồn tại!"

    return render_template("login.html", error=error)

# ================= ĐĂNG XUẤT =================
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")

# ================= ĐẶT SÂN =================
@app.route("/booking", methods=["GET", "POST"])
def booking():
    if "user" not in session:
        return redirect("/login")

    # Dữ liệu sân chuyên nghiệp hơn
    courts = [
        {"name": "Sân 1", "price": 100000},
        {"name": "Sân 2", "price": 120000},
        {"name": "Sân 3", "price": 150000}
    ]

    time_slots = [
        "06:00 - 07:00", "07:00 - 08:00", "08:00 - 09:00",
        "17:00 - 18:00", "18:00 - 19:00", "19:00 - 20:00"
    ]

    if request.method == "POST":
        session["current_booking"] = {
            "court": request.form["court"],
            "date": request.form["date"],
            "time": request.form["time"],
            "price": request.form["price"]
        }
        return redirect("/payment")

    return render_template(
        "booking.html",
        courts=courts,
        time_slots=time_slots
    )


# ================= THANH TOÁN =================
@app.route("/payment", methods=["GET", "POST"])
def payment():
    booking = session.get("current_booking")

    if request.method == "POST":
        booking["status"] = "Đã thanh toán"
        booking["user"] = session["user"]
        bookings.append(booking)
        session.pop("current_booking")
        return redirect("/")

    return render_template("payment.html", booking=booking)

if __name__ == "__main__":
    app.run(debug=True)
