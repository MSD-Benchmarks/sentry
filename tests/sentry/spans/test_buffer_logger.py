from __future__ import annotations

from unittest import mock
from unittest.mock import call

from sentry.spans.buffer_logger import emit_observability_metrics


class TestEmitObservabilityMetrics:
    def data(self):
        return {
            "latency_metrics": [
                [
                    [b"redirect_step_latency_ms", 1],
                    [b"sunionstore_args_step_latency_ms", 1],
                    [b"sunionstore_step_latency_ms", 2],
                    [b"arg_cleanup_step_latency_ms", 3],
                    [b"spop_step_latency_ms", 5],
                    [b"ingested_count_step_latency_ms", 8],
                    [b"total_step_latency_ms", 13],
                ],
                [
                    [b"redirect_step_latency_ms", 1],
                    [b"sunionstore_args_step_latency_ms", 1],
                    [b"ingested_count_step_latency_ms", 2],
                    [b"total_step_latency_ms", 3],
                ],
            ],
            "gauge_metrics": [
                [
                    [b"redirect_table_size", 1123],
                    [b"redirect_depth", 5],
                    [b"parent_span_set_before_size", 813],
                    [b"parent_span_set_after_size", 2134],
                    [b"spopcalls", 55],
                ],
                [
                    [b"redirect_table_size", 1123],
                    [b"redirect_depth", 5],
                    [b"parent_span_set_before_size", 813],
                    [b"parent_span_set_after_size", 2134],
                    [b"spopcalls", 55],
                ],
            ],
            "longest_evalsha_data": (
                13,
                [
                    [b"redirect_step_latency_ms", 1],
                    [b"sunionstore_args_step_latency_ms", 1],
                    [b"sunionstore_step_latency_ms", 2],
                    [b"arg_cleanup_step_latency_ms", 3],
                    [b"spop_step_latency_ms", 5],
                    [b"ingested_count_step_latency_ms", 8],
                    [b"total_step_latency_ms", 13],
                ],
                [
                    [b"redirect_table_size", 1123],
                    [b"redirect_depth", 5],
                    [b"parent_span_set_before_size", 813],
                    [b"parent_span_set_after_size", 2134],
                    [b"spopcalls", 55],
                ],
            ),
        }

    @mock.patch("sentry.spans.buffer_logger.metrics.timing")
    @mock.patch("sentry.spans.buffer_logger.metrics.gauge")
    @mock.patch("sentry.spans.buffer_logger.metrics.incr")
    def test_emit_observability_metrics(self, mock_incr, mock_gauge, mock_timing):
        emit_observability_metrics(
            latency_metrics=self.data()["latency_metrics"],
            gauge_metrics=self.data()["gauge_metrics"],
            longest_evalsha_data=self.data()["longest_evalsha_data"],
        )

        LE = "spans.buffer.process_spans.longest_evalsha.step_latency_ms"

        def t(stage):
            return {"stage": stage}

        mock_timing.assert_has_calls(
            [
                # Aggregated latency metrics (avg, min, max for each stage)
                call(
                    "spans.buffer.process_spans.avg_step_latency_ms",
                    1.0,
                    tags=t("redirect_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.min_step_latency_ms",
                    1,
                    tags=t("redirect_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.max_step_latency_ms",
                    1,
                    tags=t("redirect_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.avg_step_latency_ms",
                    1.0,
                    tags=t("sunionstore_args_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.min_step_latency_ms",
                    1,
                    tags=t("sunionstore_args_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.max_step_latency_ms",
                    1,
                    tags=t("sunionstore_args_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.avg_step_latency_ms",
                    2.0,
                    tags=t("sunionstore_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.min_step_latency_ms",
                    2,
                    tags=t("sunionstore_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.max_step_latency_ms",
                    2,
                    tags=t("sunionstore_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.avg_step_latency_ms",
                    3.0,
                    tags=t("arg_cleanup_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.min_step_latency_ms",
                    3,
                    tags=t("arg_cleanup_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.max_step_latency_ms",
                    3,
                    tags=t("arg_cleanup_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.avg_step_latency_ms",
                    5.0,
                    tags=t("spop_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.min_step_latency_ms",
                    5,
                    tags=t("spop_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.max_step_latency_ms",
                    5,
                    tags=t("spop_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.avg_step_latency_ms",
                    5.0,
                    tags=t("ingested_count_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.min_step_latency_ms",
                    2,
                    tags=t("ingested_count_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.max_step_latency_ms",
                    8,
                    tags=t("ingested_count_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.avg_step_latency_ms",
                    8.0,
                    tags=t("total_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.min_step_latency_ms",
                    3,
                    tags=t("total_step_latency_ms"),
                ),
                call(
                    "spans.buffer.process_spans.max_step_latency_ms",
                    13,
                    tags=t("total_step_latency_ms"),
                ),
                # Longest evalsha metrics
                call(LE, 1, tags=t("redirect_step_latency_ms")),
                call(LE, 1, tags=t("sunionstore_args_step_latency_ms")),
                call(LE, 2, tags=t("sunionstore_step_latency_ms")),
                call(LE, 3, tags=t("arg_cleanup_step_latency_ms")),
                call(LE, 5, tags=t("spop_step_latency_ms")),
                call(LE, 8, tags=t("ingested_count_step_latency_ms")),
                call(LE, 13, tags=t("total_step_latency_ms")),
            ]
        )

        LG = "spans.buffer.process_spans.longest_evalsha.gauge_metric"

        mock_gauge.assert_has_calls(
            [
                # Aggregated gauge metrics (avg, min, max for each stage)
                call("spans.buffer.avg_gauge_metric", 1123.0, tags=t("redirect_table_size")),
                call("spans.buffer.min_gauge_metric", 1123.0, tags=t("redirect_table_size")),
                call("spans.buffer.max_gauge_metric", 1123.0, tags=t("redirect_table_size")),
                call("spans.buffer.avg_gauge_metric", 5.0, tags=t("redirect_depth")),
                call("spans.buffer.min_gauge_metric", 5.0, tags=t("redirect_depth")),
                call("spans.buffer.max_gauge_metric", 5.0, tags=t("redirect_depth")),
                call("spans.buffer.avg_gauge_metric", 813.0, tags=t("parent_span_set_before_size")),
                call("spans.buffer.min_gauge_metric", 813.0, tags=t("parent_span_set_before_size")),
                call("spans.buffer.max_gauge_metric", 813.0, tags=t("parent_span_set_before_size")),
                call("spans.buffer.avg_gauge_metric", 2134.0, tags=t("parent_span_set_after_size")),
                call("spans.buffer.min_gauge_metric", 2134.0, tags=t("parent_span_set_after_size")),
                call("spans.buffer.max_gauge_metric", 2134.0, tags=t("parent_span_set_after_size")),
                call("spans.buffer.avg_gauge_metric", 55.0, tags=t("spopcalls")),
                call("spans.buffer.min_gauge_metric", 55.0, tags=t("spopcalls")),
                call("spans.buffer.max_gauge_metric", 55.0, tags=t("spopcalls")),
                # Longest evalsha gauge metrics
                call(LG, 1123.0, tags=t("redirect_table_size")),
                call(LG, 5.0, tags=t("redirect_depth")),
                call(LG, 813.0, tags=t("parent_span_set_before_size")),
                call(LG, 2134.0, tags=t("parent_span_set_after_size")),
                call(LG, 55.0, tags=t("spopcalls")),
            ]
        )

        # Size Bucket metrics (temporary)
        mock_incr.assert_has_calls(
            [
                call(
                    "spans.buffer.parent_span_set_after_size_bucket", 2, tags={"size": "2000-5000"}
                ),
            ]
        )

    @mock.patch("sentry.spans.buffer_logger.metrics.incr")
    def test_emit_observability_metrics_oversized_count_metric(self, mock_incr):
        emit_observability_metrics(
            latency_metrics=[[]],
            gauge_metrics=[
                [
                    (b"parent_span_set_already_oversized", 1.0),
                    (b"redirect_depth", 1.0),
                ],
            ],
            longest_evalsha_data=(0, [], []),
        )

        mock_incr.assert_called_once_with(
            "spans.buffer.process_spans.parent_span_set_already_oversized.count",
            amount=1,
        )
