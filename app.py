from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class Response(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(50), nullable=False)
    participated_before = db.Column(db.String(20))
    learner_type = db.Column(db.String(50))
    interest_course = db.Column(db.String(120))
    program = db.Column(db.String(120))
    it_course = db.Column(db.String(120))
    scholarship_course = db.Column(db.String(120))
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)


def create_app(testing=False):
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'change-this-secret'
    app.config['TESTING'] = testing
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:' if testing else 'sqlite:///survey.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.route('/')
    def home():
        return render_template('survey.html')

    @app.route('/submit', methods=['POST'])
    def submit():
        response = Response(
            fullname=request.form.get('fullname'),
            email=request.form.get('email'),
            phone=request.form.get('phone'),
            participated_before=request.form.get('participated_before'),
            learner_type=request.form.get('learner_type'),
            interest_course=request.form.get('interest_course'),
            program=request.form.get('program'),
            it_course=request.form.get('it_course'),
            scholarship_course=request.form.get('scholarship_course')
        )
        db.session.add(response)
        db.session.commit()
        return redirect(url_for('success'))

    @app.route('/success')
    def success():
        return 'Survey submitted successfully'

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
