import os
from dotenv import load_dotenv

from flask_bootstrap import Bootstrap5

from flask import Flask, render_template, request, url_for, redirect, flash, send_from_directory
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired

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


# CREATE TABLE IN DB
class User(db.Model):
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
@app.route('/register')
def register():
    return render_template("register.html")


# Login page
@app.route('/login')
def login():
    return render_template("login.html")


# Secret page
@app.route('/secrets')
def secrets():
    return render_template("secrets.html")


# Logout
@app.route('/logout')
def logout():
    pass


# Download page
@app.route('/download')
def download():
    pass


if __name__ == "__main__":
    app.run(debug=True)
