# skills

複数のリポジトリで共通して使う Claude Code と Codex のスキル集。
各スキルは `skills/<name>/SKILL.md` に置く。

| スキル | 呼び出し | 用途 |
| --- | --- | --- |
| [grill-to-issue](skills/grill-to-issue/SKILL.md) | ユーザーのみ | 既存の issue と PR を一覧で確認したうえで、起票したい issue のスコープと完了条件をインタビューで固め、issue を立てる。設計を詰めることは grill-with-docs に委ねる |
| [grill-with-docs](skills/grill-with-docs/SKILL.md) | ユーザーのみ | issue 番号を受け取り、その issue の計画や設計を徹底的にインタビューし、用語集と ADR を書きながら決定を issue に記録する |
| [plan-from-issue](skills/plan-from-issue/SKILL.md) | ユーザーのみ | issue 番号を受け取り、本文、コメント、コードを読んで、git-convention のコミット単位に沿った実装計画を立て、承認後に issue のコメントに残す。計画を左右する不明点だけを確認する |
| [implement-from-issue](skills/implement-from-issue/SKILL.md) | モデルとユーザー | issue の実装計画に従って実装し、区分に応じたレビューと簡素化を経て PR を出す |
| [issue-autopilot](skills/issue-autopilot/SKILL.md) | ユーザーと、ユーザーが指定した `/loop` | 実装できる issue（ユーザーが立てて `autopilot-ready` ラベルで任せ、実装計画があるか区分が軽微で、親 issue でなく、先行の issue が閉じ、まだ誰も着手していないもの）のうち番号が最も小さいものを sub-agent に実装させて PR を出し、ユーザーが `automerge` ラベルで承認して CI が通ったらマージする。Claude Code の `/loop` で繰り返す |
| [code-review](skills/code-review/SKILL.md) | モデルとユーザー | 変更、PR、ブランチ、パスの正しさを根拠付きでレビューする。`--fix` を指定した場合だけ修正し検証する |
| [simplify](skills/simplify/SKILL.md) | モデルとユーザー | 変更コードを4観点で整理し、振る舞いを保って修正と検証を行う |
| [grilling](skills/grilling/SKILL.md) | モデルとユーザー | 設計ツリーをラウンド単位で質問するインタビューの手順 |
| [domain-modeling](skills/domain-modeling/SKILL.md) | モデルとユーザー | 用語集（CONTEXT.md）と ADR を書く規律と、変わりうる軸に備えて表や契約の形を選ぶ方針 |
| [domain-design](skills/domain-design/SKILL.md) | ユーザーのみ | issue の「決定」を実現する構造をどの設計パターンで組むかをインタビューで詰め、完成した CONTEXT.md の言葉でコードと突き合わせて mermaid で描き、「設計」節に書く。grill-with-docs の後、plan-from-issue の前に任意で使う |
| [doc-convention](skills/doc-convention/SKILL.md) | モデルとユーザー | README と AGENTS.md の分担、同じ事実を複数箇所に書かない、コメントを書く基準 |
| [git-convention](skills/git-convention/SKILL.md) | モデルとユーザー | ブランチ名とコミットメッセージの規約 |
| [github-convention](skills/github-convention/SKILL.md) | モデルとユーザー | issue と PR の書き方、gh コマンドでの本文の渡し方 |
| [workflow-tier](skills/workflow-tier/SKILL.md) | モデルとユーザー | issue を軽微、通常、大型に分け、区分ごとに通す工程を決める |
| [consulting-pptx-skill](skills/consulting-pptx-skill/SKILL.md) | モデルとユーザー | スライド設計規約と機械チェックで HTML のデッキを組み、PDF や編集できる PPTX にする |

