# AI Berkshire プロジェクト指示

## プロジェクト概要

Claude CodeとCodexで利用できる、バリュー投資調査Skillのコレクションです。
バフェット、マンガー、段永平、李録の4つの方法論を分析フレームワークに使用します。

派生元：https://github.com/xbtlin/ai-berkshire
日本語ローカライズ版：https://github.com/Akiya-Kudo/ai-berkshire

## プロジェクト構成

```text
skills/          - 投資調査Skillの定義。~/.claude/commands/へインストールして使用
codex-skills/    - skills/から生成されるCodex Skill
tools/           - financial_rigor.pyなどの補助・厳密計算ツール
reports/         - 投資調査レポートの出力先
assets/          - 画像などの静的素材
```

## レポートのディレクトリ構成

企業別レポートは会社名のフォルダにまとめ、業界・テーマ横断レポートは
`reports/`直下に配置します。

```text
reports/
├── AI产业研究/
│   ├── AI五层蛋糕-产业全景研究-20260605.md
│   └── AI五层蛋糕-公众号-20260605.md
├── 腾讯/
│   ├── 腾讯-research-20260408.md
│   ├── 腾讯-earnings-2025Q4.md
│   ├── 腾讯-management-20260409.md
│   └── 腾讯-thesis.md
├── 拼多多/
├── 泡泡玛特/
├── 核电-industry-20260409.md
├── AI算力-funnel-20260509.md
├── AI-轮动判断-20260509.md
├── portfolio-latest.md
└── 多公司对比-checklist-20260408.md
```

既存の中国語ファイル名は参照切れを避けるため、ファイル名を日本語化する段階まで維持します。

## レポート命名規則

| Skill | ファイル名 | 例 |
|---|---|---|
| `/investment-team` | `{会社名}/`内に4つの視点と最終レポート | `reports/拼多多/最终报告.md` |
| `/investment-research` | `{会社名}-research-{YYYYMMDD}.md` | `reports/腾讯/腾讯-research-20260408.md` |
| `/investment-checklist` | `{会社名}-checklist-{YYYYMMDD}.md` | `reports/腾讯/腾讯-checklist-20260408.md` |
| `/industry-research` | `{業界名}-industry-{YYYYMMDD}.md` | `reports/核电-industry-20260409.md` |
| `/industry-funnel` | `{業界名}-funnel-{YYYYMMDD}.md` | `reports/AI算力-funnel-20260509.md` |
| `/private-company-research` | `{会社名}-private-{YYYYMMDD}.md` | `reports/字节跳动/字节跳动-private-20260408.md` |
| `/earnings-review` | `{会社名}-earnings-{期間}.md` | `reports/腾讯/腾讯-earnings-2025Q4.md` |
| `/earnings-team` | `{会社名}/`内に4つの視点、調査草稿、記事、読者レビュー | `reports/腾讯/腾讯-earnings-2025Q4.md` |
| `/thesis-tracker` | `{会社名}-thesis.md` | `reports/腾讯/腾讯-thesis.md` |
| `/portfolio-review` | `portfolio-latest.md` | `reports/portfolio-latest.md` |
| `/management-deep-dive` | `{会社名}-management-{YYYYMMDD}.md` | `reports/腾讯/腾讯-management-20260409.md` |

## `/investment-team`のファイル構成

```text
reports/{会社名}/
├── README.md
├── 01-商业模式分析-段永平视角.md
├── 02-财务估值分析-巴菲特视角.md
├── 03-行业竞争分析-芒格视角.md
├── 04-风险管理层评估-李录视角.md
└── 最终报告.md
```

## 投資調査の基本原則

- すべての分析を事実とデータに基づかせ、主観的な憶測を避ける
- 事実と見解を明確に区別し、見解または推測にはその旨を表示する
- 強気・弱気の立場を先に決めず、データ、論理、結論の順に示す
- 「私は思う」「明らかだ」ではなく、「データによると」「証拠は」「情報源によると」と記述する
- 各主要判断に反対材料を添え、読者が比較できるようにする
- 不確かな事項は「不確実」または「データ不足」と明記する
- すべてのSkillでこの原則を適用する

## レポートの言語と文体

- 新規レポートと日本語化済みレポートは日本語で記述する
- 簡潔で直接的な文体を使用する
- データには情報源を付け、重要データは2つ以上の情報源で照合する
- 推定値には「推定」と表示する
- 評価には星1個から5個を使用し、半星は使用しない
- 必要に応じてバフェット、マンガー、段永平、李録の発言を引用する

## GitHub操作

- 標準チェックアウト先：`~/ai-berkshire/`
- 派生版リモート：`https://github.com/Akiya-Kudo/ai-berkshire.git`
- 原版リモート：`https://github.com/xbtlin/ai-berkshire.git`
- コミットメッセージは日本語で、変更内容を明確に記述する
- データ収集途中の一時ファイルはコミットしない
- ユーザーの明示的な依頼なしにpushしない

## 注意事項

- 時価総額は株価と発行済株式数から検算し、公表値と比較する
- 香港ドル、人民元、米ドルなど通貨単位を明記する
- PER、ROEなどは`tools/financial_rigor.py`で厳密に計算する
- レポート完成後は`tools/report_audit.py`による監査を行う
- 日本語化では、中国市場固有の制度や数値を変更せず、言語だけを移行する
