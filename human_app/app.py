import os
import time
from flask import Flask, render_template, request, jsonify
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource

app = Flask(__name__)

# OpenTelemetry configuration
resource = Resource.create({"service.name": "human_app"})
provider = TracerProvider(resource=resource)
otlp_endpoint = os.getenv("OTLP_ENDPOINT", "http://localhost:4318/v1/traces")
processor = BatchSpanProcessor(OTLPSpanExporter(endpoint=otlp_endpoint))
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)

tracer = trace.get_tracer(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/otel', methods=['POST'])
def receive_telemetry():
    data = request.json
    telemetry_type = data.get('type')
    payload = data.get('payload')
    user_id = data.get('userId')
    
    with tracer.start_as_current_span(telemetry_type) as span:
        span.set_attribute("user.id", user_id)
        span.set_attribute("behavior.type", telemetry_type)
        
        if telemetry_type == "human.keystroke":
            span.set_attribute("keystroke.count", len(payload.get('data', [])))
        elif telemetry_type == "human.mouse":
            span.set_attribute("mouse.x", payload.get('x', 0))
            span.set_attribute("mouse.y", payload.get('y', 0))
            
    return jsonify({"status": "received"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
