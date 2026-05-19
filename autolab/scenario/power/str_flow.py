"""STR power scenario flows.

Scenario modules describe business flows by combining device operations and
reusable capabilities. They should not know about Django or task dispatch.
"""

from dataclasses import dataclass
from typing import Any

import allure

from autolab.capabilities.system import system_assertions


@dataclass(frozen=True)
class DeviceCheckProfile:
    """Runtime switches for optional device health checks."""

    check_network: bool = True
    check_charging: bool = True
    check_bluetooth: bool = True
    check_look: bool = False
    check_fan: bool = True
    check_dlp: bool = True


@dataclass(frozen=True)
class StrTestContext:
    """Device handles and configuration needed by the STR scenario."""

    serial: Any
    adb: Any
    socket: Any
    profile: DeviceCheckProfile


def run_str_on_flow(context: StrTestContext, iteration: int) -> None:
    """Run one STR off/on cycle and all enabled post-checks."""

    with allure.step("用例初始化"):
        system_assertions.log_case_iteration(iteration)

    with allure.step("STR关机再开机"):
        system_assertions.assert_str_off_and_str_on(
            adb=context.adb,
            serial=context.serial,
            socket=context.socket,
        )

    if context.profile.check_network:
        with allure.step("检查网络连接状态"):
            system_assertions.assert_wifi_status(
                adb=context.adb,
                serial=context.serial,
                retry=3,
            )
            system_assertions.assert_adb_root(
                serial=context.serial,
                adb=context.adb,
                retry=3,
            )

    if context.profile.check_charging:
        with allure.step("检查充电状态"):
            system_assertions.assert_charging_status_by_serial(context.serial)

    if context.profile.check_bluetooth:
        with allure.step("检查蓝牙状态"):
            system_assertions.assert_bluetooth_status(
                adb=context.adb,
                retry=10,
            )

    if context.profile.check_look:
        with allure.step("检查look值"):
            system_assertions.assert_look(adb=context.adb, retry=10)

    if context.profile.check_fan:
        with allure.step("检查风扇状态"):
            system_assertions.assert_fan_by_serial(context.serial)

    if context.profile.check_dlp:
        with allure.step("检查光机开关"):
            system_assertions.assert_dlp_enable_by_serial(context.serial)

