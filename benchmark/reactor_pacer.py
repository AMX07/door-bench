"""Coordinate generation starts across benchmark processes on one machine."""
import fcntl
import time
from providers import Reactor, ROOT


def install():
    if getattr(Reactor, '_paced', False):
        return
    api = Reactor.api

    def paced(self, path, data=None):
        if path == '/generations' and data is not None:
            with (ROOT/'runs/reactor-start.lock').open('a+') as clock:
                fcntl.flock(clock, fcntl.LOCK_EX)
                clock.seek(0)
                last = float(clock.read() or 0)
                time.sleep(max(0, min(6.5, last + 6.5 - time.time())))
                clock.truncate(0)
                clock.write(str(time.time()))
                clock.flush()
        return api(self, path, data)

    Reactor.api = paced
    Reactor._paced = True
