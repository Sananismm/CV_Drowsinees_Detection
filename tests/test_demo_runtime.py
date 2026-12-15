import time
from app.demo_runtime import DemoRuntime


def test_demo_is_explicit_synthetic_and_stops_without_camera():
    demo = DemoRuntime('drowsy', speed=20)
    demo.start()
    try:
        deadline = time.monotonic() + 8
        result = None
        while result is None and time.monotonic() < deadline:
            result, fault, _ = demo.snapshot()
            time.sleep(.05)
        assert result is not None, fault
        assert result['face']['status'] == 'SIMULATED'
        assert result['decision']['session_id'] == 'simulation-drowsy'
        assert result['eye']['ear'] is None
    finally:
        assert demo.stop()
