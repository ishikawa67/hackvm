# Hack Jack

書籍『コンピュータシステムの理論と実装』に沿って、Nand2Tetris の Jack Analyzer、Jack Compiler、VM Translator、Hack Assembler を Python で実装する学習用リポジトリです。

## 準備

Python 3 が必要です。以下のコマンドはリポジトリのルートで実行します。VM Translator の依存パッケージをインストールします。

```bash
python3 -m pip install pyparsing
```

## VM Translator

VM ファイルを Hack アセンブリに変換します。算術・論理演算、メモリアクセス（`push`・`pop`）、分岐（`label`・`goto`・`if-goto`）、関数の定義・呼び出し・復帰（`function`・`call`・`return`）に対応しています。

単一ファイルを変換するには、入力の `.vm` ファイルを指定します。この例では `tests/vm_translator/SimpleAdd.asm` が生成されます。

```bash
PYTHONPATH=src python3 -m vm_translator.VMTranslator tests/vm_translator/SimpleAdd.vm
```

ディレクトリを指定すると、直下の `.vm` ファイルを名前順に処理し、`<ディレクトリ名>.asm` にまとめます。出力の先頭に `Sys.init` を呼び出す起動コードを生成するため、入力側に `function Sys.init` の定義が必要です。この例では `tests/vm_translator/StaticsTest/StaticsTest.asm` が生成されます。

```bash
PYTHONPATH=src python3 -m vm_translator.VMTranslator tests/vm_translator/StaticsTest
```

いずれの例でも、同名の出力ファイルがすでにあれば上書きします。

## Jack Analyzer

Jack のソースコードをトークン化し、クラス宣言、サブルーチン、文、式の構文木を XML に出力します。Python から `JackAnalyzer.analyze_file()` に単一の `.jack` ファイルを渡して実行できます。以下の `path/to/Main.jack` は実際の入力ファイルのパスに置き換えてください。

```bash
PYTHONPATH=src python3 - <<'PY'
from jack_analyzer.jack_analyzer import JackAnalyzer

output_path = JackAnalyzer().analyze_file("path/to/Main.jack")
print(output_path)
PY
```

出力は入力と同じディレクトリの `Main.xml` です。同名のファイルがあれば上書きします。

## Jack Compiler

Jack ソースを VM コードに変換します。リポジトリ付属のスクリプトは `projects/11/*/*.jack` を一括でコンパイルし、各入力と同じ場所に同名の `.vm` を生成または上書きします。

```bash
PYTHONPATH=src python3 compile_project11.py
```

## Hack Assembler

Hack アセンブリを1命令につき16ビットの機械語に変換します。ラベルと変数シンボルを解決し、入力と同じディレクトリに同名の `.hack` を生成または上書きします。

```bash
PYTHONPATH=src python3 -m assembler.assembler projects/11/Seven/Seven.asm
```

この例では `projects/11/Seven/Seven.hack` を生成します。CPU Emulator でプログラムを実行する場合は、`Sys.init` や Jack OS の関数など、呼び出し先の定義もアセンブリに含める必要があります。

## テスト

`PYTHONPATH=src` で実装パッケージを検索対象に追加し、テストの開始ディレクトリを個別に指定します。これにより、実装と同名のテストパッケージが import 時に衝突するのを避けられます。

```bash
PYTHONPATH=src python3 -m unittest discover -s tests/jack_analyzer -v
PYTHONPATH=src python3 -m unittest discover -s tests/jack_compiler -v
PYTHONPATH=src python3 -m unittest discover -s tests/vm_translator -v
PYTHONPATH=src python3 -m unittest discover -s tests/assembler -v
```

## ディレクトリ構成

| パス | 内容 |
| --- | --- |
| [src/vm_translator/](src/vm_translator/) | VM 命令の解析と Hack アセンブリの生成 |
| [src/jack_analyzer/](src/jack_analyzer/) | Jack のトークン化、構文解析、XML ファイルの出力 |
| [tests/vm_translator/](tests/vm_translator/) | VM Translator のテストとサンプル VM ファイル |
| [tests/jack_analyzer/](tests/jack_analyzer/) | Jack Analyzer、トークナイザー、構文解析エンジンのテスト |
| [src/jack_compiler/](src/jack_compiler/) | Jack から VM コードへの変換 |
| [src/assembler/](src/assembler/) | Hack アセンブリから機械語への変換 |
| [tests/jack_compiler/](tests/jack_compiler/) | Jack Compiler のテスト |
| [tests/assembler/](tests/assembler/) | Hack Assembler のテスト |
| [projects/11/](projects/11/) | Jack Compiler のサンプルプログラム |

## 参考資料

- [Nand2Tetris Project 7 — Virtual Machine I](https://www.nand2tetris.org/project07)
