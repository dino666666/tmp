# AutoLab 3.0 migration sample

本仓库整理了自动化平台 2.0 用例迁移到平台 3.0 分层目录的建议放置方式，并给出一条 STR 稳定性用例的改写示例。

重点文件：

- `autolab/docs/platform_3_migration_guide.md`：2.0 文件到 3.0 目录的迁移说明。
- `autolab/tests/stability/system_rom/test_bt_str.py`：用例层写法示例，只保留 pytest/allure 编排。
- `autolab/scenario/power/str_flow.py`：场景层写法示例，承载 STR 业务流程。
- `autolab/capabilities/system/system_assertions.py`：能力层写法示例，承载可复用检查能力。

