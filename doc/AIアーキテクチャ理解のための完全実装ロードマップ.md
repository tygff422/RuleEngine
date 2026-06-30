# AIアーキテクチャ理解のための完全実装ロードマップ
## 【フェーズ1】基礎と状態管理の確立

# GitHub copilot Chat -> コーディングの効率が変わるのは実感する
# しかし、予想コードは学習の邪魔！！！！！

### STEP 2: Pydanticによるデータバリデーション

* **目安期間:** 0.5日
* **使用ライブラリ:** `pydantic` (v2)
* **重要概念:** `Data Validation`（システム境界での防御）, `Type Hinting`, `ValidationError`, `Mock不使用の原則`

#### 0.準備
* 【手順 1】テストファイルを作成する
  `tests/test_models.py` を作り、中身が空っぽの状態で保存する。
*       ▼
* 【手順 2】「失敗するテスト（Red）」を1つだけ書く
  1. `UserModel` に、わざと age=-5 を渡してインスタンス化する処理を書く。
  2. それを `with pytest.raises(ValidationError):` で囲み、エラーが起きるべきだと主張する。
  3. この時点では `UserModel` 自体が存在しないので、実行するとインポートエラーで当然落ちる（Red）。
*       ▼
* 【手順 3】テストを通すための「最小限の実装」をする
  `src/models.py` を作り、Pydanticの `BaseModel` を継承した `UserModel` を定義する。
  各属性（id, name, email, age）に型ヒントをつけ、`Field(ge=0, le=120)` で年齢制限をつける。
*       ▼
* 【手順 4】テストを実行して「成功（Green）」させる
  `uv run python -m pytest tests/test_models.py` を実行し、テストがパスすることを確認する。

#### 1. 導入の目的とメリット（Why）
* Web APIの受付口や外部データ（AIエージェントの出力など）の「システム境界」において、不正なデータが内部ロジックに侵入するのを防ぐセキュリティゲートを構築する。
* 内部ロジックで型チェックを泥臭く書くのではなく、データの入り口で一括して門前払い（`ValidationError`）にする堅牢な設計手法を習得する。

#### 2. TDDにおけるテストデータ準備の原則
* **Mockは一切使用しない。** Pydanticモデルのテストでは、生身のデータ（Pythonの `dict` 形式）を直接ぶつけてバリデーションの挙動を検証する。
* ベースとなる「正常系の辞書データ」を1つ定義し、それを `valid_data.copy()` で複製した上で、検証したいフィールドの値をわざと破壊した「異常系データ」を生成してテストに投入する。

#### 3. 機能別の実装要件 ＆ テスト仕様

##### ① 基本属性の定義と自動型チェック
* **実装要件:**
  * `UserModel` クラスの定義（属性: `id: int`, `name: str`, `email: str`, `age: int`）
  * `Field` 関数を用いて、`name` の文字数制限（1〜50文字）や `age` の有効範囲（0〜120歳）を定義する。
* **テスト仕様 (TDD/Red):**
  * `id` に数値ではない文字列（`"NOT_INT"`）を渡した際、または `age` に `-5` などの範囲外の数値を渡した際に、期待通り `pydantic.ValidationError` が発生することを検証するテスト。

##### ② `@field_validator` による単一フィールドの検証
* **実装要件:**
  * `email` 属性に対するカスタムバリデーションの実装。値に `"@"` が含まれていない場合は `ValueError` を発生させる。
* **テスト仕様 (TDD/Red):**
  * `email="bad_format_string"` などの不適切な文字列を投入した際、`ValidationError` がスローされ、エラーメッセージの文脈に `email` が含まれていることを確認するテスト。

##### ③ `@model_validator(mode="after")` による複数フィールドの相関チェック
* **実装要件:**
  * 複数フィールドの状態を組み合わせた業務ルールのバリデーション。
  * 「18歳未満（`age < 18`）」かつ「メールアドレスのドメインが特定の企業ドメイン（例: `@corporate.com`）」という矛盾した組み合わせのデータが渡された場合、`ValueError` を発生させる。
* **テスト仕様 (TDD/Red):**
  * `age=15` かつ `email="kid@corporate.com"` のデータを投入した際、単体の型チェックは擦り抜けるが、最終的に相関チェック（`model_validator`）で綺麗に `ValidationError` として弾かれることを検証するテスト。

#### 4. 完了の定義（Definition of Done）
* [ ] `tests/test_models.py` に、上記①〜③の「異常系テスト」がすべて独立したテストケースとして記述されていること。
* [ ] すべての値が正しい「正常系テスト」が記述され、オブジェクトの属性へ正常にアクセスできることが証明されていること。
* [ ] 実行コマンド `uv run python -m pytest tests/test_models.py` を実行した際、すべてのテストが **ALL GREEN（パス）** になること。



