"""STR stability test cases for system ROM.

This file is the pytest entry layer. Keep business steps in scenario modules and
shared checks in capabilities modules so cases stay small and easy to scale.
"""

import allure
import pytest

from autolab.scenario.power.str_flow import StrTestContext, run_str_on_flow


RUN_TIMES = 10


@allure.epic("稳定性测试用例")
@allure.feature("系统(ROM)")
@pytest.mark.usefixtures("check_adb_env")
class TestBtStr:
    @pytest.mark.stab
    @pytest.mark.china
    @allure.title("测试STR ON_国内机型")
    @pytest.mark.parametrize("iteration", range(1, RUN_TIMES + 1))
    def test_str_on_for_china(self, iteration, cser, fadb, csock, device_profile):
        context = StrTestContext(
            serial=cser,
            adb=fadb,
            socket=csock,
            profile=device_profile,
        )

        run_str_on_flow(context=context, iteration=iteration)

