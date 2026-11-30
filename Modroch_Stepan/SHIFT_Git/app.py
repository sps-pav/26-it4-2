
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "<h1>SHIFT – Flask hihihi</h1>"

if __name__ == "__main__":
    app.run(debug=True)
