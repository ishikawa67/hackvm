# VM Translator

書籍『コンピュータシステムの理論と実装』の第7章に沿って、Nand2Tetris の VM 命令を Hack アセンブリに変換する Python の学習用プロジェクトです。

## 対応命令

- 算術・論理命令 … `add`、`sub`、`neg`、`eq`、`gt`、`lt`、`and`、`or`、`not`
- メモリアクセス … `local`、`argument`、`this`、`that`、`temp`、`pointer`、`static` の `push`・`pop` と、`push constant`

## 使い方

Python 3 と `pyparsing` が必要です。リポジトリのルートで次のコマンドを実行します。

```bash
python3 -m pip install pyparsing
python3 VMTranslator.py tests/SimpleAdd.vm
```

単一の `.vm` ファイルを指定した場合、出力は入力と同じディレクトリに同じベース名で作られます。この例では `tests/SimpleAdd.asm` が生成され、同名のファイルがあれば上書きされます。

フォルダを指定すると、直下の `.vm` ファイルを名前順に変換し、フォルダ内の `<フォルダ名>.asm` にまとめます。フォルダ入力では、先頭に `Sys.init` を呼び出す起動コードを生成します。入力ファイルのいずれかに `function Sys.init` を定義してください。

```bash
python3 VMTranslator.py path/to/StaticsTest
```

## ファイル構成

| ファイル | 役割 |
| --- | --- |
| `VMTranslator.py` | VM 命令を順に読み取り、変換処理を呼び出す |
| `Parser.py` | 命令の種類、引数、インデックスを取り出す |
| `CodeWriter.py` | 命令に対応する Hack アセンブリを出力する |
| `tests/` | 単体テストとサンプルの VM ファイル |

## テスト

```bash
python3 -m unittest discover -s tests -v
```

## 参考資料

- [Nand2Tetris Project 7 — Virtual Machine I](https://www.nand2tetris.org/project07)
