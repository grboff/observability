from prometheus_client import start_http_server, Histogram
from flask import Flask
import random, time, threading

app = Flask(__name__)
REQUEST_LATENCY = Histogram('http_request_duration_seconds', 'HTTP Request latency')

@app.route("/")
def hello():
    with REQUEST_LATENCY.time():
        time.sleep(random.uniform(0.05, 0.2))  # обычная задержка
        return "Hello World!"

def spike_loop():
    while True:
        time.sleep(20)  # каждые 20 секунд
        print("Spike triggered")
        with REQUEST_LATENCY.time():
            time.sleep(2)  # spike 2 секунды

if __name__ == "__main__":
    threading.Thread(target=spike_loop, daemon=True).start()
    start_http_server(8000)  # Prometheus scrapes this port
    app.run(host="0.0.0.0", port=8080)
