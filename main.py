import os
from dotenv import load_dotenv

from flask_bootstrap import Bootstrap5

from flask import Flask, render_template, request, url_for, redirect, flash, send_from_directory, session
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String

from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin, login_user, LoginManager, login_required, current_user, logout_user

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
Bootstrap5(app)


# CREATE DATABASE
DB_USER = os.environ.get('DB_USER')
DB_PASS = os.environ.get('DB_PASS', '')
DB_HOST = os.environ.get('DB_HOST')
DB_NAME = os.environ.get('DB_NAME')

class Base(DeclarativeBase):
    pass


app.config['SQLALCHEMY_DATABASE_URI'] = (
    f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}"
)
db = SQLAlchemy(model_class=Base)
db.init_app(app)


# Configure Flask-Login's Login Manager
login_manager = LoginManager()
login_manager.init_app(app)

# Create a user_loader callback
# "user_loader", this callback is used to reload the user object from the user ID stored in the session.
# It should take the str ID of a user, and return the corresponding user object.
@login_manager.user_loader
def load_user(user_id):
    return db.get_or_404(User, user_id)


# CREATE TABLE IN DB
# Add UserMixin to your User model class definition (class User(UserMixin, db.Model):)
# so Flask-Login automatically provides is_active, is_authenticated, is_anonymous, and get_id().
class User(UserMixin, db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    password: Mapped[str] = mapped_column(String(100))
    name: Mapped[str] = mapped_column(String(1000))

with app.app_context():
    db.create_all()


# Home Page
@app.route('/')
def home():
    return render_template("index.html")


# Register page
class UserForm(FlaskForm):
    name = StringField(render_kw={"placeholder": "Name"}, validators=[DataRequired()])
    email = StringField(render_kw={"placeholder":'Email'}, validators=[DataRequired(), Email()])
    password = PasswordField(render_kw={"placeholder":'Password'}, validators=[DataRequired(), Length(min=8)])
    submit = SubmitField(label='Sign me up')

@app.route('/register', methods=['GET', 'POST'])
def register():
    registration_form = UserForm()

    if registration_form.validate_on_submit():
        name = registration_form.name.data
        # Password hashing
        hash_and_salted_password = generate_password_hash(
            registration_form.password.data,
            method='pbkdf2:sha256',
            salt_length=8
        )

        new_user = User(
            name = name,
            email = registration_form.email.data,
            password = hash_and_salted_password
        )
        db.session.add(new_user)
        db.session.commit()

        session['name'] = name

        flash("Registration successful! Please log in.", "success")

        # Passing over the user's name
        return redirect(url_for("login"))

    return render_template("register.html", form=registration_form)


# Login page
class LoginForm(FlaskForm):
    email = StringField(render_kw={"placeholder":'Email'}, validators=[DataRequired(), Email()])
    password = PasswordField(render_kw={"placeholder":'Password'}, validators=[DataRequired(), Length(min=8)])
    submit = SubmitField(label='Let me in')

@app.route('/login', methods=['GET', 'POST'])
def login():
    login_form = LoginForm()

    if login_form.validate_on_submit():
        email = login_form.email.data
        password = login_form.password.data

        # Find the user using email address
        result = db.session.execute(
            db.select(User).where(User.email == email)
        )
        user = result.scalar()

        # Check stored password hash against entered password hashed.
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for("secrets"))
        else:
            flash("Invalid username or password.", "danger")

    return render_template("login.html", form=login_form)


# Secret page
@app.route('/secrets')
@login_required
def secrets():
    return render_template("secrets.html")


# Logout
@app.route('/logout')
def logout():
    logout_user()

    return redirect(url_for("home"))


# Download page
@app.route('/download')
@login_required
def download():
    return send_from_directory('static', path='files/cheat_sheet.pdf')


# 404 - Page not found
@app.errorhandler(404)
def page_not_found(error):
    # Note the '404' status code returned after render_template
    return render_template("404.html"), 404


#  401 - Unauthorised page
@login_manager.unauthorized_handler
def unauthorized():
    return render_template("401.html"), 401


if __name__ == "__main__":
    app.run(debug=True)
