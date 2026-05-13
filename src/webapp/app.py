import os
import hashlib
import logging
from logging.handlers import SysLogHandler
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "change-me-in-production")

DB_USER = os.environ.get("DB_USER", "root")
DB_PASS = os.environ.get("DB_PASS", "rootpass")
DB_HOST = os.environ.get("DB_HOST", "db")
DB_NAME = os.environ.get("DB_NAME", "webapp")
app.config["SQLALCHEMY_DATABASE_URI"] = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
ALLOWED_EXTENSIONS = {"txt", "pdf", "png", "jpg", "jpeg", "gif"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

db = SQLAlchemy(app)

AI_HOST = os.environ.get("AI_HOST", "ai")
AI_PORT = int(os.environ.get("AI_SYSLOG_PORT", "514"))
syslog_handler = SysLogHandler(address=(AI_HOST, AI_PORT))
syslog_handler.setLevel(logging.INFO)
logger = logging.getLogger("webapp_events")
logger.setLevel(logging.INFO)
logger.addHandler(syslog_handler)


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(64), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    comments = db.relationship("Comment", backref="user", lazy=True)
    uploads = db.relationship("Upload", backref="user", lazy=True)


class Comment(db.Model):
    __tablename__ = "comments"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())


class Upload(db.Model):
    __tablename__ = "uploads"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())


def hash_password(plain):
    return hashlib.sha256(plain.encode()).hexdigest()


def ensure_upload_dir():
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


def current_user():
    uid = session.get("user_id")
    if uid is None:
        return None
    return db.session.get(User, uid)


_db_initialized = False

@app.before_request
def init_db_once():
    global _db_initialized
    if not _db_initialized:
        db.create_all()
        _db_initialized = True


@app.route("/")
def index():
    user = current_user()
    if user:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    if not username or not password:
        flash("Username and password are required.")
        return redirect(url_for("register"))
    if User.query.filter_by(username=username).first():
        logger.info("AUTH_REGISTER_FAILED user=%s reason=duplicate_username src=%s", username, request.remote_addr)
        flash("Username already taken.")
        return redirect(url_for("register"))
    new_user = User(username=username, password_hash=hash_password(password))
    db.session.add(new_user)
    db.session.commit()
    logger.info("AUTH_REGISTER_OK user=%s src=%s", username, request.remote_addr)
    flash("Registration successful. Please sign in.")
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    user = User.query.filter_by(username=username, password_hash=hash_password(password)).first()
    if user is None:
        logger.info("AUTH_LOGIN_FAILED user=%s src=%s", username, request.remote_addr)
        flash("Invalid username or password.")
        return redirect(url_for("login"))
    session["user_id"] = user.id
    logger.info("AUTH_LOGIN_OK user=%s src=%s", username, request.remote_addr)
    return redirect(url_for("dashboard"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/dashboard")
def dashboard():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    comments = Comment.query.order_by(Comment.created_at.desc()).limit(20).all()
    uploads = Upload.query.order_by(Upload.created_at.desc()).limit(20).all()
    return render_template("dashboard.html", user=user, comments=comments, uploads=uploads)


@app.route("/comment", methods=["POST"])
def add_comment():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    content = request.form.get("content", "").strip()
    if content:
        c = Comment(user_id=user.id, content=content)
        db.session.add(c)
        db.session.commit()
        logger.info("USER_COMMENT user=%s content_length=%d src=%s", user.username, len(content), request.remote_addr)
    return redirect(url_for("dashboard"))


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/upload", methods=["POST"])
def upload_file():
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    f = request.files.get("file")
    if not f or f.filename == "":
        flash("No file selected.")
        return redirect(url_for("dashboard"))
    if not allowed_file(f.filename):
        logger.info("FILE_UPLOAD_BLOCKED user=%s filename=%s reason=disallowed_extension src=%s", user.username, f.filename, request.remote_addr)
        flash("File type not allowed.")
        return redirect(url_for("dashboard"))
    ensure_upload_dir()
    safe_name = secure_filename(f.filename)
    unique_name = f"{user.id}_{int(__import__('time').time())}_{safe_name}"
    f.save(os.path.join(app.config["UPLOAD_FOLDER"], unique_name))
    rec = Upload(user_id=user.id, filename=unique_name, original_filename=f.filename)
    db.session.add(rec)
    db.session.commit()
    logger.info("FILE_UPLOAD user=%s filename=%s src=%s", user.username, f.filename, request.remote_addr)
    flash("File uploaded.")
    return redirect(url_for("dashboard"))


@app.route("/uploads/<filename>")
def uploaded_file(filename):
    user = current_user()
    if not user:
        return redirect(url_for("login"))
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