`grill-to-issue` で issue を立て、`grill-with-docs` でその issue の設計を詰め、
`plan-from-issue` で実装計画を立て、`implement-from-issue` で計画どおりに実装して PR を出す、
という流れを想定している。
`plan-from-issue` は計画を承認したセッションのまま `implement-from-issue` に進めるので、
計画と実装を同じセッションで続けても、別のセッションに分けてもよい。
実装を `issue-autopilot` に任せるときは、`grill-to-issue` か `plan-from-issue` で issue に `autopilot-ready` ラベルを付ける。
`grill-with-docs` と `plan-from-issue` の間で `domain-design` を使うと、決定を実現する設計パターンを詰め、issue の「設計」節を用語集の言葉で描き直せる。

この流れを全部通すのは区分が大型の issue である。
`grill-to-issue` が issue を軽微、通常、大型に分け、区分に応じて省く工程は `workflow-tier` が決める。

`grill-to-issue`、`grill-with-docs`、`plan-from-issue`、`implement-from-issue`、`issue-autopilot`、`domain-design`、`code-review`、`simplify` は単体では動かない。
入口ごとに、次のスキルを一緒に入れる。
表は、その入口から読み込まれうるスキルをすべて含めた閉じた集合である。

| 入口 | 一緒に入れるスキル |
| --- | --- |
| `grill-to-issue` | `grilling`、`github-convention`、`git-convention`、`workflow-tier` |
| `grill-with-docs` | `grilling`、`doc-convention`、`domain-modeling`、`github-convention`、`git-convention` |
| `plan-from-issue` | `grilling`、`git-convention`、`github-convention`、`doc-convention`、`domain-modeling`、`workflow-tier`、`implement-from-issue`、`code-review`、`simplify` |
| `implement-from-issue` | `git-convention`、`github-convention`、`doc-convention`、`domain-modeling`、`workflow-tier`、`code-review`、`simplify` |
| `issue-autopilot` | `implement-from-issue`、`git-convention`、`github-convention`、`doc-convention`、`domain-modeling`、`workflow-tier`、`code-review`、`simplify` |
| `domain-design` | `grilling`、`doc-convention`、`domain-modeling`、`github-convention`、`git-convention` |
| `code-review` | `doc-convention`、`domain-modeling` |
| `simplify` | `code-review`、`doc-convention`、`domain-modeling` |

