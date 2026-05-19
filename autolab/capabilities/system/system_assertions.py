"""Reusable system health assertions.

The functions here are the 3.0 home for checks that used to live in a broad
`assert_utils.py`. They should call stable SDK/driver APIs instead of reaching
into pytest fixtures or Web modules directly.
"""

import logging
import time
from collections.abc import Callable
from typing import Any


logger = logging.getLogger(__name__)


def log_case_iteration(iteration: int) -> None:
    logger.info("%s 第 %s 轮用例开始执行 %s", "=" * 40, iteration, "=" * 40)


def assert_str_off_and_str_on(adb: Any, serial: Any, socket: Any) -> None:
    """Power off and wake up the device through STR, then verify it is online."""

    _call_first_available(serial, ["enter_str", "str_off", "power_off_to_str"])
    _call_first_available(socket, ["wake", "str_on", "power_on_from_str"])

    if not _call_first_available(adb, ["wait_for_device", "is_online"], default=True):
        raise AssertionError("期望 STR 唤醒后 ADB 在线")


def assert_wifi_status(adb: Any, serial: Any, retry: int = 3) -> None:
    _assert_eventually(
        lambda: bool(_call_first_available(adb, ["is_wifi_connected", "check_wifi"], default=False)),
        retry=retry,
        message="期望 WiFi 已连接",
    )


def assert_adb_root(serial: Any, adb: Any, retry: int = 3) -> None:
    _assert_eventually(
        lambda: bool(_call_first_available(adb, ["is_root", "check_root"], default=False)),
        retry=retry,
        message="期望 ADB root 正常",
    )


def assert_charging_status_by_serial(serial: Any) -> None:
    if not _call_first_available(serial, ["is_charging", "check_charging"], default=False):
        raise AssertionError("期望设备处于充电状态")


def assert_bluetooth_status(adb: Any, retry: int = 10) -> None:
    _assert_eventually(
        lambda: bool(
            _call_first_available(
                adb,
                ["is_bluetooth_enabled", "check_bluetooth", "is_bt_enabled"],
                default=False,
            )
        ),
        retry=retry,
        message="期望 蓝牙模组 正常",
    )


def assert_look(adb: Any, retry: int = 10) -> None:
    _assert_eventually(
        lambda: bool(_call_first_available(adb, ["is_look_valid", "check_look"], default=False)),
        retry=retry,
        message="期望 look 值正常",
    )


def assert_fan_by_serial(serial: Any) -> None:
    if not _call_first_available(serial, ["is_fan_running", "check_fan"], default=False):
        raise AssertionError("期望风扇状态正常")


def assert_dlp_enable_by_serial(serial: Any) -> None:
    if not _call_first_available(serial, ["is_dlp_enabled", "check_dlp"], default=False):
        raise AssertionError("期望光机处于开启状态")


def _assert_eventually(check: Callable[[], bool], retry: int, message: str) -> None:
    for attempt in range(1, retry + 1):
        if check():
            return
        if attempt < retry:
            time.sleep(1)

    raise AssertionError(message)


def _call_first_available(target: Any, method_names: list[str], default: Any = None) -> Any:
    """Call the first method available on a legacy or new device object."""

    for method_name in method_names:
        method = getattr(target, method_name, None)
        if callable(method):
            return method()

    return default

