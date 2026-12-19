# 可验证的分布式推理

[English](README_EN.md) · [实验记录](metrics/advanced_experiments.json) · [开发报告](DEVELOPMENT_REPORT.md) · [项目设计](PROJECT_PLAN.md)

当一个模型拆给多台机器运行时，如何检查中间结果？每一步都生成证明，又要付出多少时间？这是我的本科毕业设计。我用 PyTorch 切分模型，用 ONNX Runtime 执行各层，再用 EZKL 记录生成和验证证明的成本。

## 一次请求如何执行

![协调器把输入交给第一个 Worker，再把中间激活值转发给第二个 Worker。两个 Worker 各自返回计算结果和证明。](docs/pipeline.svg)

[两层示例](models/full_model.py)把 5 个输入值映射到 4 个中间值，再产生 3 个输出。[Worker](distributed/worker.py) 负责计算和本地证明流程，[协调器](distributed/master.py)转发激活值、检查相邻切片的交接并记录耗时。下方的性能实验另用[可配置的八层网络](models/configurable_model.py)。

## 证明覆盖范围与请求延迟

下表取自 [P1 原始数据](metrics/advanced_experiments.json)中无故障的 8 切片记录。计时从 Worker 就绪后开始，包含一次请求依次经过各切片的耗时。

| 证明覆盖 | 请求耗时 | 耗时降幅 |
| --- | ---: | ---: |
| 8/8 | 12,139.24 ms | 基线 |
| 4/8 | 6,264.66 ms | 48.39% |
| 2/8 | 3,760.52 ms | 69.02% |

以全部 8 个切片都生成证明的请求为基线。按表中顺序，生成证明分别耗时 11,447.86 ms、5,801.53 ms 和 3,638.14 ms。

每种配置只有一次正常运行记录。耗时下降伴随证明覆盖范围缩小，不能由此推断各配置提供相同的保证。4 切片实验也说明了为什么要看实际数量。目标比例为 25% 和 50% 时，程序都选择了首尾两个切片。

在仓库根目录运行下面的命令即可读取 4 切片和 8 切片的记录。只需要 Python 标准库。

```sh
python scripts/summarize_results.py
```

## 运行两层示例

原实验使用 Windows 和 Python 3.13。以下命令在已安装 Miniconda 的 PowerShell 中运行。首次运行 EZKL 可能需要联网获取参数。脚本会写入本地模型和 `metrics/` 结果，建议使用新克隆的工作目录。

```powershell
git clone https://github.com/YaoleWu/Distributed_inference_system_under_ZKP.git
cd Distributed_inference_system_under_ZKP
conda create -n zkp-demo python=3.13 -y
conda activate zkp-demo
python -m pip install -r requirements.txt
python scripts/run_single_machine_demo.py
python scripts/run_stage2.py
```

第一个脚本导出两份 ONNX 切片并写入 [latest_run.json](metrics/latest_run.json)。第二个脚本在本机端口 8001 和 8002 启动两个 Worker，写入 [stage2_latest.json](metrics/stage2_latest.json)。仓库中保留的第二阶段样例带有故障注入，直接运行上面的命令默认走正常流程。

## 其他实验

| 问题 | 运行脚本 | 记录 |
| --- | --- | --- |
| 切片数量如何影响耗时？ | [2、4、8 切片](scripts/run_experiments.py) | [基础实验](metrics/stage3_experiments.json) |
| 哪些切片生成证明？ | [P1 与 P3](scripts/run_advanced_experiments.py) | [覆盖率与故障样例](metrics/advanced_experiments.json) |
| 不同可见性模式的成本如何？ | [P2](scripts/run_p2_experiment.py) | [每种模式三次](metrics/p2_visibility_modes.json) |
| 如何比较数值误差和跨片传递？ | [P4 与 P6](scripts/run_p4_p6_experiment.py) | [测量记录](metrics/p4_p6_results.json) |

项目参考 [DSperse](https://arxiv.org/abs/2508.06972) 和 [EZKL](https://docs.ezkl.xyz/)。
