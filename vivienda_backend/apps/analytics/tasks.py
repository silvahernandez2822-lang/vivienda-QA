import logging

from celery import shared_task

logger = logging.getLogger("lead_intelligence")


@shared_task(name="apps.analytics.tasks.refresh_analytics_snapshots")
def refresh_analytics_snapshots():
    """Placeholder for materialized-view refreshes (spec section 18). The
    MVP computes analytics on demand, so this task just logs a heartbeat;
    swap for `REFRESH MATERIALIZED VIEW ...` once those views exist."""
    logger.info("analytics.refresh_snapshots.tick")
    return {"status": "ok"}
