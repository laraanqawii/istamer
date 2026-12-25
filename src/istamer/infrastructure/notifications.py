"""Persistent, idempotent SQLite in-app notifications."""
from datetime import datetime, timezone
import json

from .repositories import all_rows

UTC = timezone.utc


def as_utc(value=None):
    value = value or datetime.now(UTC)
    if value.tzinfo is None:
        raise ValueError('Notification timestamps must be timezone-aware.')
    return value.astimezone(UTC)


def utc_text(value=None):
    return as_utc(value).isoformat(timespec='seconds').replace('+00:00', 'Z')


class NotificationService:
    def __init__(self, db):
        self.db = db
        self.fail_next_persist = False  # deterministic failure hook used by tests

    def persist_in_transaction(self, c, notification_id, recipient, kind, title, body,
                               payload=None, *, now=None):
        if self.fail_next_persist:
            self.fail_next_persist = False
            raise RuntimeError('Injected transient notification persistence failure')
        value = {
            'id': notification_id,
            'recipient': recipient,
            'kind': kind,
            'title': title,
            'body': body,
            'payload': payload or {},
            'created_at_utc': utc_text(now),
            'read_at_utc': None,
            'state': 'UNREAD',
        }
        c.execute('INSERT OR IGNORE INTO notifications(id,data) VALUES (?,?)',
                  (notification_id, json.dumps(value)))
        row = c.execute('SELECT data FROM notifications WHERE id=?', (notification_id,)).fetchone()
        return json.loads(row[0])

    def create(self, recipient, kind, title, body, *, key, payload=None, now=None):
        with self.db.transaction() as c:
            return self.persist_in_transaction(c, key, recipient, kind, title, body,
                                               payload, now=now)

    @staticmethod
    def for_recipient_in_transaction(c, recipient):
        rows = [row for row in all_rows(c, 'notifications').values()
                if row.get('recipient') == recipient]
        return sorted(rows, key=lambda row: row.get('created_at_utc', ''), reverse=True)

    def for_recipient(self, recipient):
        with self.db.transaction() as c:
            return self.for_recipient_in_transaction(c, recipient)

    def mark_read(self, recipient, notification_id, *, now=None):
        with self.db.transaction() as c:
            rows = all_rows(c, 'notifications')
            row = rows.get(notification_id)
            if not row or row.get('recipient') != recipient:
                raise PermissionError('Notification is not available to this account.')
            if row.get('state') != 'READ':
                row['state'] = 'READ'
                row['read_at_utc'] = utc_text(now)
                from .repositories import put
                put(c, 'notifications', notification_id, row)
            return row

    @staticmethod
    def execution_notification(event, change, recipient):
        assigned = recipient == change['employee_id']
        return {
            'task_id': change['task_id'],
            'assigned': assigned,
            'arrangement': change['after']['arrangement'] if assigned else None,
            'start': change['after']['start'] if assigned else None,
            'end': change['after']['end'] if assigned else None,
            'minute': event['minute'],
        }

    def process_pending_execution_notifications(self, *, now=None):
        """Persist notices from committed audit events; retries are idempotent."""
        with self.db.transaction() as c:
            pending = [(key, event) for key, event in all_rows(c, 'audit').items()
                       if event.get('event') == 'EXECUTED'
                       and event.get('notifications_state') in ('PENDING', 'RETRY')]
            admins = [key for key, account in all_rows(c, 'accounts').items()
                      if account.get('role') == 'ADMIN']

        completed = 0
        for event_id, event in pending:
            failed_type = None
            for change in event.get('changes', []):
                for recipient in sorted({change['previous_employee'], change['employee_id']}):
                    try:
                        with self.db.transaction() as c:
                            current = all_rows(c, 'audit').get(event_id)
                            if not current or current.get('notifications_state') not in ('PENDING', 'RETRY'):
                                continue
                            payload = self.execution_notification(current, change, recipient)
                            description = 'your assignment ended'
                            if payload['assigned']:
                                after = change['after']
                                def time_label(minutes):
                                    return f'{minutes//60:02}:{minutes%60:02}'
                                description = (f"assigned to you for {after['arrangement'].lower()} work "
                                               f"from {time_label(after['start'])} to {time_label(after['end'])}, "
                                               f"due {time_label(after['deadline'])}")
                            self.persist_in_transaction(
                                c,
                                f"execution:{current['plan_id']}:{current['version']}:{change['task_id']}:{recipient}",
                                recipient, 'TASK_CHANGE', 'Approved task change',
                                f"An approved change to task {change['task_id']} has been applied. Change: {description}.",
                                payload, now=now)
                    except Exception as exc:
                        # A recipient-level failure must not block other notices
                        # from the same committed execution or later executions.
                        failed_type = type(exc).__name__

            try:
                did_complete = False
                with self.db.transaction() as c:
                    current = all_rows(c, 'audit').get(event_id)
                    if not current or current.get('notifications_state') not in ('PENDING', 'RETRY'):
                        continue
                    expected = [
                        f"execution:{current['plan_id']}:{current['version']}:{change['task_id']}:{recipient}"
                        for change in current.get('changes', [])
                        for recipient in sorted({change['previous_employee'], change['employee_id']})
                    ]
                    persisted = all_rows(c, 'notifications')
                    missing = [key for key in expected if key not in persisted]
                    if missing:
                        current['notifications_state'] = 'RETRY'
                        current['notification_error'] = failed_type or 'NotificationPersistenceError'
                        for admin in admins:
                            self.persist_in_transaction(
                                c,
                                f"execution-failure:{current['plan_id']}:{current['version']}:{admin}",
                                admin, 'DELIVERY_FAILURE', 'Notification processing delayed',
                                f"Continuity plan {current['plan_id']} was executed successfully, but one or more notifications could not be delivered.",
                                {'plan_id': current['plan_id'], 'version': current['version']}, now=now)
                    else:
                        current['notifications_state'] = 'COMPLETE'
                        current.pop('notification_error', None)
                        did_complete = True
                    from .repositories import put
                    put(c, 'audit', event_id, current)
                if did_complete:
                    completed += 1
            except Exception:
                # Keep this event retryable and continue to other pending events.
                continue
        return completed
