"""Host-only simulated hardware; never deploy these modules to the SD card."""
import importlib.util
import sys


def install_busy_stub(module, hardware):
    """Minimal app-test context; real GUI handshake belongs to firmware tests."""
    class Busy:
        def __enter__(self):
            if not hardware.hw_busy_begin():
                raise RuntimeError("Busy unavailable")
            return self

        def __exit__(self, *args):
            hardware.hw_busy_end()
            return False

    module.Busy = Busy


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
