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

    # Resource.create() reads OTEL_SERVICE_NAME and OTEL_RESOURCE_ATTRIBUTES;
    # SERVICE_NAME is only the fallback.
    resource = Resource.create({"service.name": SERVICE_NAME})
    reader = PeriodicExportingMetricReader(OTLPMetricExporter())
    provider = MeterProvider(resource=resource, metric_readers=[reader])
    metrics.set_meter_provider(provider)

    # Emits the http.server.request.duration histogram (count, sum, buckets),
    # labeled by method, route template and status code.
    FastAPIInstrumentor.instrument_app(app, meter_provider=provider)
    logger.info("OpenTelemetry metrics enabled")
