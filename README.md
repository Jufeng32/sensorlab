
# SensorLab

![CI](https://github.com/Jufeng32/sensorlab/actions/workflows/ci.yml/badge.svg)

SensorLab 是一个基于 Python 的实验数据分析与可视化工具，主要用于处理工程实验中产生的温度、压力等测量数据。

开发这个项目的目的是将数据整理、统计计算和图表展示放在同一个界面中，减少实验数据处理过程中的重复操作。

## 主要功能

- CSV 文件导入与数据预览
- 重复数据删除与缺失值处理
- 描述性统计分析
- 移动平均平滑处理
- 基于 IQR 的异常值检测
- 交互式折线图与直方图
- 两组实验数据的对比分析
- CSV 数据和 Markdown 实验报告导出

## 技术栈

| 技术 | 用途 |
| --- | --- |
| Python | 项目开发 |
| Streamlit | Web 界面 |
| Pandas | 数据读取与处理 |
| NumPy | 数值计算 |
| Plotly | 交互式图表 |
| uv | 依赖管理 |
| Pytest | 自动化测试 |
| Ruff | 代码检查与格式化 |
| GitHub Actions | 持续集成 |
| Docker | 容器化部署 |

## 安装与运行

需要 Python 3.12、uv 和 Git。

首先克隆项目：

```bash
git clone https://github.com/Jufeng32/sensorlab.git
cd sensorlab
```

安装项目依赖：

```bash
uv sync --locked
```

启动程序：

```bash
uv run streamlit run app.py
```

浏览器访问 http://localhost:8501 ，如果端口被占用，请使用终端显示的实际地址。

## Docker 部署

安装并启动 Docker 后，在项目根目录执行：

```bash
docker build -t sensorlab:0.1.0 .
```

启动容器：

```bash
docker run --rm -p 127.0.0.1:8504:8501 sensorlab:0.1.0
```

浏览器访问 http://localhost:8504 。

## 使用示例

项目的 examples 目录中提供了两组模拟实验数据：

- sample_experiment.csv
- sample_experiment_b.csv

启动程序后，可以直接使用示例数据，也可以上传自己的 CSV 文件。

示例数据包含 Time、Temperature 和 Pressure 三个字段。通过数据清洗功能可以删除重复记录、处理缺失值，并使用统计分析和信号处理功能观察数据变化。

在实验对比页面上传第二组数据，可以比较两次实验的测量结果。

## 项目结构

```text
sensorlab/
├── .github/workflows/ci.yml
├── examples/
│   ├── sample_experiment.csv
│   └── sample_experiment_b.csv
├── src/sensorlab/
│   ├── __init__.py
│   ├── data_io.py
│   ├── cleaning.py
│   ├── statistics.py
│   ├── signal_processing.py
│   ├── comparison.py
│   └── export.py
├── tests/
│   └── test_sensorlab.py
├── app.py
├── AGENTS.md
├── Dockerfile
├── .dockerignore
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
└── README.md
```

## 测试与代码检查
本地测试结果：

- Pytest：21 项测试全部通过。
- 核心模块的语句覆盖率：94%。
- Ruff 静态检查：全部通过。
- Ruff 格式检查：11 个文件均符合要求。

目前测试主要覆盖数据处理和分析模块，
尚未对 Streamlit 界面进行自动化测试。

项目已配置 GitHub Actions，实现自动化测试和代码检查，
并完成了 Docker 镜像构建与本地运行验证。

运行自动化测试：

```bash
uv run pytest -q
```

查看测试覆盖率：

```bash
uv run pytest --cov=sensorlab --cov-report=term-missing
```

检查代码质量与格式：

```bash
uv run ruff check .
uv run ruff format --check .
```

目前已通过 21 项自动化测试，并配置了 GitHub Actions，在代码提交后自动执行测试和代码检查。

项目也已完成 Docker 镜像构建和本地运行验证。

## 运行效果

### 数据导入与预览

![数据预览](docs/screenshots/overview.png)

### 信号处理与可视化

![信号分析](docs/screenshots/signal.png)

### 数据分布与异常值检测

![异常值检测](docs/screenshots/distribution.png)

### 实验数据对比

![实验对比](docs/screenshots/comparison.png)

![统计指标对比](docs/screenshots/comparison_stats.png)

### 分析结果导出

![结果导出](docs/screenshots/export.png)
## 当前不足

- 目前主要支持 CSV 格式的实验数据。
- 信号处理算法较为基础，暂未加入频域分析等功能。
- 实验对比暂时支持两组数据。
- IQR 检测结果仅用于辅助判断，不能直接确定传感器是否发生故障。

后续可以根据实际实验需求进一步完善。

## 开发说明

本项目在课程学习过程中完成。开发时使用了 AI 编程助手辅助功能设计、代码编写、问题排查和测试，并在本地对主要功能进行了运行验证。

## 作者

Jufeng32
## 开源许可证

本项目采用 MIT License，具体内容见 [LICENSE](LICENSE) 文件。