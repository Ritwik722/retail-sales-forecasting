from waitress import serve
from app.app import app


# Check application health
@app.get("/health")
def health():
    return {"status": "ok"}


# Start the server
if __name__ == "__main__":
    serve(app, host="0.0.0.0", port=8080)