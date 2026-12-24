from ovos_utils import wait_for_exit_signal
from ovos_utils.log import LOG, init_service_logger

from ovos_gui.service import GUIService


def on_ready():
    LOG.info("GUI service started")


def on_stopping():
    LOG.info('GUI service is shutting down')


def on_error(e='Unknown'):
    LOG.error(f'GUI service failed: {repr(e)}')


def main(ready_hook=on_ready, error_hook=on_error, stopping_hook=on_stopping):
    init_service_logger("gui")
    LOG.debug("Starting the GUI service")
    try:
        service = GUIService()
        service.run()
        ready_hook()
        wait_for_exit_signal()
        service.stop()
        stopping_hook()
    except Exception as e:
        error_hook(e)


if __name__ == "__main__":
    main()
