import os

from django.conf import settings
from django.core.files import locks

from django_cron.backends.lock.base import DjangoCronJobLock


class FileLock(DjangoCronJobLock):
    """
    Quite a simple lock backend that uses kernel based locking
    """
    __lock_fd = None

    def lock(self):
        lock_name = self.get_lock_name()
        try:
            self.__lock_fd = open(lock_name, 'w+b', 1)
            # Django >= 3.2 returns False (instead of raising IOError) when the
            # lock is already held. Treat that as "locked" so the job is skipped.
            if locks.lock(self.__lock_fd, locks.LOCK_EX | locks.LOCK_NB) is False:
                self.__lock_fd.close()
                self.__lock_fd = None
                return False
        except IOError:
            return False
        return True

    def release(self):
        locks.unlock(self.__lock_fd)
        self.__lock_fd.close()

    def get_lock_name(self):
        default_path = '/tmp'
        path = getattr(settings, 'DJANGO_CRON_LOCKFILE_PATH', default_path)
        if not os.path.isdir(path):
            # let it die if failed, can't run further anyway
            os.makedirs(path, exist_ok=True)

        filename = self.job_code + '.lock'
        return os.path.join(path, filename)
