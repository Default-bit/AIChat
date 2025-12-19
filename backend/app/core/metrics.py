from prometheus_client import Histogram, Counter, Gauge

# LLM latency histogram (in seconds for Prometheus convention)
llm_latency = Histogram(
    "llm_latency_seconds",
    "Latency of LLM calls in seconds",
    ["model"],
    buckets=[0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0, 60.0]
)

# Time to First Token (TTFT) - important for streaming
llm_ttft = Histogram(
    "llm_ttft_seconds",
    "Time to first token in seconds",
    ["model"],
    buckets=[0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0]
)

# LLM token usage
llm_input_tokens = Counter(
    "llm_input_tokens_total",
    "Total input tokens sent to LLMs",
    ["model"]
)

llm_output_tokens = Counter(
    "llm_output_tokens_total",
    "Total output tokens received from LLMs",
    ["model"]
)

# Cost tracking
llm_cost = Counter(
    "llm_cost_usd_total",
    "Total estimated USD cost of LLM usage",
    ["model"]
)

# Request counters
llm_requests = Counter(
    "llm_requests_total",
    "Total number of LLM requests",
    ["model", "status"]  # status: success, error
)

# Error tracking
llm_errors = Counter(
    "llm_errors_total",
    "Total number of LLM errors",
    ["model", "error_type"]
)

# Tool usage tracking
tool_usage = Counter(
    "tool_usage_total",
    "Total count of tool calls",
    ["tool_name", "status"]  # status: success, error
)

# Intent classification
intent_usage = Counter(
    "intent_classification_total",
    "Total count of intent classifications",
    ["intent"]
)

# Session metrics
active_sessions = Gauge(
    "active_sessions",
    "Number of active chat sessions"
)

chat_messages = Counter(
    "chat_messages_total",
    "Total chat messages",
    ["role"]  # user, assistant
)

# Memory operations
memory_operations = Counter(
    "memory_operations_total",
    "Total memory read/write operations",
    ["operation"]  # read, write
)

# Streaming metrics
streaming_chunks = Counter(
    "streaming_chunks_total",
    "Total streaming chunks sent",
    ["model"]
)


def record_llm_call(model: str, latency_seconds: float, input_tokens: int, 
                    output_tokens: int, cost: float, success: bool = True):
    """Record metrics for an LLM call."""
    status = "success" if success else "error"
    llm_requests.labels(model=model, status=status).inc()
    
    if success:
        llm_latency.labels(model=model).observe(latency_seconds)
        llm_input_tokens.labels(model=model).inc(input_tokens)
        llm_output_tokens.labels(model=model).inc(output_tokens)
        llm_cost.labels(model=model).inc(cost)


def record_llm_error(model: str, error_type: str):
    """Record an LLM error."""
    llm_errors.labels(model=model, error_type=error_type).inc()
    llm_requests.labels(model=model, status="error").inc()


def record_tool_call(tool_name: str, success: bool = True):
    """Record a tool call."""
    status = "success" if success else "error"
    tool_usage.labels(tool_name=tool_name, status=status).inc()


def record_intent(intent: str):
    """Record an intent classification."""
    intent_usage.labels(intent=intent).inc()


def record_ttft(model: str, ttft_seconds: float):
    """Record time to first token."""
    llm_ttft.labels(model=model).observe(ttft_seconds)


def record_streaming_chunk(model: str):
    """Record a streaming chunk."""
    streaming_chunks.labels(model=model).inc()

