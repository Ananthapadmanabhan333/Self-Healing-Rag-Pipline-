import time
from typing import Dict, Any, Optional
from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry
from app.core.config import settings
from app.core.logging import logger

# System Collector Registry
registry = CollectorRegistry()

# Prometheus Metrics Definitions
HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total count of incoming API HTTP requests received.",
    ["method", "endpoint", "status"],
    registry=registry
)

PIPELINE_LATENCY_SECONDS = Histogram(
    "rag_pipeline_latency_seconds",
    "Time elapsed in seconds for full query agent execution cycles.",
    buckets=(1.0, 2.5, 5.0, 7.5, 10.0, 15.0, 20.0, 30.0, 60.0),
    registry=registry
)

TOKEN_USAGE_TOTAL = Counter(
    "rag_token_usage_total",
    "Cumulative LLM prompt and completion token counts.",
    ["type", "model"],  # type: 'prompt' or 'completion'
    registry=registry
)

PIPELINE_COST_USD = Counter(
    "rag_pipeline_cost_usd",
    "Accumulated dollar cost of LLM model API interactions.",
    registry=registry
)

PIPELINE_RETRIES_TOTAL = Counter(
    "rag_pipeline_retries_total",
    "Cumulative frequency of self-healing query reformulations and retries.",
    ["cause"],
    registry=registry
)

PIPELINE_EVALUATION_SCORE = Histogram(
    "rag_pipeline_evaluation_score",
    "Self-evaluation quality bounds assigned by Critic Agent.",
    ["metric"],  # metric: 'hallucination', 'groundedness', 'confidence', 'alignment'
    buckets=(0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0),
    registry=registry
)

PIPELINE_FAILURE_RATE = Counter(
    "rag_pipeline_failures_total",
    "Cumulative frequency of processing errors or hard pipeline self-healing failures.",
    ["cause"],  # cause: 'hallucination_refusal', 'timeout', 'api_error'
    registry=registry
)


class TelemetryService:
    def __init__(self):
        self.tracer = None
        self.setup_opentelemetry()
        
    def setup_opentelemetry(self):
        """
        Initializes OpenTelemetry trace pipeline exporting to the enterprise collector agent.
        """
        try:
            from opentelemetry import trace
            from opentelemetry.sdk.trace import TracerProvider
            from opentelemetry.sdk.trace.export import SimpleSpanProcessor
            from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
            
            provider = TracerProvider()
            processor = SimpleSpanProcessor(OTLPSpanExporter(endpoint=settings.OTEL_EXPORTER_OTLP_ENDPOINT))
            provider.add_span_processor(processor)
            trace.set_tracer_provider(provider)
            self.tracer = trace.get_tracer(settings.OTEL_SERVICE_NAME)
            logger.info("OpenTelemetry distributed tracing configured successfully.")
        except Exception as e:
            # Silence warning if OTEL packages aren't fully resolved or standard local setup
            logger.warning("OpenTelemetry distributed tracing skipped (standard run fallback mode).")
            self.tracer = None

    def start_span(self, name: str):
        """
        Wraps transaction spans for trace dashboard rendering.
        """
        if self.tracer:
            return self.tracer.start_as_current_span(name)
        return None

    @staticmethod
    def record_query_metrics(
        latency_ms: float,
        prompt_tokens: int,
        completion_tokens: int,
        cost: float,
        retry_count: int,
        confidence: float,
        hallucination: float,
        groundedness: float,
        alignment: float,
        is_success: bool
    ):
        """
        Pushes measured request stats into the local Prometheus registries.
        """
        try:
            PIPELINE_LATENCY_SECONDS.observe(latency_ms / 1000.0)
            TOKEN_USAGE_TOTAL.labels(type="prompt", model=settings.PRIMARY_LLM_MODEL).inc(prompt_tokens)
            TOKEN_USAGE_TOTAL.labels(type="completion", model=settings.PRIMARY_LLM_MODEL).inc(completion_tokens)
            PIPELINE_COST_USD.inc(cost)
            
            if retry_count > 0:
                PIPELINE_RETRIES_TOTAL.labels(cause="low_confidence").inc(retry_count)
                
            PIPELINE_EVALUATION_SCORE.labels(metric="confidence").observe(confidence)
            PIPELINE_EVALUATION_SCORE.labels(metric="hallucination").observe(hallucination)
            PIPELINE_EVALUATION_SCORE.labels(metric="groundedness").observe(groundedness)
            PIPELINE_EVALUATION_SCORE.labels(metric="alignment").observe(alignment)
            
            if not is_success:
                PIPELINE_FAILURE_RATE.labels(cause="insufficient_evidence").inc()
        except Exception as e:
            logger.error("Failed recording metrics to telemetry registry.", exc_info=True)


# Global Telemetry Singleton
telemetry_service = TelemetryService()
