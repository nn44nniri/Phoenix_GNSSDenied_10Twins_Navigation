"""Read-only Native health polling; no process scan inside the command deadline."""
from copy import deepcopy
import threading
import time


class NativeHealthObserver:
    def __init__(self, callback, initial, *, period_s=.5, maximum_age_s=1.):
        self.callback=callback;self.period_s=period_s;self.maximum_age_s=maximum_age_s
        self.latest=(time.monotonic(),deepcopy(initial),None)
        self.stop=threading.Event();self.calls=0;self.maximum_wall_s=0.
        self.thread=threading.Thread(target=self.run,name='Native-health-observer',daemon=True)
        self.thread.start()

    def run(self):
        next_poll=time.monotonic()
        while not self.stop.wait(max(0.,next_poll-time.monotonic())):
            start=time.monotonic()
            try:
                value=self.callback()
                if not isinstance(value,dict):raise TypeError('Native health must be a dictionary')
                self.latest=(time.monotonic(),value,None)
            except Exception as exc:self.latest=(time.monotonic(),None,repr(exc))
            self.maximum_wall_s=max(self.maximum_wall_s,time.monotonic()-start);self.calls+=1
            # Start-to-start cadence: a slow scan must not add a second full wait.
            next_poll=max(next_poll+self.period_s,time.monotonic())

    def read(self):
        stamp,value,error=self.latest
        if error:raise RuntimeError('Native health observer failed: '+error)
        age=time.monotonic()-stamp
        if age>self.maximum_age_s:raise RuntimeError('Native health observer stale')
        return deepcopy(value),age

    def close(self):
        self.stop.set();self.thread.join(timeout=3.)
        return {'calls':self.calls,'maximum_poll_wall_s':self.maximum_wall_s,
                'maximum_consumable_age_s':self.maximum_age_s,'period_s':self.period_s,
                'joined':not self.thread.is_alive(),'scope':'same existing Native health function; no command/estimator authority'}
