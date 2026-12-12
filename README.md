# Web3QuantMaster

> **你的 AI 量化交易搭档** —— 用自然语言把「策略回测、因子挖掘、风控体检、组合配置、链上分析」一次性跑完。

<p align="center">
  <img src="https://img.shields.io/badge/version-3.5.0-blue" alt="version">
  <img src="https://img.shields.io/badge/MCP-49%20个工具-blue" alt="mcp">
  <!-- Test status is reported by GitHub Actions, not a hard-coded pass count. -->
  <img src="https://img.shields.io/badge/license-MIT-green" alt="license">
</p>

---

## 这是什么

Web3QuantMaster 是一个**只读的加密货币量化分析助手**：你用大白话提问，它调用一整套分析引擎，把市场、因子、风险、组合、链上的结论整理好交给你。它帮你「想清楚」，但**不下单、不荐股**。

---

## 你能用它做什么

| 你想搞清楚的事 | 它给你 |
|---------|-----------|
| “这个策略到底行不行？” | 回测历史表现，给出收益、最大回撤、夏普等，并标注风险点 |
| “哪个指标/因子真正有用？” | 自动筛选有效因子，告诉你哪些该留、哪些该弃 |
| “我的仓位安全吗？” | 极端行情压力测试 + 暴跌预警，告诉你可能亏多少 |
| “多个币一起跑怎么配？” | 给出更稳的仓位分配与再平衡建议 |
| “这次资金费率能套利吗？” | 三家交易所费率对比 + 年化收益估算 + 方向建议 |
| “哪两个币适合做配对？” | 找出高相关币对，给出配对信号与回测 |
| “为什么这段赚钱/亏钱？” | 拆解每笔收益来自哪个信号、哪个时段、多少是市场β |
| “我的信号还新鲜吗？” | 给信号打 0–100 分，建议继续用 / 观察 / 退役 |
| “这笔链上交易在干嘛？” | 把任意 EVM 交易翻译成 Swap/转账/授权等人类语言 |
| “这个代币/合约危险吗？” | Rug Pull 检查、权限审计、持有人集中度预警 |
| “价格异动/叙事热点？” | 设置预警，关键时刻主动提醒你 |

---

## 六大能力

**1. 策略回测**
选一个策略（如均线交叉、通道突破），填上币种和周期，立刻看到它在历史上的表现：赚了多少、最大回撤、夏普/索提诺比率，以及多空双向、滑点、手续费都按真实成本算。

**2. 因子分析**
不用手调几十个指标。它自动生成几百个候选因子，再用 IC 等统计方法筛出真正有信息量的那批，告诉你哪个维度（趋势/动量/波动/量价）在哪个币种上更有效。

**3. 风控体检**
- 算 VaR / CVaR（三种方法），告诉你「正常日子里最坏可能亏多少」；
- 一键跑历史黑天鹅场景（Luna 崩盘、FTX 危机、312 暴跌等），看你的仓位扛不扛得住；
- 下单前自动五重检查（仓位/集中度/滑点/杠杆/最小订单），并监控总亏损、单日亏损、连续亏损。

**4. 组合配置**
把 BTC、ETH、SOL 等一起回测，给出分散化效果、各资产贡献度，以及更稳的权重分配（均值-方差前沿 / 风险平价 / Black-Litterman）。

**5. 链上透视**
- 资金费率套利：三家交易所横向比价，算年化收益与风险等级；
- 无常损失：给定币价变动，估算做 LP 相比直接持有亏多少；
- 交易解码：任意链上交易一键看懂；
- 余额与持有人分布、合约安全审计、三明治攻击监测、代币解锁冲击分析。

**6. 实时预警**
价格触及阈值、市场叙事异动时主动提醒，把分析从「你来问」变成「它来叫你」。

---

## 怎么开始

```bash
pip install -e .          # 装核心依赖
python main.py --help     # 看全部命令

python main.py strategy-list              # 有哪些策略可回测
python main.py run-backtest --symbol BTCUSDT --strategy ma_cross
python main.py factor-analysis --symbol ETHUSDT
python main.py risk-assessment --symbol BTCUSDT
```

不想敲命令，也可以把它作为 **MCP 工具**接进支持 MCP 的客户端（见下）。

---

## Agent Skills（Context-Efficient）\n\n仓库内提供符合 Agent Skills 目录结构的渐进式披露 Skill：\n\n- 入口：[`skills/web3-quant-master/SKILL.md`](skills/web3-quant-master/SKILL.md)\n- 只加载当前任务对应的 task-cluster reference，不默认加载整个知识库。\n- 工作流状态通过 JSON manifest 外置，支持显式续接。\n- 确定性数值计算继续使用现有 Python engines；结果可通过脚本紧凑化。\n- 根目录旧 `SKILL.md` 暂时保留为兼容入口；新安装请指向 `skills/web3-quant-master/`。\n\n## 接进你的工作流（MCP）\n\n另有实验性无状态 MCP 入口：`python -m mcp.main_stateless`（需先安装项目并确保 `src` 在 Python 导入路径中）。它从各 handler 的字面量 `TOOLS` 声明静态读取完整输入 Schema，发现工具时不导入 handler，调用时只加载被选中的 handler。当前仍保留 `src/mcp/main.py` 为兼容入口；新入口通过回归测试前不替换默认服务。\n

49 个现成工具，分 8 类：**市场数据 / 策略研发 / 风控管理 / 组合管理 / 链上分析 / DeFi / 安全审计 / 数据查询**。

- **30 个零配置直接能用**：行情、恐贪指数、资金费率、链上指标等走公开接口，策略与风控计算纯本地。
- **其余仅需免费注册**（Etherscan / Whale Alert / Glassnode / Dune 等），**无一强制付费**。
- 接口不可用时自动降级（实时 → 缓存 → 估算），不会卡住你的流程。

详见 [API_KEYS_GUIDE.md](API_KEYS_GUIDE.md)。

---

> ⚠️ **免责声明**：加密货币交易存在极高风险。本工具只做分析与解读，**不提供任何买卖指令**。所有交易决策及后果由你自行承担。
