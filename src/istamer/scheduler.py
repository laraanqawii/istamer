"""Lightweight, separate-process SQLite scheduler for approved due work."""
from pathlib import Path
import argparse
import logging
import os
import threading

from .application.web_services import WebServices
from .infrastructure.database import Database
from .infrastructure.seed import seed

log = logging.getLogger(__name__)


class BackgroundScheduler:
    def __init__(self, services, interval_seconds=60):
        self.services = services
        self.interval_seconds = interval_seconds

    def run_once(self, now=None):
        return self.services.run_scheduler_cycle(now=now)

    def run_forever(self, stop_event=None):
        stop_event = stop_event or threading.Event()
        while not stop_event.is_set():
            try:
                self.run_once()
            except Exception:
                # The cycle's SQLite transaction rolls back. Keep the process
                # alive so the next tick can retry the same due work.
                log.exception('Istamer scheduler cycle failed; retrying on the next tick')
            stop_event.wait(self.interval_seconds)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--once', action='store_true', help='run one deterministic scheduler cycle and exit')
    parser.add_argument('--database', default=os.environ.get('ISTAMER_DATABASE', 'data/web-demo.sqlite3'))
    args = parser.parse_args(argv)
    db = Database(Path(args.database))
    seed(db)
    services = WebServices(db)
    services.prepare()
    scheduler = BackgroundScheduler(services)
    if args.once:
        scheduler.run_once()
    else:
        scheduler.run_forever()


if __name__ == '__main__':
    main()
