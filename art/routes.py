from flask import Blueprint, render_template, request, redirect, url_for, flash
from . import db
from .models import User, Artwork, Cart
from flask_login import login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
main = Blueprint("main", __name__)

UPLOAD_FOLDER = "art/static/uploads"


# ---------------- INDEX ----------------
@main.route("/")
def index():
    return redirect("/login")


# ---------------- REGISTER ----------------
@main.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        # ตรวจสอบ username ซ้ำ
        user = User.query.filter_by(username=username).first()

        if user:
            flash("Username already exists", "error")
            return redirect("/register")

        password_hash = generate_password_hash(password)

        new_user = User(username=username, password=password_hash)

        db.session.add(new_user)
        db.session.commit()

        flash("Account created successfully!", "success")

        return redirect("/login")

    return render_template("register.html")


# ---------------- LOGIN ----------------
@main.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password,password):

            login_user(user)

            flash("Login successful", "success")

            return redirect("/home")

        else:
            flash("Invalid username or password", "error")

    return render_template("login.html")


# ---------------- HOME ----------------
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

    return render_template("home.html",arts=arts)


# ---------------- LOGOUT ----------------
@main.route("/logout")
@login_required
def logout():

    logout_user()

    flash("Logged out successfully", "success")

    return redirect("/login")


# ---------------- ADD ART ----------------
@main.route("/add_art",methods=["GET","POST"])
@login_required
def add_art():

    if request.method == "POST":

        title = request.form["title"]
        artist = request.form["artist"]
        price = request.form["price"]
        stock = request.form["stock"]
        category = request.form["category"]

        image_url = request.form.get("image_url")
        file = request.files.get("image_file")

        image = ""

        if not os.path.exists(UPLOAD_FOLDER):
            os.makedirs(UPLOAD_FOLDER)

        if file and file.filename != "":

            filename = secure_filename(file.filename)

            path = os.path.join(UPLOAD_FOLDER,filename)

            file.save(path)

            image = "/static/uploads/" + filename

        elif image_url:
            image = image_url

        else:
            image = "/static/default.jpg"

        art = Artwork(
            title=title,
            artist=artist,
            price=price,
            stock=stock,
            category=category,
            image=image,
            user_id=current_user.id
        )

        db.session.add(art)
        db.session.commit()

        flash("Artwork added successfully", "success")

        return redirect(url_for("main.home"))

    return render_template("add_art.html")


# ---------------- EDIT ART ----------------
@main.route("/edit_art/<int:id>",methods=["GET","POST"])
@login_required
def edit_art(id):

    art = Artwork.query.get_or_404(id)

    if request.method == "POST":

        art.title = request.form["title"]
        art.artist = request.form["artist"]
        art.price = request.form["price"]
        art.stock = request.form["stock"]
        art.category = request.form["category"]
        art.image = request.form["image"]

        db.session.commit()

        flash("Artwork updated", "success")

        return redirect(url_for("main.home"))

    return render_template("edit_art.html",art=art)


# ---------------- DELETE ART ----------------
@main.route("/delete_art/<int:id>")
@login_required
def delete_art(id):

    art = Artwork.query.get_or_404(id)

    db.session.delete(art)
    db.session.commit()

    flash("Artwork deleted", "success")

    return redirect(url_for("main.home"))


# ---------------- PROFILE ----------------
@main.route("/profile")
@login_required
def profile():

    arts = Artwork.query.filter_by(user_id=current_user.id).all()

    return render_template(
        "profile.html",
        user=current_user,
        arts=arts
    )


# ---------------- UPLOAD AVATAR ----------------
@main.route("/upload_avatar",methods=["POST"])
@login_required
def upload_avatar():

    file = request.files["avatar"]

    if file:

        filename = secure_filename(file.filename)

        path = os.path.join("art/static/avatar",filename)

        file.save(path)

        current_user.avatar = "/static/avatar/" + filename

        db.session.commit()

        flash("Avatar updated", "success")

    return redirect(url_for("main.profile"))

@main.route("/buy/<int:id>")
@login_required
def buy(id):

    art = Artwork.query.get_or_404(id)

    if art.stock > 0:
        art.stock -= 1
        db.session.commit()

    return redirect(url_for("main.home"))
# ---------------- ADD TO CART ----------------
@main.route("/add_to_cart/<int:id>")
@login_required
def add_to_cart(id):

    art = Artwork.query.get_or_404(id)

    item = Cart.query.filter_by(
        user_id=current_user.id,
        art_id=id
    ).first()

    if item:
        item.quantity += 1
    else:
        item = Cart(
            user_id=current_user.id,
            art_id=id,
            quantity=1
        )
        db.session.add(item)

    db.session.commit()

    return redirect(url_for("main.home"))


# ---------------- CART PAGE ----------------
@main.route("/cart")
@login_required
def cart():

    items = Cart.query.filter_by(user_id=current_user.id).all()

    total = 0

    for item in items:
        total += int(item.art.price) * item.quantity

    return render_template("cart.html",items=items,total=total)


# ---------------- REMOVE CART ----------------
@main.route("/remove_cart/<int:id>")
@login_required
def remove_cart(id):

    item = Cart.query.get_or_404(id)

    db.session.delete(item)

    db.session.commit()

    return redirect(url_for("main.cart"))

