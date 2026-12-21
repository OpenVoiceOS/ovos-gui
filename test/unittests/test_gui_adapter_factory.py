"""Regression tests for ovos-gui#145.

ovos-gui 1.6.0a1 imports ``OVOSGUIAdapterFactory`` from
``ovos-plugin-manager`` at module level, but no published opm release
carried that symbol, so alpha installs failed with an ImportError.
These tests exercise the factory on the *installed* opm, so an opm floor
that does not carry it fails here instead of on a user device.
"""
import unittest
from unittest import mock


class TestInstalledOPMCarriesGUIAdapterFactory(unittest.TestCase):
    """The installed ovos-plugin-manager must provide the GUI adapter loader."""

    def test_factory_imports_from_installed_opm(self):
        from ovos_plugin_manager.gui import OVOSGUIAdapterFactory
        self.assertTrue(callable(OVOSGUIAdapterFactory.create_all))

    def test_service_module_imports(self):
        """ovos_gui.service imports the factory at module level (#145)."""
        import ovos_gui.service  # noqa: F401

    def test_create_all_with_no_adapters_returns_empty_list(self):
        """A headless device (no opm.gui_adapter entry points) gets []."""
        from ovos_plugin_manager.gui import OVOSGUIAdapterFactory
        with mock.patch("ovos_plugin_manager.gui.find_gui_adapter_plugins",
                        return_value={}):
            adapters = OVOSGUIAdapterFactory.create_all(
                bus=mock.MagicMock(), config={})
        self.assertEqual(adapters, [])

    def test_create_all_skips_a_broken_adapter(self):
        """One failing adapter is skipped and the next adapter still loads."""
        from ovos_plugin_manager.gui import OVOSGUIAdapterFactory

        bus = mock.MagicMock()
        config = {"good": {"setting": 42}}
        good_class = mock.MagicMock()
        good_instance = good_class.return_value

        def load_adapter(name):
            if name == "broken":
                raise RuntimeError("boom")
            return good_class

        with mock.patch("ovos_plugin_manager.gui.find_gui_adapter_plugins",
                        return_value={"broken": mock.MagicMock(),
                                      "good": mock.MagicMock()}), \
                mock.patch("ovos_plugin_manager.gui.load_gui_adapter_plugin",
                           side_effect=load_adapter) as load:
            adapters = OVOSGUIAdapterFactory.create_all(bus=bus, config=config)

        self.assertEqual(adapters, [good_instance])
        good_class.assert_called_once_with(config["good"], bus=bus)
        self.assertEqual(load.call_args_list,
                         [mock.call("broken"), mock.call("good")])


if __name__ == "__main__":
    unittest.main()
