import concurrent.futures
from app.core.logging import logger

# In-process asynchronous thread pool executor for local standalone execution without Redis
executor = concurrent.futures.ThreadPoolExecutor(max_workers=4)


def dispatch_background_job(fn, *args, **kwargs):
    """
    Dispatch a long-running repair job in background.
    """
    try:
        executor.submit(fn, *args, **kwargs)
        logger.info(f"Background repair job dispatched to thread executor.")
    except Exception as e:
        logger.error(f"Failed to submit background task: {e}")
