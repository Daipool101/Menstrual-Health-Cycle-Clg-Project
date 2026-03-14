import os
from datetime import date, datetime, timedelta

from flask import (Flask, flash, redirect, render_template, request, session,
                   url_for)
from flask_login import (LoginManager, UserMixin, current_user, login_required,
                         login_user, logout_user)
from werkzeug.security import check_password_hash, generate_password_hash

from models import CycleEntry, db, MoodEntry, SymptomEntry, User


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "dev-secret")
    app.config["SQLALCHEMY_DATABASE_URI"] = (
        os.environ.get("DATABASE_URL", "sqlite:///menstrual_cycle.db")
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "login"
    login_manager.init_app(app)


    class AuthUser(UserMixin):
        pass


    @login_manager.user_loader
    def load_user(user_id):
        user = User.query.get(int(user_id))
        if not user:
            return None
        auth_user = AuthUser()
        auth_user.id = user.id
        return auth_user


    # Create database tables when the app starts (Flask 3 removed before_first_request)
    with app.app_context():
        db.create_all()


    def _get_current_user():
        if not current_user.is_authenticated:
            return None
        return User.query.get(int(current_user.get_id()))


    def _predict_next_period(cycle_entries):
        if not cycle_entries:
            return None
        last = cycle_entries[-1]
        if not last.start_date:
            return None
        return last.start_date + timedelta(days=last.cycle_length)


    def _build_calendar(year, month, entries, next_prediction):
        # Return a simple calendar structure for the month.
        first_day = date(year, month, 1)
        start_weekday = first_day.weekday()  # Monday=0
        days_in_month = (date(year, month + 1, 1) - timedelta(days=1)).day if month < 12 else (date(year + 1, 1, 1) - timedelta(days=1)).day

        weeks = []
        week = [None] * 7
        day = 1

        for _ in range(start_weekday):
            week[_] = None

        while day <= days_in_month:
            weekday = (start_weekday + day - 1) % 7
            week[weekday] = {
                "day": day,
                "date": date(year, month, day),
                "is_period": any(
                    e.start_date <= date(year, month, day) <= (e.end_date or e.start_date)
                    for e in entries
                ),
                "is_prediction": next_prediction == date(year, month, day),
            }
            if weekday == 6:
                weeks.append(week)
                week = [None] * 7
            day += 1

        if any(week):
            weeks.append(week)

        return weeks


    @app.route("/")
    def home():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        return redirect(url_for("login"))


    @app.route("/signup", methods=["GET", "POST"])
    def signup():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()

            if not username or not password:
                flash("Username and password are required.", "error")
                return render_template("signup.html")

            if User.query.filter_by(username=username).first():
                flash("Username already exists.", "error")
                return render_template("signup.html")

            new_user = User(
                username=username,
                password_hash=generate_password_hash(password),
            )
            db.session.add(new_user)
            db.session.commit()

            flash("Account created. Please log in.", "success")
            return redirect(url_for("login"))

        return render_template("signup.html")


    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()

            user = User.query.filter_by(username=username).first()
            if not user or not check_password_hash(user.password_hash, password):
                flash("Invalid username or password.", "error")
                return render_template("login.html")

            auth_user = AuthUser()
            auth_user.id = user.id
            login_user(auth_user)

            return redirect(url_for("dashboard"))

        return render_template("login.html")


    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("login"))


    @app.route("/dashboard", methods=["GET", "POST"])
    @login_required
    def dashboard():
        user = _get_current_user()
        if not user:
            return redirect(url_for("login"))

        if request.method == "POST":
            start_str = request.form.get("start_date")
            end_str = request.form.get("end_date")
            cycle_length = request.form.get("cycle_length")

            if not start_str or not cycle_length:
                flash("Start date and cycle length are required.", "error")
                return redirect(url_for("dashboard"))

            try:
                start_date = datetime.fromisoformat(start_str).date()
            except ValueError:
                flash("Invalid start date.", "error")
                return redirect(url_for("dashboard"))

            end_date = None
            if end_str:
                try:
                    end_date = datetime.fromisoformat(end_str).date()
                except ValueError:
                    end_date = None

            try:
                cycle_length = int(cycle_length)
            except ValueError:
                flash("Cycle length must be a number.", "error")
                return redirect(url_for("dashboard"))

            entry = CycleEntry(
                user_id=user.id,
                start_date=start_date,
                end_date=end_date,
                cycle_length=cycle_length,
            )
            db.session.add(entry)
            db.session.commit()

            flash("Cycle entry saved.", "success")
            return redirect(url_for("dashboard"))

        cycles = CycleEntry.query.filter_by(user_id=user.id).order_by(CycleEntry.start_date.asc()).all()
        moods = MoodEntry.query.filter_by(user_id=user.id).order_by(MoodEntry.date.desc()).limit(5).all()
        symptoms = SymptomEntry.query.filter_by(user_id=user.id).order_by(SymptomEntry.date.desc()).limit(5).all()

        next_prediction = _predict_next_period(cycles)

        today = date.today()
        calendar = _build_calendar(today.year, today.month, cycles, next_prediction)

        return render_template(
            "dashboard.html",
            cycles=cycles,
            moods=moods,
            symptoms=symptoms,
            next_prediction=next_prediction,
            calendar=calendar,
        )


    @app.route("/tips")
    @login_required
    def tips():
        return render_template("tips.html")


    @app.route("/mood", methods=["POST"])
    @login_required
    def add_mood():
        user = _get_current_user()
        mood = request.form.get("mood", "").strip()
        date_str = request.form.get("date") or date.today().isoformat()

        try:
            mood_date = datetime.fromisoformat(date_str).date()
        except ValueError:
            mood_date = date.today()

        if mood:
            entry = MoodEntry(user_id=user.id, date=mood_date, mood=mood)
            db.session.add(entry)
            db.session.commit()
            flash("Mood saved.", "success")
        else:
            flash("Mood cannot be empty.", "error")

        return redirect(url_for("dashboard"))


    @app.route("/symptoms", methods=["POST"])
    @login_required
    def add_symptoms():
        user = _get_current_user()
        symptoms = request.form.getlist("symptoms")
        date_str = request.form.get("date") or date.today().isoformat()

        try:
            symptom_date = datetime.fromisoformat(date_str).date()
        except ValueError:
            symptom_date = date.today()

        if symptoms:
            entry = SymptomEntry(user_id=user.id, date=symptom_date, symptoms=", ".join(symptoms))
            db.session.add(entry)
            db.session.commit()
            flash("Symptoms saved.", "success")
        else:
            flash("Select at least one symptom.", "error")

        return redirect(url_for("dashboard"))


    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
