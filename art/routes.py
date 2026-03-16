from flask import Blueprint, render_template, request, redirect, url_for
from . import db
from .models import User, Artwork
from flask_login import login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os

main = Blueprint("main", __name__)

UPLOAD_FOLDER = "art/static/uploads"


# redirect หน้าแรกไป login
@main.route("/")
def index():
    return redirect("/login")


# register
@main.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        user = User(username=username, password=password)

        db.session.add(user)
        db.session.commit()

        return redirect("/login")

    return render_template("register.html")


# login
@main.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):

            login_user(user)
            return redirect("/home")

    return render_template("login.html")


# home + search artwork
@main.route("/home")
@login_required
def home():

    search = request.args.get("search")

    if search:
        arts = Artwork.query.filter(
            Artwork.title.contains(search)
        ).all()
    else:
        arts = Artwork.query.all()

    return render_template("home.html", arts=arts)


# logout
@main.route("/logout")
@login_required
def logout():

    logout_user()
    return redirect("/login")


# add artwork
@main.route("/add_art", methods=["GET","POST"])
@login_required
def add_art():

    if request.method == "POST":

        title = request.form["title"]
        price = request.form["price"]

        image_url = request.form.get("image_url")
        file = request.files.get("image_file")

        image = ""

        if not os.path.exists(UPLOAD_FOLDER):
            os.makedirs(UPLOAD_FOLDER)

        # upload file
        if file and file.filename != "":

            filename = secure_filename(file.filename)
            path = os.path.join(UPLOAD_FOLDER, filename)

            file.save(path)

            image = "/static/uploads/" + filename

        # image URL
        elif image_url:
            image = image_url

        art = Artwork(
            title=title,
            price=price,
            image=image,
            user_id=current_user.id
        )

        db.session.add(art)
        db.session.commit()

        return redirect("/home")

    return render_template("add_art.html")


# edit artwork
@main.route("/edit_art/<int:id>", methods=["GET","POST"])
@login_required
def edit_art(id):

    art = Artwork.query.get_or_404(id)

    if request.method == "POST":

        art.title = request.form["title"]
        art.price = request.form["price"]
        art.image = request.form["image"]

        db.session.commit()

        return redirect(url_for("main.home"))

    return render_template("edit_art.html", art=art)


# delete artwork
@main.route("/delete_art/<int:id>")
@login_required
def delete_art(id):

    art = Artwork.query.get_or_404(id)

    db.session.delete(art)
    db.session.commit()

    return redirect(url_for("main.home"))


# profile
@main.route("/profile")
@login_required
def profile():

    arts = Artwork.query.filter_by(user_id=current_user.id).all()

    return render_template(
        "profile.html",
        user=current_user,
        arts=arts
    )
@main.route("/upload_avatar", methods=["POST"])
@login_required
def upload_avatar():

    file = request.files["avatar"]

    if file:

        filename = secure_filename(file.filename)

        path = os.path.join("art/static/avatar", filename)

        file.save(path)

        current_user.avatar = "/static/avatar/" + filename

        db.session.commit()

    return redirect(url_for("main.profile"))
