import os

from fastapi import FastAPI
from loguru import logger
from opentelemetry import metrics
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource

from app.core.config import SERVICE_NAME


def setup_telemetry(app: FastAPI) -> None:
    """Export HTTP server metrics over OTLP.

    Configured entirely by the standard OTEL_* environment variables
    (OTEL_EXPORTER_OTLP_ENDPOINT, OTEL_SERVICE_NAME, OTEL_RESOURCE_ATTRIBUTES).
    Does nothing when no endpoint is set, so local runs and tests need no collector.
    """
    if not os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT"):
        logger.info("OTEL_EXPORTER_OTLP_ENDPOINT not set; telemetry disabled")
        return

    # An explicit attribute passed to Resource.create() overrides OTEL_SERVICE_NAME,
    # so only pass SERVICE_NAME as a fallback when the env var is not set.
    attributes = {} if os.getenv("OTEL_SERVICE_NAME") else {"service.name": SERVICE_NAME}
    resource = Resource.create(attributes)
    reader = PeriodicExportingMetricReader(OTLPMetricExporter())
    provider = MeterProvider(resource=resource, metric_readers=[reader])
    metrics.set_meter_provider(provider)

    # Emits the http.server.request.duration histogram (count, sum, buckets),
    # labeled by method, route template and status code.
    FastAPIInstrumentor.instrument_app(app, meter_provider=provider)
    logger.info("OpenTelemetry metrics enabled")
