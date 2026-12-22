from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime


db = SQLAlchemy()


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'change-this-secret'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///survey.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    @app.route('/')
    def home():
        return render_template('survey.html')

    @app.route('/submit', methods=['POST'])
    def submit():
        response = Response(
            fullname=request.form.get('fullname'),
            email=request.form.get('email'),
            phone=request.form.get('phone'),
            submitted_at=datetime.utcnow()
        )
        db.session.add(response)
        db.session.commit()
        return redirect(url_for('success'))

    @app.route('/success')
    def success():
        return render_template('success.html')

    return app


class Response(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(120))
    email = db.Column(db.String(120))
    phone = db.Column(db.String(50))
    submitted_at = db.Column(db.DateTime)


if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True)
