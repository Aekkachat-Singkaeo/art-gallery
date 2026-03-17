from . import db
from flask_login import UserMixin


class User(db.Model, UserMixin):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100), unique=True)

    password = db.Column(db.String(200))

    avatar = db.Column(db.String(300), default="/static/avatar/default.png")


class Artwork(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200))

    artist = db.Column(db.String(200))     # เพิ่ม

    price = db.Column(db.String(100))

    stock = db.Column(db.Integer)          # เพิ่ม

    category = db.Column(db.String(100))   # เพิ่ม

    image = db.Column(db.String(300))

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

    user = db.relationship("User", backref=db.backref("artworks", lazy=True))

class Cart(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))

    art_id = db.Column(db.Integer, db.ForeignKey("artwork.id"))

    quantity = db.Column(db.Integer, default=1)

    art = db.relationship("Artwork")
