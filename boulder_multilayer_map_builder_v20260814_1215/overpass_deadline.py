"""Bound a complete Overpass endpoint attempt, including library retry sleeps."""
from contextlib import contextmanager
import math
import signal
import threading


class EndpointDeadline(BaseException):
    """Cancellation owned by the failover loop, not an HTTP retryable error.

    Requests/OSMnx can catch ordinary exceptions and start another request.
    This deliberately unwinds those retry handlers without changing API limits.
    """


@contextmanager
def endpoint_deadline(seconds):
    seconds=float(seconds)
    if not math.isfinite(seconds) or seconds<=0:
        raise ValueError('Endpoint timeout must be finite and positive')
    if not hasattr(signal,'setitimer') or threading.current_thread() is not threading.main_thread():
        raise RuntimeError('Bounded Overpass downloads require the POSIX main-thread CLI')
    if signal.getitimer(signal.ITIMER_REAL)[0]>0:
        raise RuntimeError('Another process wall timer is already active')
    previous=signal.getsignal(signal.SIGALRM)
    def expired(signum,frame):
        raise EndpointDeadline(f'Overpass endpoint exceeded its complete {seconds:g}s budget, including internal retries')
    signal.signal(signal.SIGALRM,expired)
    signal.setitimer(signal.ITIMER_REAL,seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL,0)
        signal.signal(signal.SIGALRM,previous)
