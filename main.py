from flask import Flask, request, jsonify, Blueprint
from sqlalchemy import select
from sqlalchemy.orm import Session
from models import User, db, Product, OTP
# from flask_bcrypt import check_password_hash, generate_password_hash
from werkzeug.security import check_password_hash, generate_password_hash
from flask_jwt_extended import create_access_token, JWTManager
from myjwt import phone_format, generate_otp
from datetime import datetime, timezone

app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = 'hgyutd576uyfutu'
app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql://postgres:12039@localhost:5432/learning"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db.init_app(app)
jwt = JWTManager(app)
auth = Blueprint('auth', __name__)


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data or not all(k in data for k in ("name", "phone", "email", "password")):
        return jsonify({"error": "Ensure all fields are set"}), 400
    email = data.get("email").lower().strip()
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "User already registered"}), 409
    user = User(name=data["name"], phone=data["phone"],
                email=email, password=generate_password_hash(data["password"]))
    db.session.add(user)
    db.session.commit()
    token = create_access_token(identity=user.id)
    return jsonify({"message": "User registered successfully", "Token": token}), 201


@app.route("/login", methods=["GET"])
def login():
    data = request.get_json()
    if not data or not all(k in data for k in ("email", "password")):
        return jsonify({"error": "Ensure all fields are set"}), 400
    email = data.get("email").lower().strip()
    password = data.get("password").strip()
    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password, password):
        return jsonify({"error": "Invalid email or address"}), 409
    token = create_access_token(identity=user.id)
    return jsonify({"message": "Login successful", "Token": token}), 201


@app.route("/products", methods=["GET", "POST"])
def products():
    if request.method == "GET":
        products = Product.query.all()
        product_list = []
        for x in products:
            data = {"id": x.id, "name": x.name,
                    "buying_price": x.buying_price, "selling_price": x.selling_price}
            product_list.append(data)
        return product_list
    elif request.method == "POST":
        data = request.get_json()
        if not data or not (k in data for k in ("name", " buying_price", "selling_price")):
            return jsonify({"error": "Ensure all fields are set"}), 400
        # if name already exists,selling price less than buying price,positive values
        prod = Product(
            name=data["name"], buying_price=data["buying_price"], selling_price=data["selling_price"])
        db.session.add(prod)
        db.session.commit()
        return jsonify({"message": "Product added successfully"}), 200
    else:
        return jsonify({"error": "Method not allowed"}), 400


@auth.route("/forgot_password", methods=["POST"])
def forgot_password():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Ensure all fields are set"}), 400
    user = None
    contact_type = None
    email = data.get("email")
    phone = data.get("phone")
    if email:
        email = email.lower().strip()
        user = User.query.filter_by(email=email).first()
        contact_type = "email"
    elif phone:
        raw_phone = phone.strip()
        try:
            formatted_phone = phone_format(raw_phone)
        except Exception as e:
            return jsonify({"error": str(e)})
        user = User.query.filter_by(phone=formatted_phone).first()
        contact_type = "phone"
    else:
        return jsonify({"error": "Invalid entry"}), 400

    if not user:
        return jsonify({"message": "If user exists an OTP has been sent"}), 200

    OTP.query.filter_by(user_id=user.id).delete()
    otp_code = generate_otp()
    otp_entry = OTP(user_id=user.id, otp=otp_code,
                    created_on=datetime.now(timezone.utc))
    db.session.add(otp_entry)
    db.session.commit()
    return jsonify({"message": "If user exists, an OTP has been sent"}), 200

@auth.route("/verify_otp",methods=["POST"])
def verify_otp():
    data=request.get_json()
    if not data or not all(k in data for k in("email","otp")):
        return jsonify({"error":"ENsure all fileds are set"}),400
    email=data.get("email").lower().strip()
    if  not email:
        return jsonify({"error":"Invalid email"}),400
    pass

app.register_blueprint(auth)
if __name__ == "__main__":
    with app.app_context():
        # db.drop_all()
        db.create_all()
    app.run()
