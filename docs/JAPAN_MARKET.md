# 日本市场支持说明

数据与制度基准日：2026-07-11（JST）

本项目在保留美股、港股和中国A股工作流的基础上，增加日本上市公司研究支持。
日本市场研究应优先采用以下官方来源，不以新闻摘要替代法定或及时披露。

## 官方数据源

| 用途 | 官方来源 | 地址 | 说明 |
|---|---|---|---|
| 法定披露 | 金融厅 EDINET | https://disclosure2.edinet-fsa.go.jp/ | 有价证券报告书、半期报告书、临时报告书、大量保有报告书等 |
| EDINET API | 金融厅 EDINET API v2 | https://api.edinet-fsa.go.jp/api/v2 | 需要API Key；项目使用环境变量`EDINET_API_KEY` |
| 及时披露 | JPX TDnet | https://www.release.tdnet.info/inbs/I_main_00.html | 决算短信、业绩预测修正、分红、自社股回购等 |
| 上市公司信息 | 东证上市公司信息服务 | https://www2.jpx.co.jp/tseHpFront/JJK010010Action.do?Show=Show | 公司基本信息、及时披露、公司治理报告 |
| 上市标的主表 | JPX | https://www.jpx.co.jp/markets/statistics-equities/misc/01.html | 证券代码、市场板块、行业分类；每月更新 |
| 株价与财务API | J-Quants API | https://jpx-jquants.com/ | JPX总研提供；项目使用环境变量`JQUANTS_API_KEY` |
| 税制 | 国税厅 | https://www.nta.go.jp/ | 上市股票转让、分红、损益通算、NISA的正本 |

## 披露制度的区别

- 2024年4月起，金融商品交易法上的季度报告书制度已废止。
- 年度法定披露使用EDINET的有价证券报告书。
- 中期法定披露使用EDINET的半期报告书。
- 第一、第三季度及及时业绩信息主要使用TDnet的决算短信。
- 决算短信是交易所规则下的及时披露，并不是法定季度报告书。研究报告中必须区分。
- TDnet即时阅览服务公开最近31日，东证上市公司信息服务可检索过去10年的及时披露。完整历史数据的商业API/DBS可能收费。

## 日本公司分析的附加检查项

1. **会计准则**：区分J-GAAP、IFRS、US-GAAP。不得直接比较口径不同的营业利润。
2. **交叉持股**：核对政策保有股票、出售计划、评价损益和实际现金流。
3. **母子上市**：检查控股股东、少数股东利益、关联交易和治理冲突。
4. **资本效率**：确认ROE、PBR、资本成本及东证“资本成本和股价意识经营”披露。
5. **股东回报**：区分普通分红、特别分红、自社股回购、注销与库存股。
6. **日元敏感度**：出口企业需分析汇率假设、海外收入、生产地和套期保值。
7. **退休给付与特别损益**：J-GAAP企业可能因退休给付、固定资产出售、投资证券出售等产生较大非经常项目。
8. **流动性**：Standard/Growth及地方交易所标的需检查成交额、自由流通市值和买卖价差。

## 个人投资者税制（研究时的参考，不构成税务建议）

- 上市股票等的转让益通常适用20.315%（所得税及复兴特别所得税15.315% + 住民税5%）。
- 上市股票等的分红通常同样按15.315%所得税等和5%住民税源泉征收；申报方式会影响税务结果。
- 一定条件下，上市股票等的转让损失可与配当所得等损益通算，未抵扣部分可通过连续申报向后结转3年。
- NISA内的符合条件的分红和转让益免税，但NISA损失不能与课税账户损益通算或结转。
- NISA内持有的日本上市股票分红要适用非课税，原则上需选择“株式数比例配分方式”；由发行公司直接支付等其他领取方式可能被课税。
- 2024年以后NISA年投资额度为积立投资额度（つみたて投资枠）120万日元、成长投资额度（成長投资枠）240万日元；非课税保有限度额合计1,800万日元，其中成长投资额度上限1,200万日元。
- 税制会变化，且居住地、账户类型、分红领取方式和法人/个人身份会改变结果。实际判断前必须重新查询国税厅和金融厅。

## 工具

```bash
# Copy once. .env.local is ignored by Git.
cp .env.example .env.local

# Edit .env.local and set EDINET_API_KEY / JQUANTS_API_KEY.
# japan_data.py loads it automatically from the project root.
python3 tools/japan_data.py edinet-list --date 2026-06-25 --sec-code 7203
python3 tools/japan_data.py edinet-download --doc-id S100XXXX --format pdf --output /tmp/report.pdf

pip install jquants-api-client
python3 tools/japan_data.py jquants-master --code 72030
python3 tools/japan_data.py jquants-prices --code 72030 --from-date 2026-01-01 --to-date 2026-06-30
python3 tools/japan_data.py jquants-financials --code 72030
```

J-Quants免费计划的数据范围和延迟、各付费计划的可用数据集、API频率限制可能变化。
调用前必须在官方网站确认当前计划。
