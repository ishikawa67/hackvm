from pathlib import Path

from jack_analyzer.jack_tokenizer import JackTokenizer
from jack_analyzer.compilation_engine import CompilationEngine

class JackAnalyzer:

    def analyze_file(self, input_path):
        input_path = Path(input_path)

        # Jackソースコードを読み込む
        source = input_path.read_text(encoding="utf-8")

        # トークン化
        tokenizer = JackTokenizer(source)

        # 構文解析してXMLを生成
        engine = CompilationEngine(tokenizer)
        xml = engine.compile_class()

        # 入力ファイルと同じディレクトリにXMLを出力
        output_path = input_path.with_suffix(".xml")
        output_path.write_text(xml, encoding="utf-8")

        return output_path