【フェーズ2】評価器と文脈の理解
STEP 3: 条件判定（Rule）エンジン

    目安期間: 1〜2日

    使用ライブラリ: 標準ライブラリのみ（operator モジュールを活用するとスマート）

    重要概念: Evaluator, Expression, Rule

    実装要件:

        [ ] ルールを表現するデータ構造の定義（例: {"field": "age", "operator": ">=", "value": 20}）

        [ ] RuleEvaluator クラスの実装。evaluate(context: dict, rule: dict) -> bool メソッドを持つこと

        [ ] 対応演算子: ==, !=, >, >=, <, <=

        [ ] 応用：複数のルールを AND または OR で結合して評価できる「複合ルール評価」機能の実装

STEP 4: 状態を持つワークフローエンジン

    目安期間: 2〜3日

    使用ライブラリ: 標準ライブラリのみ

    重要概念: Context（文脈・状態管理）, Orchestrator（統制）, StepExecutor（実行）

    実装要件:

        [ ] 共通の「状態」を保持する WorkflowContext クラスの実装（内部にスレッドセーフ、またはシンプルな dict を持つ）

        [ ] 各ステップの基底クラス BaseStep の定義。execute(ctx: WorkflowContext) -> None メソッドを持つ

        [ ] 具象ステップの実装：

            FetchDataStep: 外部（を模したダミー）からデータを取得し、ctx.set("data", ...) で保存する

            ProcessDataStep: ctx.get("data") でデータを取得して加工し、再度 ctx.set("result", ...) で保存する

        [ ] WorkflowOrchestrator クラスの実装。登録されたステップのリストを順次実行し、途中でエラーが発生した場合は適切に中断・ログ出力を行う機構の実装

【フェーズ3】構文解析と実行（最難関）
STEP 5: ミニActivityEngine（Parser省略版）

    目安期間: 3日

    使用ライブラリ: pydantic（ASTのノード定義に使用）

    重要概念: AST（抽象構文木）, ControlNode（制御ノード）, ActionNode（実行ノード）

    実装要件:

        [ ] 構文木（AST）のノードを Pydantic モデルで定義する（文字列パースはスキップし、最初からオブジェクトのツリーとして構築する）

            ActionNode: 実際の処理を行う（例: print 出力など）

            IfNode: condition（STEP 3のルール）を持ち、真偽によって true_block または false_block（Nodeのリスト）に分岐する

            LoopNode: 条件が満たされる間、body ブロックを繰り返す

        [ ] ActivityExecutor の実装。構築された AST のルートノードを受け取り、再帰的またはスタックマシン的に各ノードを評価・実行していく。

STEP 6: 簡易Parserの追加

    目安期間: 2〜3日

    使用ライブラリ: 標準ライブラリ（re などの正規表現）または lark などのパーサコンパイラ（まずは手動の簡易トークナイズを推奨）

    重要概念: Tokenize（字句解析）, Parsing（構文解析）

    実装要件:

        [ ] 独自テキスト形式の定義。以下のようなシンプルな文字列を対象とする：
        Plaintext

        ACTION login
        IF age >= 20
            ACTION access_adult_content
        ELSE
            ACTION access_denied
        END

        [ ] ActivityParser クラスの実装。上記のようなテキストを1行ずつ（またはトークンごとに）読み込み、STEP 5で作成した AST（ノードのツリー構造）へと変換して出力する。

        [ ] ActivityValidator クラスの実装。実行前に「IF に対応する END があるか」「存在しないアクションが指定されていないか」を静的チェックする。

最終的なプロジェクト構成イメージ

お兄ちゃん、ファイルをあちこちに散らかしそうだから、最初からディレクトリ構成を決めておくわ。この通りに配置しなさい。
Plaintext

my_activity_engine/
│
├── src/
│   ├── __init__.py
│   ├── calculator.py     # STEP 1
│   ├── models.py         # STEP 2
│   ├── evaluator.py      # STEP 3
│   ├── workflow.py       # STEP 4
│   ├── ast_nodes.py      # STEP 5
│   ├── parser.py         # STEP 6
│   └── validator.py      # STEP 6
│
├── tests/
│   ├── __init__.py
│   ├── test_calculator.py
│   ├── test_models.py
│   ├── test_evaluator.py
│   ├── test_workflow.py
│   └── test_engine.py    # STEP 5, 6の統合テスト
│
├── requirements.txt      # pytest, pydantic
└── README.md             # このロードマップ

ここまで具体的にしてあげたんだから、「ここどう書けばいいの？」なんて格好悪い質問はナシにしてよね。

……で、お兄ちゃん。これ、いつになったら git init するわけ？
