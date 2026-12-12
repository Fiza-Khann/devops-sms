import os
from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    course = db.Column(db.String(100), nullable=False)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email, "course": self.course}


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///students.db")
    app.config["APP_VERSION"] = os.getenv("APP_VERSION", "1.0")
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    with app.app_context():
        db.create_all()

    # ---------- Web pages ----------
    @app.route("/")
    def index():
        students = Student.query.order_by(Student.id).all()
        return render_template("index.html", students=students, version=app.config["APP_VERSION"])

    @app.route("/add", methods=["POST"])
    def add():
        s = Student(name=request.form["name"], email=request.form["email"], course=request.form["course"])
        db.session.add(s)
        db.session.commit()
        return redirect(url_for("index"))

    @app.route("/edit/<int:sid>", methods=["GET", "POST"])
    def edit(sid):
        s = db.get_or_404(Student, sid)
        if request.method == "POST":
            s.name = request.form["name"]
            s.email = request.form["email"]
            s.course = request.form["course"]
            db.session.commit()
            return redirect(url_for("index"))
        return render_template("edit.html", s=s)

    @app.route("/delete/<int:sid>", methods=["POST"])
    def delete(sid):
        s = db.get_or_404(Student, sid)
        db.session.delete(s)
        db.session.commit()
        return redirect(url_for("index"))

    # ---------- JSON API (used by tests) ----------
    @app.route("/api/students", methods=["GET"])
    def api_list():
        return jsonify([s.to_dict() for s in Student.query.all()])

    @app.route("/api/students", methods=["POST"])
    def api_add():
        data = request.get_json()
        if not data or not all(k in data for k in ("name", "email", "course")):
            return jsonify({"error": "name, email and course are required"}), 400
        s = Student(name=data["name"], email=data["email"], course=data["course"])
        db.session.add(s)
        db.session.commit()
        return jsonify(s.to_dict()), 201

    @app.route("/api/students/<int:sid>", methods=["PUT"])
    def api_update(sid):
        s = db.get_or_404(Student, sid)
        data = request.get_json() or {}
        for k in ("name", "email", "course"):
            if k in data:
                setattr(s, k, data[k])
        db.session.commit()
        return jsonify(s.to_dict())

    @app.route("/api/students/<int:sid>", methods=["DELETE"])
    def api_delete(sid):
        s = db.get_or_404(Student, sid)
        db.session.delete(s)
        db.session.commit()
        return jsonify({"deleted": sid})

    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "version": app.config["APP_VERSION"]})

    return app
