from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
import os
from werkzeug.utils import secure_filename
from datetime import datetime


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///flaskweb.db'
db = SQLAlchemy(app)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    text = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(300), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'))
    author = db.Column(db.String(100))
    text = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    post = db.relationship('Post', backref='comments')

with app.app_context():
    db.create_all()


UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


@app.route("/")
def home():
    posts = Post.query.order_by(Post.id.desc()).limit(3).all()
    return render_template("home.html", posts=posts)



@app.route("/posts")
def posts():
    posts = Post.query.all()
    return render_template("posts.html", posts=posts)

@app.route("/posts/<int:id>", methods=["GET", "POST"])
def post_detail(id):
    post = Post.query.get_or_404(id)

    if request.method == "POST":
        author = request.form["author"]
        text = request.form["text"]

        comment = Comment(
            post_id=post.id,
            author=author,
            text=text
        )
        db.session.add(comment)
        db.session.commit()

        return redirect(request.url)

    return render_template("post_detail.html", post=post)



@app.route('/create', methods=['GET', 'POST'])
def create():
    if request.method == "POST":
        title = request.form['title']
        text = request.form['text']

        image_file = request.files.get('image')

        filename = None


        if image_file and image_file.filename != "":
            filename = secure_filename(image_file.filename)
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image_file.save(image_path)


        post = Post(title=title, text=text, image=filename)

        db.session.add(post)
        db.session.commit()

        return redirect('/posts')

    return render_template("create.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route('/media')
def media():
    return render_template('media.html')


if __name__ == '__main__':
    app.run(debug=True)