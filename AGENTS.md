# AI Berkshire Codexガイド

このリポジトリには、投資調査ワークフロー、レポート、共通検証ツールが含まれます。
Claude CodeとCodexの両方との互換性を維持してください。

## プロジェクト構成

- `skills/*.md`：Claude Codeスラッシュコマンドの正本
- `codex-skills/*/SKILL.md`：Codex Skillパッケージ。大半は`skills/*.md`から生成
- `codex-prompts/*.md`：生成されたCodexカスタムプロンプト。Skillを優先し、互換レイヤーとして使用
- `tools/*.py`：両環境で使用する財務検証・データツール
- `reports/`：調査出力
- `scripts/sync-codex-skills.py`：`skills/*.md`からCodex Skillを再生成
- `scripts/install-codex-skills.sh` / `.bat`：Codex Skillをローカルへインストール
- `scripts/install-codex-prompts.sh` / `.bat`：Codexスラッシュプロンプトをローカルへインストール
- `scripts/install-claude-commands.sh` / `.bat`：Claude Codeコマンドをローカルへインストール

## 互換性ルール

- `skills/*.md`をワークフローの正本として扱う
- `skills/`を変更した後は`python3 scripts/sync-codex-skills.py`を実行する
- スラッシュプロンプトの互換性が必要な場合は`python3 scripts/sync-codex-prompts.py`も実行する
- 対応する`skills/*.md`を更新せず、生成済みの`codex-skills/*/SKILL.md`を手動編集しない
- Codex専用Skillは、その旨を明示し、同名の`skills/*.md`を意図せず作成しない
- ツールパスは文書化されたチェックアウト先`~/ai-berkshire/tools/...`との互換性を保つ
- Claude Code向けの動作は`CLAUDE.md`、Codex向けの動作はこのファイルに記載する

## 調査品質ルール

- 調査開始前に`date`を実行し、当日の日付を確認する。その日を最新の株価、時価総額、
  開示資料の基準日とし、レポートのヘッダーにデータ基準日を記載する
- Skillが検証を要求する場合、財務データは独立した2つ以上の情報源で確認する
- 時価総額、バリュエーション、情報源間照合、シナリオ分析には厳密計算ツールを使用する：
  `python3 tools/financial_rigor.py ...`
- 公開可能なレポートとして扱う前に監査ツールを使用する：
  `python3 tools/report_audit.py ...`
- 信頼度の低い結論、不完全なデータ、情報源の不足を明示する
- 本プロジェクトは学習・研究用であり、投資助言ではない

## 日本語化ルール

- 中国語で記載された内容は、まとまりごとに日本語化する
- 中国市場固有の制度、税制、企業、数値、情報源は、翻訳だけを目的とする変更では改変しない
- 数値、日付、銘柄コード、URL、コマンド、ファイル参照を維持する
- `skills/`を日本語化した場合は生成物を同期し、正本と生成物を同じコミットに含める
- 日本語化は機能群またはレポート群ごとにコミットを分ける

## 編集ルール

- 計画した日本語化の対象外にあるレポートは変更しない
- 変更範囲を依頼されたSkill、ツール、スクリプト、文書、または翻訳対象群に限定する
- Skillまたはツールの変更前に、関連する構文・生成チェックを実行する
- 生成済みCodex成果物を変更せず確認する場合は次を実行する：
  `python3 scripts/sync-codex-skills.py --check`
- スラッシュプロンプトも対象なら次を実行する：
  `python3 scripts/sync-codex-prompts.py --check`
