# Web3QuantMaster

Web3QuantMaster 是一款只读的数字资产量化研究助手。研究以历史行情、投资组合和公开链上记录为基础，分析结果与交易执行分开，系统不代为下单。

<p align="center">
  <img src="https://img.shields.io/badge/version-3.5.0-blue" alt="version">
  <img src="https://img.shields.io/badge/MCP-49%20个工具-blue" alt="mcp">
  <!-- Test status is reported by GitHub Actions, not a hard-coded pass count. -->
  <img src="https://img.shields.io/badge/license-MIT-green" alt="license">
</p>

### 策略与因子

回测记录策略在历史行情下的成交、费用和回撤。因子分析把趋势、动量、波动与量价信号分开比较，收益归因则回看哪些时间段和信号影响了结果。

### 组合与风险

组合分析把资产权重、相关性和各自的风险贡献放在一起。压力测试用历史极端行情重新估算组合损益，情景结果取决于输入数据和假设。

### 链上记录与市场预警

链上记录按转账、兑换和授权等行为解读。资金费率、流动性和持有人分布补充市场背景，价格与事件提醒单独记录变化。

<details>
<summary>分析指标、回测假设与链上数据明细</summary>

**1. 策略回测**
选一个策略（如均线交叉、通道突破），填上币种和周期，立刻看到它在历史上的表现：赚了多少、最大回撤、夏普/索提诺比率，以及多空双向、滑点、手续费都按真实成本算。

**2. 因子分析**
不用手调几十个指标。它生成候选因子，再用信息系数（IC）等统计指标比较样本内的表现，告诉你哪个维度（趋势/动量/波动/量价）在哪个币种上更有效。

**3. 风控体检**
- 算 VaR / CVaR（三种方法），告诉你给定置信水平下的损失分位数和尾部平均损失；
- 一键跑历史黑天鹅场景（Luna 崩盘、FTX 危机、312 暴跌等），看你的仓位扛不扛得住；
- 下单前自动五重检查（仓位/集中度/滑点/杠杆/最小订单），并监控总亏损、单日亏损、连续亏损。

**4. 组合配置**
把 BTC、ETH、SOL 等一起回测，比较分散化效果、各资产贡献度与不同权重分配（均值-方差前沿 / 风险平价 / Black-Litterman）。

**5. 链上透视**
- 资金费率套利：三家交易所横向比价，算年化收益与风险等级；
- 无常损失：给定币价变动，估算做 LP 相比直接持有亏多少；
- 交易解码：解析支持的链上交易类型；
- 余额与持有人分布、合约安全审计、三明治攻击监测、代币解锁冲击分析。

**6. 实时预警**
价格触及阈值、市场叙事异动时主动提醒，把分析从「你来问」变成「它来叫你」。

---

</details>

## 本地安装与研究命令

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

## 模型上下文协议（MCP）接入

49 个现成工具，分 8 类：**市场数据 / 策略研发 / 风控管理 / 组合管理 / 链上分析 / DeFi / 安全审计 / 数据查询**。

- **30 个零配置直接能用**：行情、恐贪指数、资金费率、链上指标等走公开接口，策略与风控计算纯本地。
- **其余仅需免费注册**（Etherscan / Whale Alert / Glassnode / Dune 等），**无一强制付费**。
- 接口不可用时自动降级（实时 → 缓存 → 估算），不会卡住你的流程。

详见 [API_KEYS_GUIDE.md](API_KEYS_GUIDE.md)。

---

> ⚠️ **免责声明**：加密货币交易存在极高风险。本工具只做分析与解读，**不提供任何买卖指令**。所有交易决策及后果由你自行承担。
