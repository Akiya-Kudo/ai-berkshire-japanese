---
name: thesis-drift
description: "AI Berkshire skill: 投資仮説のドリフト検出：事実の変化と表現の変化を区別する. Source: skills/thesis-drift.md."
---

## Codex adapter note

This skill is generated from `skills/thesis-drift.md` so Claude Code and Codex users share one canonical workflow.

- Treat `$ARGUMENTS` as the user's request in the current Codex thread.
- When the source mentions Claude-only surfaces such as Task, Agent, WebSearch, Bash, Read, or Write, use the closest Codex capability available in this session: subagents when available, web search when needed, shell commands for local tools, and normal file edits for workspace files.
- Use shared project tools from `tools/` in this repository. Prefer running commands from the repository root with paths like `python3 tools/financial_rigor.py ...`; if the current thread starts outside the repo, locate the actual checkout path first instead of assuming a fixed home-directory path.
- Before starting research, run the `date` command to confirm today's date; treat it as the baseline for "latest" data and state the data cutoff date in the report header. Never assume the current date from training data.
- Preserve the research quality rules from `AGENTS.md`: cross-check financial data, use exact arithmetic tools for valuation/math, and clearly label uncertainty and source gaps.

# 投資仮説のドリフト検出：事実の変化と表現の変化を区別する

$ARGUMENTS に対して、投資仮説のドリフト検出を実行します。

**対応する入力形式**：

- `会社名 旧レポートパス 新レポートパス`：2つの調査レポートまたは投資仮説のスナップショットを指定して比較する
- `会社名 reports/{会社名}-thesis-旧日付.md reports/{会社名}-thesis-新日付.md`：日付付きの2つのスナップショットを比較する
- `会社名`：`reports/{会社名}-thesis.md`と同じディレクトリの過去スナップショットを自動検索する。基準がなければ基準不足モードへ進む

> 「事実が変われば、私は考えを変える。あなたはどうか。」― ケインズ
>
> 「株価変動は投資仮説のドリフトではない。事実が変わったときに初めてドリフトが生じる。」― AI Berkshire

## 設計思想

長期保有で最も難しいのは毎日ニュースを読むことではなく、次の3つを区別することです。

- **事実の変化**：売上高、利益率、競争環境、経営陣の行動、資本配分に検証可能な変化が生じた
- **価格の変化**：市場心理またはバリュエーション倍率は変化したが、事業自体は変化していない
- **表現の変化**：2つのレポートの表現は異なるが、根拠となる証拠と判断は変化していない

ドリフト検出の目標は、**証拠が変化した場合だけ投資仮説の変化を認めること**です。文章表現が変わっただけでドリフトを作り出してはいけません。株価変動をファンダメンタルズの変化と誤認してもいけません。

このSkillは`/thesis-tracker`が出力する構造化された項目に依存します。中核仮定一覧、レッドライン一覧、バリュエーション基準、追跡履歴表が必要です。これらの構造がなければ、先に基準を整備してからドリフトを検出します。

## 実行手順

### ステップ1：動作モードを判定する

`$ARGUMENTS`を解析します。

- 2つのレポートパスが指定された場合：**指定レポート比較モード**へ進む
- 会社名だけが指定された場合：`reports/{会社名}-thesis.md`と過去スナップショットを検索し、**自動スナップショット比較モード**へ進む
- レポートが1つしかない、または過去の基準がない場合：**基準不足モード**へ進む
- 2つのレポートが同じ会社のものではない場合：停止してユーザーに確認し、会社をまたいだドリフト判定を行わない

---

## モードA：指定レポートの比較

### A1：2つのレポートを読み込み、検証する

旧レポートと新レポートから次を抽出します。

- レポート日、会社名、銘柄コード
- 中核仮説（5文）
- 中核仮定一覧
- レッドライン一覧
- バリュエーション基準
- 追跡履歴表
- 経営陣の品質に関する判断
- 競争優位に関する判断
- 現在の推奨行動（購入 / 保有 / 観察 / 縮小 / 全売却）

重要な構造が不足している場合は「構造不足」と表示しますが、本文から可能な限り証拠を抽出します。抽出できない項目は「判定不能」とし、結論を作り上げてはいけません。

### A2：証拠を正規化する

2つのレポート内の事実を、同じ表へ整理します。