`grilling`、`domain-modeling`、`grill-with-docs` は [mattpocock/skills](https://github.com/mattpocock/skills) を
日本語に改訂し、`doc-convention` への依存を加えたもの（原著: MIT License, Copyright (c) 2026 Matt Pocock）。

## consulting-pptx-skill の出典と改変

`consulting-pptx-skill` は [carnot-tech/jinba-consulting-pptx-skill](https://github.com/carnot-tech/jinba-consulting-pptx-skill) の、MIT License で公開されていた最後の版（コミット `1d62cd1`）を改変したもの（原著: MIT License, Copyright (c) 2026 Carnot AI Inc.）。
Carnot AI Inc. の公式版ではなく、改変版についての問い合わせは原著ではなくこのリポジトリの issue で受ける。
商標の扱いは同梱の [TRADEMARK.md](skills/consulting-pptx-skill/TRADEMARK.md) に従い、Jinba と Carnot を名前に含めない。
原著はその後 PolyForm Noncommercial 1.0.0 に変わったため、`1d62cd1` より後の版は取り込まない。

原著から変えた点は次のとおり。

- Codex 向けの `agents/openai.yaml` を足した
- スキルの README の冒頭に、改変版であることを書いた
- Google スライドに取り込むと表の罫線が消えるのを防ぐ `scripts/fix_borders.py` とそのテストを足し、SKILL.md の PPTX の節で使い方を案内した
- 顧客に出す資料の規約（Jinba に触れない、制作クレジットを置かない、`local/templates/` に自組織の資料があればそれに組み、無ければ配色はネイビーを既定にする）を `local/slide-rules.local.md` に置き、`.gitignore` から外して配るようにした

使う前に、入れた先のスキルのディレクトリで、スキルの README の「セットアップ」の手順2と手順3を行う。
手順1の clone は原著の最新版を入れるので行わない。

## インストール

[skills CLI](https://skills.sh/) を使う。

```bash
# 現在のプロジェクトに全部入れる
npx skills add yamaga-shu/skills --skill '*' --agent claude-code codex

# 全プロジェクトで使う（ユーザーレベル）
npx skills add yamaga-shu/skills --skill '*' --agent claude-code codex -g

# 一部だけ入れる
npx skills add yamaga-shu/skills --skill doc-convention --agent claude-code codex
```

必要なエージェントだけを `--agent` に指定してもよい。
CLI の symlink モードでは `.agents/skills/` に実体を置き、Claude Code からも同じファイルを参照する。
更新は `npx skills update` で行う。

CLI を使わない場合、Codex には `skills/<name>` を `.agents/skills/<name>`（プロジェクト）
または `~/.agents/skills/<name>`（ユーザー）に置く。
Claude Code には `.claude/skills/<name>` または `~/.claude/skills/<name>` から同じ実体へのシンボリックリンクを置く。
既に `.claude/skills/` に実体があるプロジェクトは、未作成の `.agents/skills` を `../.claude/skills` へのリンクにしてもよい。
既存のファイルやディレクトリは上書きしない。
[Codex のスキル探索](https://developers.openai.com/codex/skills/) はシンボリックリンクに対応している。

## 呼び出し方

Claude Code では `/plan-from-issue 123`、Codex では `$plan-from-issue 123` のように指定する。
`issue-autopilot` は Claude Code では `/loop 5m /issue-autopilot` で繰り返す。
PR の承認もスキルに任せるときは `/loop 5m /issue-autopilot --auto-approve` とする。
Codex では一回の呼び出しで一巡だけ行う。
本文にある「スキルを読み込む」は、そのスキルの指示を読むことを指す。
Claude Code では Skill ツールを使い、Codex ではインストール先の `SKILL.md` を読む。
依存スキルへの相対リンクは、同じスキル配置先に入れたディレクトリを参照する。

呼び出し制限は、Claude Code の `disable-model-invocation` と Codex の `agents/openai.yaml` の
`policy.allow_implicit_invocation` で指定している。
`issue-autopilot` は Claude Code では `/loop` がモデルを通して呼ぶので `disable-model-invocation` を付けず、使う条件を description に書いている。

`/code-review --fix` または `$code-review --fix` で修正を含むレビューを行う。
通常のレビューは投稿や修正をしない。
`/simplify` または `$simplify` は整理と検証を行う。
対象と引数の詳細は各 SKILL.md を参照する。

PR 前の実行順序と検証条件は [implement-from-issue](skills/implement-from-issue/SKILL.md#pr-前のレビューと整理) を参照する。

## レビュー用スキルの出典

`code-review` と `simplify` は、[Claude Code の公開仕様](https://code.claude.com/docs/en/commands) と [公式 plugin](https://github.com/anthropics/claude-plugins-official) を基に独自に記述したスキルである。
公開プロンプトのコピーや翻訳、非公開実装の流用は行っていない。
調査した版、公式との差異、ライセンスの記録は [Issue #6](https://github.com/yamaga-shu/skills/issues/6) を参照する。

Claude Code ではローカルの同名スキルが bundled command を置き換える。
公式 `/review` の別名は、このローカルの `code-review` を呼ばない。

## リポジトリ固有の設定

スキルは用語集や ADR の置き場所、ブランチ名の形式やコミットメッセージの言語、issue の分割の基準行数に既定値を持つ。
リポジトリで変える場合は、ルートの AGENTS.md に書く。AGENTS.md が無いリポジトリでは、ルートの CLAUDE.md に書く。
書き方は doc-convention の「正本の表」、git-convention と github-convention の「前提」を参照。
issue の分割の基準行数は、`grill-to-issue` と `plan-from-issue` の引数 `--max-lines <行数>` でその回だけ変えることもでき、引数が AGENTS.md より優先する。
既定ブランチは git-convention の手順で検出するので設定しない。

スキルは AGENTS.md を明示的に読み、無ければ CLAUDE.md を読むので、エージェントがどちらも自動で読み込まなくても上書きは効く。
両方があるリポジトリでは AGENTS.md だけを読む。
