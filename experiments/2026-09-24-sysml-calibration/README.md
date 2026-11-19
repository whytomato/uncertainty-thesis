# 不确定性传播建模：一个已运行的最小试验

这是**合成教学案例**，不代表真实传感器。输入分为需求、代码和五条读数：

- [`requirements.md`](requirements.md)：计算规则、系数标准不确定性、独立性假设、验收阈值。
- [`calibration.py`](calibration.py)：被建模的校准函数 `y = g x + b`。
- [`readings.csv`](readings.csv)：五次重复读数。
- [`calibration.sysml`](calibration.sysml)：根据上述材料编写的 SysML v2 模型，含 PSUM 概念对齐的元数据、输出和一阶传播方差表达式。
- [`run_demo.py`](run_demo.py)：读取数据、执行原代码、解析并求值 SysML 表达式、比较结果。
- [`result.json`](result.json)：本次运行结果。

## 建模链与证据

| 模型元素 | 来源 | 本例数值 |
| --- | --- | ---: |
| `rawMean` | R1、`readings.csv` 五行读数 | 100.0 |
| `rawMeanVariance` | R4；样本方差除以 5 | 0.5 |
| `gain`, `offsetC` | R3 | 2.0、1.0 °C |
| `gainVariance`, `offsetVariance` | R3；标准不确定性平方 | 0.0001 (°C/读数)²、0.04 °C² |
| `temperatureC` | R2、`calibration.py` | 201.0 °C |
| `temperatureVariance` | R4 的独立性假设和一阶误差传播公式 | 3.04 °C² |

计算：`u(y)^2 = g^2 u(x̄)^2 + x̄^2 u(g)^2 + u(b)^2 = 2 + 1 + 0.04 = 3.04 °C²`，因此 `u(y) = 1.74356 °C`，满足 R5 的 `≤ 2.0 °C`。这只是该校准点的一阶标准不确定性；不能据此宣称 95% 置信区间或整个量程均满足要求。

## 复现

```bash
python3 -m pip install 'sysmlpy==0.75.0'
python3 run_demo.py
```

实测结果：第三方 `sysmlpy` 0.75.0 成功解析模型，语义分析无 error；它直接求值的 `temperatureC=201.0` 和 `temperatureVariance=3.04` 与独立执行 Python 代码及统计计算一致。解析器发出 `IMPLICIT_LIBRARY_IMPORT` 警告；模型已写 `private import ScalarValues::*;`，这条警告可能是该解析器对导入的处理问题，本试验没有将其当作 OMG 规范判定。环境没有 Java，因此**没有运行 OMG 官方参考实现**。

## PSUM 在这里做什么

PSUM 是 OMG 的 *Precise Semantics for Uncertainty Modeling*。其规范定义不确定性、来源、信念陈述、测量与证据等概念；它本身不执行方差传播。公开的 [PSUM-SysMLv2 研究实现](https://github.com/WSE-Lab/PSUM-SysMLv2)另有 profile、语义元数据库和自定义文本扩展。

本例只取其中适合最小试验的一部分：`PSUMUncertainty` 元数据挂在 `rawMean`、`gain`、`offsetC` 上，记录不确定性种类、性质、来源标识、材料标识和标准不确定性。`temperatureVariance` 保留可执行的传播表达式。

| 被标记量 | 性质 | 来源标识与材料 | 标准不确定性 |
| --- | --- | --- | ---: |
| `rawMean` | Aleatory（基于重复读数作出的建模判断） | `reading_variation`；`readings.csv` | 0.707107 读数 |
| `gain` | Epistemic（系数知识的不确定性，建模判断） | `gain_calibration_knowledge`；R3 | 0.01 °C/读数 |
| `offsetC` | Epistemic（系数知识的不确定性，建模判断） | `offset_calibration_knowledge`；R3 | 0.20 °C |

这里的性质分类**不是输入材料直接证明的事实**。`sourceId`、`evidenceId` 目前是字符串，尚未建成 PSUM 所需的有类型关系；也未包含完整 BeliefStatement、UncertaintyTopic、Measurement 和规范要求的 XMI 导入导出。因此这是**PSUM 概念对齐的 SysML v2 试验**，不是 PSUM 一致性实现。若论文以 PSUM 为核心，下一步应使用该研究实现的库/profile，建立完整关系，并用它的约束及 OMG PSUM XMI 规则另行验证。

## 这个试验实际证明了什么

它验证了一条很小的“需求、代码、数据 → SysML v2 文本 → 解析与表达式求值 → 数值对照”链。它**没有**验证自动抽取性能：本例的来源映射与 SysML 文本由助手依据输入编写，`run_demo.py` 只负责复算和检查。模型用原生 metadata 表达少量 PSUM 概念、用普通属性表达方差，尚未集成完整 PSUM 元模型，也没有将单位做成可由解析器检查的模型元素。下一步研究应先比较多个案例的来源抽取、缺失假设识别和模型正确率，再决定是否需要 Agent。