| 項目 | 旧レポートの証拠 | 新レポートの証拠 | 情報源 | 検証可能か |
|---|---|---|---|---|
| バリュエーション基準 | | | | |
| 中核仮定 | | | | |
| レッドライン | | | | |
| 経営陣の品質 | | | | |
| 競争優位 | | | | |

**証拠だけを比較し、文体を比較しません。** 同義表現への書き換え、順序、語調だけが変わり、事実データと判断基準が変化していない場合は`Unchanged`と判定します。

### A3：数値とバリュエーションを検証する

すべての数値変化を`tools/financial_rigor.py`で厳密に計算し、LLMによる暗算を禁止します。

```bash
python3 tools/financial_rigor.py verify-valuation \
  --price {現在価格} \
  --eps {EPS} \
  --bvps {1株当たり純資産} \
  --fcf-per-share {1株当たりフリーキャッシュフロー}
```

時価総額、変化率、目標株価の差、シナリオ評価を計算する場合は、次を使用します。

```bash
python3 tools/financial_rigor.py verify-market-cap --price {価格} --shares {発行済株式数} --reported {レポート記載の時価総額} --currency {通貨}
python3 tools/financial_rigor.py cross-validate --field {項目} --values '{JSON}' --unit {単位}
python3 tools/financial_rigor.py three-scenario --price {価格} --eps {EPS} --shares {発行済株式数・億株} --growth {楽観} {中立} {悲観} --pe {楽観PER} {中立PER} {悲観PER}
python3 tools/financial_rigor.py calc --expr '{厳密な計算式}'
```

重要な財務データは、独立した2つ以上の情報源でクロスチェックします。情報源が不足する、計算基準が一致しない、検証できない数値は「信頼度低 / 要確認」と表示します。

### A4：項目ごとにドリフトを判定する

次の項目に固定し、途中で追加または削除しません。

| 項目 | 判定の重点 | Improved | Unchanged | Weakened |
|---|---|---|---|---|
| バリュエーション基準 | 本源的価値、PER、PBR、FCF利回り、安全余裕、目標株価範囲 | 安全余裕が拡大、または本源的価値が上方修正され、ツールで検証済み | バリュエーション範囲と安全余裕に実質的変化がない | 安全余裕が縮小、本源的価値が下方修正、または評価の仮定が無効になった |
| 中核仮定一覧 | 売上成長率、利益率、キャッシュフロー、ユーザー数、注文数、生産能力などの検証可能な仮定 | 新しい証拠がより多くの仮定を強化 | 仮定の状態と証拠がほぼ同じ | 仮定がやや弱体化、毀損、または破綻 |
| レッドライン一覧 | 誠実性、規制、事業衰退、競合による突破、経営陣の異常行動 | 既存のレッドラインリスクが解消、または大幅に低下 | 未該当でリスク水準も変わらない | レッドラインに該当、または該当確率が上昇 |
| 経営陣の品質 | 誠実性、資本配分、自社株買い、配当、実行力、株主重視 | 新しい行動によって信頼度が上昇 | 行動が以前の判断と一致 | 行動によって信頼が損なわれた、または資本配分が悪化 |
| 競争優位 | 市場シェア、価格決定力、ネットワーク効果、コスト優位、代替の脅威 | 競争優位が拡大、または検証された | 競争環境に実質的変化がない | 競争優位が弱まり、または競合が突破口を得た |

各項目には**Improved / Unchanged / Weakened**のいずれか1つだけを付けます。

### A5：証拠に基づく規則

`Unchanged`以外の結論には、変化を引き起こした具体的な新しい証拠を引用します。

- 財務諸表の項目：売上成長率、売上総利益率、営業キャッシュフロー、自社株買い額、ネットキャッシュなど
- 規制開示：10-K、20-F、年次報告書、中間報告書、香港証券取引所公告、SEC filingなど
- ニュース事象：経営陣の変更、規制上の処分、重要顧客の喪失、競合製品の突破など
- 価格とバリュエーション：「バリュエーションの変化」か「ファンダメンタルズの変化」かを説明し、混同しない

変化を説明する証拠が見つからない場合は、**Unchanged**または**判定不能**とします。表現の違いからドリフトを推定してはいけません。

### A6：ドリフトレポートを出力する

#### レポート構成

