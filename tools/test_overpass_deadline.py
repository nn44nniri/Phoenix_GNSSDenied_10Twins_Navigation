"""Real timer checks, without contacting an OSM server or fabricating map data."""
from pathlib import Path
import signal
import sys
import time
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'boulder_multilayer_map_builder_v20260814_1215'))
from overpass_deadline import endpoint_deadline, EndpointDeadline


class DeadlineTests(unittest.TestCase):
    def test_cancels_a_library_that_retries_all_ordinary_exceptions(self):
        before=signal.getsignal(signal.SIGALRM);start=time.monotonic()
        with self.assertRaises(EndpointDeadline):
            with endpoint_deadline(.03):
                while True:
                    try:time.sleep(.2)
                    except Exception:continue
        self.assertLess(time.monotonic()-start,1.)
        self.assertEqual(signal.getsignal(signal.SIGALRM),before)
        self.assertEqual(signal.getitimer(signal.ITIMER_REAL)[0],0.)

    def test_success_and_failure_both_restore_process_signal_state(self):
        before=signal.getsignal(signal.SIGALRM)
        with endpoint_deadline(1.):pass
        with self.assertRaisesRegex(ValueError,'controlled'):
            with endpoint_deadline(1.):raise ValueError('controlled')
        self.assertEqual(signal.getsignal(signal.SIGALRM),before)
        self.assertEqual(signal.getitimer(signal.ITIMER_REAL)[0],0.)

    def test_does_not_replace_an_existing_process_timer(self):
        signal.setitimer(signal.ITIMER_REAL,10.)
        try:
            with self.assertRaisesRegex(RuntimeError,'already active'):
                with endpoint_deadline(.01):pass
            self.assertGreater(signal.getitimer(signal.ITIMER_REAL)[0],9.)
        finally:signal.setitimer(signal.ITIMER_REAL,0)


if __name__=='__main__':unittest.main()
