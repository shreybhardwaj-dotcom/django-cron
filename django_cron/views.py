from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.utils.timezone import now

from django_cron import get_class
from django_cron.models import CronJobLog


def _staff_check(request):
    staff_only = getattr(settings, 'DJANGO_CRON_UI_STAFF_ONLY', True)
    return not staff_only or request.user.is_staff


class StaffRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not _staff_check(request):
            return redirect(settings.LOGIN_URL)
        return super().dispatch(request, *args, **kwargs)


def humanize_duration(seconds):
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        return f"{seconds / 60:.1f}m"
    else:
        return f"{seconds / 3600:.1f}h"


def _build_job_list():
    cron_class_names = getattr(settings, 'CRON_CLASSES', [])
    jobs = []
    for name in cron_class_names:
        try:
            cls = get_class(name)
            code = cls.code
        except Exception:
            continue
        logs = list(CronJobLog.objects.filter(code=code).order_by('-start_time')[:30])
        total = len(logs)
        last_run = logs[0] if logs else None
        if last_run is None:
            status = 'never'
        elif last_run.is_success:
            status = 'success'
        else:
            status = 'failed'
        success_rate = None
        avg_duration = None
        if total:
            success_count = sum(1 for l in logs if l.is_success)
            success_rate = round(success_count / total * 100)
            durations = [(l.end_time - l.start_time).total_seconds() for l in logs]
            avg_duration = humanize_duration(sum(durations) / len(durations))
        jobs.append({
            'code': code,
            'name': cls.__name__,
            'status': status,
            'last_run': last_run,
            'success_rate': success_rate,
            'avg_duration': avg_duration,
        })
    return jobs


class DashboardView(StaffRequiredMixin, View):
    def get(self, request):
        jobs = _build_job_list()
        today_start = now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_logs = CronJobLog.objects.filter(start_time__gte=today_start)
        today_success = today_logs.filter(is_success=True).count()
        today_failed = today_logs.filter(is_success=False).count()
        today_total = today_success + today_failed
        today_rate = round(today_success / today_total * 100) if today_total else None
        return render(request, 'django_cron/dashboard.html', {
            'jobs': jobs,
            'total_jobs': len(jobs),
            'today_success': today_success,
            'today_failed': today_failed,
            'today_rate': today_rate,
        })


class JobsPartialView(StaffRequiredMixin, View):
    def get(self, request):
        return render(request, 'django_cron/_jobs_grid.html', {'jobs': _build_job_list()})


class JobDetailView(StaffRequiredMixin, View):
    def get(self, request, code):
        logs = list(CronJobLog.objects.filter(code=code).order_by('-start_time')[:50])
        total = len(logs)
        success_count = sum(1 for l in logs if l.is_success)
        fail_count = total - success_count
        success_rate = round(success_count / total * 100) if total else None
        runs = [
            {'log': l, 'duration': humanize_duration((l.end_time - l.start_time).total_seconds())}
            for l in logs
        ]
        return render(request, 'django_cron/job_detail.html', {
            'code': code,
            'runs': runs,
            'total': total,
            'success_count': success_count,
            'fail_count': fail_count,
            'success_rate': success_rate,
        })


class RunDetailView(StaffRequiredMixin, View):
    def get(self, request, pk):
        log = get_object_or_404(CronJobLog, pk=pk)
        duration = humanize_duration((log.end_time - log.start_time).total_seconds())
        return render(request, 'django_cron/run_detail.html', {'log': log, 'duration': duration})