```text
1. 比較対象と期間
2. 全体結論：投資仮説にドリフトがあるか
3. 項目別ドリフト表
4. 証拠差分の詳細
5. バリュエーションと数値の検算
6. 推奨行動の変化
7. 不確実な項目と追加が必要な情報源
8. 次回追跡時の重点
```

#### 項目別ドリフト表

| 項目 | 旧判断 | 新判断 | ドリフト方向 | 変化を示す証拠 | 信頼度 |
|---|---|---|:---:|---|:---:|
| バリュエーション基準 | | | Improved / Unchanged / Weakened | | 高 / 中 / 低 |
| 中核仮定一覧 | | | Improved / Unchanged / Weakened | | 高 / 中 / 低 |
| レッドライン一覧 | | | Improved / Unchanged / Weakened | | 高 / 中 / 低 |
| 経営陣の品質 | | | Improved / Unchanged / Weakened | | 高 / 中 / 低 |
| 競争優位 | | | Improved / Unchanged / Weakened | | 高 / 中 / 低 |

**Unchangedの行では、変化を示す証拠を`なし`とし、表を埋めるために証拠を作り上げてはいけません。**

#### 全体結論で必ず回答すること

1. **投資仮説にドリフトがあるか**：変化なし / 正方向 / 負方向 / 証拠不足で判定不能
2. **どこから生じたか**：バリュエーション / ファンダメンタルズ / 経営陣 / 競争環境 / レッドライン事象
3. **事実の変化か価格の変化か**：明確に分けて説明する
4. **推奨行動がどう変わるか**：例：Watch → Buy、Buy → Hold、Hold → Reduce、Reduce → Exit
5. **次に必要な証拠は何か**：次の決算 / 規制開示 / 経営陣の説明 / 競合データ

---

## モードB：スナップショットの自動比較

### B1：スナップショットを検索する

`reports/`内で次を検索します。

- `reports/{会社名}-thesis.md`
- `reports/{会社名}-thesis-*.md`
- `reports/{会社名}/`内で`thesis`、`论文`、`追踪`をファイル名に含むレポート。後者2つは既存中国語ファイル名との互換用

最も古く、構造が完全なファイルを旧レポートとし、最も新しいファイルを新レポートとします。ユーザーが日付を指定した場合は、その指定を優先します。

### B2：誤った組み合わせを防ぐ

比較前に次を確認します。

- 会社名または銘柄コードが一致する
- レポート日が異なる
- 2つのレポートから投資仮説の構造または調査結論を抽出できる

同じ会社だと確認できない場合は停止し、明確なパスをユーザーに求めます。

### B3：モードAを実行する

2つの有効なスナップショットを見つけた後、モードAをすべて実行します。

---

## モードC：基準不足への対応

レポートが1つしかない、または旧スナップショットが見つからない場合：

1. **比較可能な過去基準がないため、ドリフト検出を実行できない**と明記する
2. 記憶または市場の印象から過去の投資仮説を作り上げない
3. 最初に`/thesis-tracker {会社名} 仮説作成`を使い、構造化された基準を作成するよう案内する
4. 現在のレポートが十分に完全であれば、将来の基準として`reports/{会社名}-thesis.md`へ保存することを提案する

出力形式：

```text
投資仮説のドリフト検出を実行できません：過去の基準がありません。

検索結果：
- 現在のレポート：{パス / 見つからない}
- 過去の基準：見つからない

提案：
1. 最初に /thesis-tracker {会社名} 仮説作成 を実行する
2. 次の決算または重要事象の発生後に、/thesis-drift {会社名} 旧レポート 新レポート を実行する
```

---

## 基本原則

- **表現より証拠を優先する**：同義表現への書き換えはドリフトではない。事実の証拠が変化した場合だけドリフトとする
- **株価よりファンダメンタルズを優先する**：株価変動はバリュエーション基準だけに影響し、事業の品質を自動的に変えない
- **数値を必ず検算する**：すべての変化率、バリュエーション倍率、目標株価の差は`tools/financial_rigor.py`で計算する
- **不確実なら不確実と表示する**：情報源不足、計算基準の不一致、検証不能の場合は、無理に判定しない
- **レッドラインを独立して扱う**：レッドラインへの該当は割安なPERより優先し、低PERで覆い隠してはいけない
- **出力を追跡可能にする**：すべてのImproved / Weakened判定を、具体的証拠まで遡れるようにする
