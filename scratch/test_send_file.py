from flask import Flask, send_file
from io import BytesIO

app = Flask(__name__)

@app.route('/')
def test_send_file():
    buffer = BytesIO(b"Hello World")
    return send_file(
        buffer,
        as_attachment=True,
        download_name="test_download.html",
        mimetype="text/html"
    )

if __name__ == '__main__':
    # run test to see the headers
    with app.test_client() as client:
        res = client.get('/')
        print(res.headers)
