import random
from django.contrib.auth.models import User
from django_cron import CronJobBase, Schedule


class EmailUsercountCronJob(CronJobBase):
    """
    Report active user count.
    """
    schedule = Schedule(run_every_mins=0)
    code = 'cron.EmailUsercountCronJob'

    def do(self):
        count = User.objects.count()
        print(f"Active users: {count}")
        return f"Reported {count} users"


class DataCleanupCronJob(CronJobBase):
    """
    Simulate a data cleanup task.
    """
    schedule = Schedule(run_every_mins=0)
    code = 'cron.DataCleanupCronJob'

    def do(self):
        items = random.randint(10, 500)
        print(f"Scanning {items} records...")
        print(f"Deleted {random.randint(0, items // 10)} stale entries")
        return f"Cleanup complete"


class FailingCronJob(CronJobBase):
    """
    Demonstrates a failing job for dashboard testing.
    """
    schedule = Schedule(run_every_mins=0)
    code = 'cron.FailingCronJob'

    def do(self):
        print("Starting risky operation...")
        raise ValueError("Something went wrong during processing")
