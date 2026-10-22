---
name: financial-data
description: "AI Berkshire skill: 財務データの取得とクロスチェック基準. Source: skills/financial-data.md."
---

## Codex adapter note

This skill is generated from `skills/financial-data.md` so Claude Code and Codex users share one canonical workflow.

- Treat `$ARGUMENTS` as the user's request in the current Codex thread.
- When the source mentions Claude-only surfaces such as Task, Agent, WebSearch, Bash, Read, or Write, use the closest Codex capability available in this session: subagents when available, web search when needed, shell commands for local tools, and normal file edits for workspace files.
- Use shared project tools from `tools/` in this repository. Prefer running commands from the repository root with paths like `python3 tools/financial_rigor.py ...`; if the current thread starts outside the repo, locate the actual checkout path first instead of assuming a fixed home-directory path.
- Before starting research, run the `date` command to confirm today's date; treat it as the baseline for "latest" data and state the data cutoff date in the report header. Never assume the current date from training data.
- Preserve the research quality rules from `AGENTS.md`: cross-check financial data, use exact arithmetic tools for valuation/math, and clearly label uncertainty and source gaps.

# 財務データの取得とクロスチェック基準

この基準は、企業の財務データを扱うすべての調査に適用します。**各重要データは独立した2つの情報源から取得し、差異が1%を超える場合は明示しなければなりません。**

---

## 情報源の優先順位

### 米国株（PDD、テンセントADR、NetEase ADRなど）

| 優先順位 | 情報源 | URL | 取得方法 |
|---|---|---|---|
| 1（主） | **macrotrends** | macrotrends.net/stocks/charts/{ticker} | 登録せず直接アクセス |
| 2（副） | **stockanalysis** | stockanalysis.com/stocks/{ticker}/financials | 登録せず直接アクセス |
| 一次資料 | SEC EDGAR | sec.gov/cgi-bin/browse-edgar | 10-K / 10-Q原文 |

### 香港株（テンセント0700、NetEase 9999、美団3690など）

| 優先順位 | 情報源 | URL | 取得方法 |
|---|---|---|---|
| 1（主） | **aastocks** | aastocks.com/tc/stocks/analysis/company-fundamental | 直接アクセス |
| 2（副） | **macrotrends**（ADRコード） | テンセントはTCEHY、NetEaseはNTES | 直接アクセス |
| 一次資料 | HKEXnews | hkexnews.hk | 年次報告書PDF |

### 中国A株（三七互娯、G-bitsなど）

| 優先順位 | 情報源 | URL | 取得方法 |
|---|---|---|---|
| 1（主） | **東方財富** | eastmoney.com → 銘柄コードを検索 → 財務諸表 | 直接アクセス |
| 2（副） | **巨潮資訊** | cninfo.com.cn | 年次・四半期報告書の原文PDF |

---

## 実行基準

### ステップ1：データ取得

各財務指標（売上高、純利益、売上総利益率、営業キャッシュフロー、負債比率など）を、**情報源1**と**情報源2**からそれぞれ取得します。

### ステップ2：差異の計算と表示

```text
差異率 = |情報源1の値 - 情報源2の値| / 情報源1の値 × 100%
```

| 差異 | 対応方法 |
|---|---|
| 1%以下 | 一致。情報源1の値を採用し、両方の情報源を記載する |
| 1%超～5% | 「データに差異あり」と表示し、両方の値と想定原因（為替・会計基準など）を記載する |
| 5%超 | 「データに重大な差異あり」と表示し、一次資料で確認するまで使用しない |

### ステップ3：データの表示形式

各重要データは次の形式で記載します。

```text
売上高：1,239億元 一致
  - macrotrends：1,241億元
  - stockanalysis：1,237億元
  - 差異：0.3%
```

差異がある場合の例：

```text
純利益：245億元 データに差異あり
  - macrotrends：245億元（GAAP）
  - stockanalysis：278億元（Non-GAAP）
  - 差異：13.5% - 原因：会計基準の違い（GAAPとNon-GAAP）
```

---

## よくある差異の原因

差異があっても、必ずしもデータの誤りとは限りません。

| 原因 | 説明 |
|---|---|
| GAAPとNon-GAAP | 特に利益指標で最もよく発生する |
| 為替換算 | 香港ドル、人民元、米ドルの換算時点が異なる |
| 事業年度の定義 | 暦年と事業年度が異なる。例：Appleの事業年度は10月に終了 |
| 連結範囲 | 非支配株主持分を含むかどうかが異なる |
| データ更新の遅れ | 一部のプラットフォームが最新の開示をまだ反映していない |

---

## 特別ルール

1. **非上場企業**（miHoYo、Lilith Gamesなど）：一次情報源が1つしかない場合は、値の前に`[推定]`と表示し、クロスチェックを行わない
2. **四半期データと年次データ**：年次データをクロスチェックに優先する。四半期データは情報源によって更新が遅れる場合がある
3. **一次資料を優先**：2つの情報源がいずれも一次資料（10-Kまたは年次報告書PDF）と一致しない場合、一次資料を採用し、情報源の誤りを明示する

---

## 株価と株価調整（時系列分析では必読）

株価には3つの基準があります。これらを混在させると、過去の株価水準、長期上昇率、過去のバリュエーション分位がすべて不正確になります。

| 基準 | 意味 | 用途 |
|---|---|---|
| 無調整 | 実際の約定価格。権利落ち・配当落ち日に価格が不連続になる | 現在時点のスナップショットだけに使用 |
| 前方調整 | 最新価格を基準に過去価格を調整する | 過去株価の比較、N年間の上昇率、過去PERレンジに必ず使用 |
| 後方調整 | 上場初日の価格を基準に、その後の価格を調整する | 過去のトータルリターン・年率収益率の計算に使用 |

ルール：

1. 過去価格を扱う分析では**前方調整済み価格**に統一し、同じ分析内で調整済みと無調整の情報源を混在させない
2. 現在の時価総額とPERは**現在の実株価 × 現在の発行済株式総数**で計算する。株価調整が影響するのは過去の時系列だけである
3. 株式分割または大規模な株式配当をまたぐ1株当たり指標（過去EPS、過去株価）は、調整後に前年同期比較する
4. トータルリターンと年率収益率には配当を含める。配当を含む後方調整済み価格を使わず、価格上昇だけを見ると収益を過小評価する
5. 増資または自社株買い後の時価総額検算には最新の発行済株式総数を使う。`financial_rigor.py verify-market-cap`は差異が5%を超える場合に確認を促す

---

## クイックリファレンス

| 対象 | 主な情報源 | 予備の情報源 |
|---|---|---|
| PDD / 拼多多 | macrotrends.net/stocks/charts/PDD | stockanalysis.com/stocks/pdd |
| テンセント | macrotrends.net/stocks/charts/TCEHY | aastocks（0700.HK） |
| NetEase | macrotrends.net/stocks/charts/NTES | aastocks（9999.HK） |
| 三七互娯 | eastmoney.com（002555） | cninfo.com.cn |
| G-bits | eastmoney.com（603444） | cninfo.com.cn |
| Nintendo | macrotrends.net/stocks/charts/NTDOY | stockanalysis.com/stocks/ntdoy |
| Capcom | macrotrends（CCOEY） | stockanalysis（CCOEY） |
