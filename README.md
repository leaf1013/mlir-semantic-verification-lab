# MLIR 编译优化验证实验

Windows 11，Python 3.13.7，xDSL 0.48.3，Z3 4.15.1.0。requirements.txt 固定 xdsl-smt 提交 dd30235009046929c7e8a17f4b2000e375296566。

首次安装（PowerShell）

    py -3.13 -m venv .venv
    ./.venv/Scripts/python.exe -m pip install -r requirements.txt

一键复现

    ./.venv/Scripts/python.exe replay.py

重跑结果写入 replay 下的新目录。根目录日志和 evidence 为论文归档。F/A 为标志与抵消，P 为 Pass，or 为 PDL，kb 为四位可靠性，M 为内存写入。另有四次 poison 对照和两个控制流注册探针。flow.log 摘录注册错误。计时 CSV 单位为纳秒，生成含进程启动，装载和求解单列。时间和反例模型可能变化。

M0/M1/M2 固定基址偏移 0、块号 0、大小 4 字节，无初始 UB 或指针 poison。仅比较下标 0 和 4。当前版本对合法非零偏移可能误判。

or-general.mlir 来自 https://github.com/opencompl/xdsl-smt 的 tests/filecheck/pdl-to-smt/examples/arith/or-incorrect.mlir，or-same 为收紧条件的版本。
