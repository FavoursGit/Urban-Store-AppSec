from waitress import serve
from app import app

if __name__ == "__main__":
    print("Urban Store running on http://127.0.0.1:5000")

    serve(
        app,
        host="127.0.0.1",
        port=5000,
        ident=""
    )