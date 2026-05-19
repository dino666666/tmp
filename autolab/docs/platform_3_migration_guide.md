# 自动化平台 2.0 到 3.0 目录迁移说明

## 1. 核心拆分原则

平台 2.0 里常见写法是：pytest 用例直接组合 fixture、设备对象、`assert_utils` 和业务步骤。

平台 3.0 建议拆成四层：

```text
tests        只写用例入口、参数化、allure/pytest 标记
scenario     写业务流程，例如 STR 关机开机后做哪些检查
capabilities 写可复用检查能力，例如 WiFi/ADB/蓝牙/风扇/光机状态检查
sdk/drivers  写设备抽象与底层控制，例如 ADB、串口、Socket、相机、电源
```

这样迁移后，测试用例不再直接堆业务逻辑，后续 3000+ 用例可以复用同一套场景和能力模块。

## 2. 旧文件应该放到哪里

| 2.0 内容 | 3.0 推荐目录 | 说明 |
| --- | --- | --- |
| `tests/stability/.../test_xxx.py` 原始用例 | `autolab/tests/stability/<domain>/test_xxx.py` | 用例入口层，只保留标记、参数化、调用场景 |
| `assert_utils.py` | `autolab/capabilities/<domain>/*_assertions.py` | 可复用断言能力，按系统/网络/蓝牙/电源等拆分 |
| `device.utils().is_check_*` | `autolab/config/device/*.yaml` + `autolab/application/device/` | 检查项开关应配置化，由应用层或 fixture 组装成上下文 |
| `fadb`、`cser`、`csock` fixture | `autolab/tests/conftest.py` | pytest fixture 仍放测试入口，但 fixture 内部应调用 sdk/factory |
| ADB 封装 | `autolab/drivers/adb_driver.py`，对上由 `autolab/sdk/devices/projector_sdk.py` 使用 | drivers 做底层命令封装，sdk 暴露稳定设备接口 |
| 串口封装 | `autolab/drivers/serial_driver.py` | 只处理串口读写、命令协议细节 |
| socket/蓝牙 URL 等外部资源 | `autolab/adapters/` 或 `autolab/sdk/`，配置放 `autolab/config/` | 第三方差异放 adapters，统一调用放 sdk |
| 固定循环次数 `RUN_TIMES` | `autolab/tests/metadata/case_manifest.yaml` 或 pytest 参数 | 用例规模化后建议从清单/任务参数生成 |
| STR 开关机流程 | `autolab/scenario/power/str_flow.py` | 业务场景流程，组合多个 capabilities |
| Web 直接触发 pytest | `autolab/application/task/service/task_service.py` -> `autolab/launcher/worker_client.py` -> `autolab/worker/main.py` | Server 只派发任务，Worker 独立执行 pytest |

## 3. STR 用例迁移后的文件分布

建议目录：

```text
autolab/
├── tests/
│   ├── conftest.py
│   └── stability/
│       └── system_rom/
│           └── test_bt_str.py
├── scenario/
│   └── power/
│       └── str_flow.py
├── capabilities/
│   └── system/
│       └── system_assertions.py
├── sdk/
│   ├── devices/
│   │   └── projector_sdk.py
│   └── factory/
│       └── device_factory.py
├── drivers/
│   ├── adb_driver.py
│   ├── serial_driver.py
│   └── socket_driver.py
├── config/
│   ├── path_manager.py
│   └── device/
│       └── projector.yaml
└── runtime/
    ├── tasks/
    └── status/
```

## 4. 迁移前后对比

### 2.0 写法特点

```python
class TestBtStr:
    def test_str_on_for_china(self, data, cser, fadb, csock, get_bt_url):
        assert_utils.assert_str_off_and_str_on(fadb, cser, csock)
        if device.utils().is_check_network:
            assert_utils.assert_wifi_status(fadb, cser, retry=3)
            assert_utils.assert_adb_root(cser, fadb, retry=3)
        if device.utils().is_check_bluetooth:
            assert_utils.assert_bluetooth_status(fadb=fadb, retry=10)
```

问题是：用例层同时知道设备细节、检查开关、业务顺序、断言实现。

### 3.0 写法特点

```python
def test_str_on_for_china(self, iteration, str_test_context):
    run_str_on_flow(context=str_test_context, iteration=iteration)
```

用例层只表达“我要跑第几轮 STR 国内机型稳定性场景”，具体步骤下沉到 `scenario`，可复用检查下沉到 `capabilities`。

## 5. 任务执行链路建议

平台 3.0 不建议 Web 进程直接执行 pytest。

推荐链路：

```text
web/django/apps/task/views.py
  -> application/task/service/task_service.py
  -> runtime/tasks/{task_id}.json
  -> launcher/worker_client.py
  -> worker/main.py
  -> core/runner/task_runner.py
  -> core/executor/pytest_executor.py
  -> tests/stability/system_rom/test_bt_str.py
  -> runtime/status/{task_id}.json
```

任务协议示例：

```json
{
  "task_id": "str-20260519-001",
  "test_path": "autolab/tests/stability/system_rom/test_bt_str.py",
  "pytest_args": ["-m", "stab and china"],
  "env": {
    "device_ip": "192.168.1.10",
    "model": "china"
  },
  "timeout": 300,
  "retry": 1
}
```

## 6. 迁移步骤建议

1. 先把 2.0 用例文件按业务域搬到 `autolab/tests/`。
2. 把用例里的长流程抽成 `scenario/*/*_flow.py`。
3. 把 `assert_utils` 按能力域拆到 `capabilities/`。
4. 把 `fadb/cser/csock` 背后的设备控制收敛到 `sdk/devices/`，底层实现放 `drivers/`。
5. 把 `device.utils().is_check_*` 改成配置或任务参数，fixture 负责组装上下文。
6. Web/API 只创建任务，不直接跑 pytest，由 Worker 独立执行。

