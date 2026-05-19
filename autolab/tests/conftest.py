"""Pytest fixture wiring for platform 3.0.

Existing 2.0 fixtures such as `cser`, `fadb`, `csock`, and `check_adb_env`
can keep their public names during migration. The difference is that their
implementations should be backed by sdk/factory and drivers instead of direct
test-case construction.
"""

import pytest

from autolab.scenario.power.str_flow import DeviceCheckProfile


@pytest.fixture
def device_profile() -> DeviceCheckProfile:
    """Build check switches from config or task env.

    During the first migration phase this can mirror the old
    `device.utils().is_check_*` values. Later it should read from
    `config/device/projector.yaml` or Worker task parameters.
    """

    return DeviceCheckProfile(
        check_network=True,
        check_charging=True,
        check_bluetooth=True,
        check_look=False,
        check_fan=True,
        check_dlp=True,
    )


# The following fixture names intentionally match the 2.0 test code. Move the
# original fixture bodies here first, then gradually replace internals with
# sdk/factory calls.


@pytest.fixture
def cser():
    raise NotImplementedError("迁移旧串口 fixture：由 sdk/factory 创建设备串口对象")


@pytest.fixture
def fadb():
    raise NotImplementedError("迁移旧 ADB fixture：由 sdk/factory 创建设备 ADB 对象")


@pytest.fixture
def csock():
    raise NotImplementedError("迁移旧 Socket fixture：由 sdk/factory 创建设备 Socket 对象")


@pytest.fixture
def check_adb_env(fadb):
    if not getattr(fadb, "wait_for_device", lambda: False)():
        raise RuntimeError("ADB 环境不可用")

