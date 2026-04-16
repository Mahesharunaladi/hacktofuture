import os
from flask import Flask, request, jsonify
from langchain_openai import ChatOpenAI
from langchain.agents import initialize_agent, Tool
from opentelemetry import trace
from opentelemetry.instrumentation.langchain import LangchainInstrumentor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource

app = Flask(__name__)

# OpenTelemetry configuration
resource = Resource.create({"service.name": "ai_agent"})
provider = TracerProvider(resource=resource)
otlp_endpoint = os.getenv("OTLP_ENDPOINT", "http://localhost:4318/v1/traces")
processor = BatchSpanProcessor(OTLPSpanExporter(endpoint=otlp_endpoint))
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)

# Auto-instrument LangChain
LangchainInstrumentor().instrument()

# Dummy tools
def get_weather(location):
    return f"Sunny in {location}"

tools = [
    Tool(
        name="get_weather",
        func=get_weather,
        description="Useful for getting weather for a specific location"
    )
]

agent = initialize_agent(
    tools,
    ChatOpenAI(model="gpt-4o-mini", api_key=os.getenv("OPENAI_API_KEY", "dummy-key")),
    agent="zero-shot-react-description"
)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_prompt = data.get('prompt', '')
    user_id = data.get('userId', 'user-123')
    
    tracer = trace.get_tracer(__name__)
    with tracer.start_as_current_span("agent.chat") as span:
        span.set_attribute("user.id", user_id)
        span.set_attribute("agent.prompt", user_prompt)
        
        try:
            # Note: in a real app, API keys must be valid to run this
            result = agent.run(user_prompt)
            span.set_attribute("agent.response", result)
            return jsonify({"response": result})
        except Exception as e:
            span.set_attribute("error", str(e))
            return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
