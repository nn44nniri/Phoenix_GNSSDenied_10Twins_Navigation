"""Controlled health-source tests; no simulated result is a flight certificate."""
import threading,time
import pytest
from tddt_tdoc.native_health import NativeHealthObserver


def test_slow_process_scan_does_not_block_control_read():
    entered=threading.Event();release=threading.Event()
    def poll():entered.set();release.wait(2);return {'ok':False,'reason':'controlled_failure'}
    observer=NativeHealthObserver(poll,{'ok':True},period_s=.01)
    try:
        assert entered.wait(1)
        start=time.monotonic();value,age=observer.read()
        assert value['ok'] is True and time.monotonic()-start<.03
        release.set()
        for _ in range(100):
            if observer.calls:break
            time.sleep(.005)
        assert observer.read()[0]['ok'] is False
    finally:release.set();assert observer.close()['joined']


def test_stale_health_is_rejected_instead_of_reusing_an_old_success():
    observer=NativeHealthObserver(lambda:{'ok':True},{'ok':True},period_s=5)
    try:
        observer.latest=(time.monotonic()-2,{'ok':True},None)
        with pytest.raises(RuntimeError,match='stale'):observer.read()
    finally:assert observer.close()['joined']


def test_poll_error_is_propagated_without_fabricating_ready_state():
    def poll():raise ValueError('controlled_health_error')
    observer=NativeHealthObserver(poll,{'ok':True},period_s=.01)
    try:
        for _ in range(100):
            if observer.calls:break
            time.sleep(.005)
        with pytest.raises(RuntimeError,match='controlled_health_error'):observer.read()
    finally:assert observer.close()['joined']


def test_slow_scan_uses_start_to_start_cadence_not_work_plus_period():
    starts=[]
    def poll():
        starts.append(time.monotonic());time.sleep(.08)
        return {'ok':True}
    observer=NativeHealthObserver(poll,{'ok':True},period_s=.05)
    try:
        for _ in range(200):
            if observer.calls>=5:break
            time.sleep(.005)
        assert observer.calls>=5
        gaps=[b-a for a,b in zip(starts,starts[1:])]
        assert sum(gaps)/len(gaps)<.115
        assert observer.read()[1]<observer.maximum_age_s
    finally:assert observer.close()['joined']
