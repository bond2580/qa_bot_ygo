"""Claude APIモデル比較テストスクリプト。

Excelファイルから質問を読み込み、Haiku / Sonnet / Opus の3モデルに回答させ、
結果を新しいExcelファイルに出力する。

使い方:
    python scripts/test_api.py questions.xlsx
    python scripts/test_api.py questions.xlsx --output results.xlsx

入力Excelフォーマット:
    A列: 1行目がヘッダー（例: 「質問」）、2行目以降に質問内容

出力Excelフォーマット:
    質問 / Haiku回答 / Sonnet回答 / Opus回答

前提:
    - ANTHROPIC_API_KEY が .env または環境変数に設定済みであること
    - pip install anthropic openpyxl python-dotenv
"""

import argparse
import os
import sys
import time

import anthropic
import openpyxl
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

MODELS = {
    "Haiku": "claude-haiku-4-5-20251001",
    "Sonnet": "claude-sonnet-4-6",
    "Opus": "claude-opus-4-6",
}

SYSTEM_PROMPT = (
    "あなたは遊戯王オフィシャルカードゲーム（OCG）の専門家です。"
    "カード情報・ルール・裁定について正確に回答してください。"
    "遊戯王に関係ない質問には応答しないでください。"
    "回答は簡潔にまとめ、アニメでの活躍・環境での使用歴などの余談は省いてください。"
    "日本語で回答してください。"
)


def load_questions(path: str) -> list[str]:
    """ExcelのA列から質問を読み込む（1行目はヘッダーとしてスキップ）。"""
    wb = openpyxl.load_workbook(path)
    ws = wb.active
    questions = []
    for row in ws.iter_rows(min_row=2, min_col=1, max_col=1, values_only=True):
        value = row[0]
        if value is not None and str(value).strip():
            questions.append(str(value).strip())
    return questions


def ask(client: anthropic.Anthropic, model: str, question: str) -> str:
    """指定モデルに質問して回答テキストを返す。"""
    try:
        message = client.messages.create(
            model=model,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": question}],
        )
        return message.content[0].text
    except anthropic.APIConnectionError:
        return "[エラー] APIに接続できませんでした。"
    except anthropic.AuthenticationError:
        return "[エラー] APIキーが無効です。"
    except anthropic.APIStatusError as e:
        return f"[エラー] APIエラー ({e.status_code})"


def build_output_path(input_path: str) -> str:
    base, ext = os.path.splitext(input_path)
    return f"{base}_results{ext}"


def main():
    parser = argparse.ArgumentParser(description="Claude APIモデル比較テスト")
    parser.add_argument("input", help="質問が入力されたExcelファイルのパス")
    parser.add_argument(
        "--output", help="結果を保存するExcelファイルのパス（省略時は入力ファイル名_results.xlsx）"
    )
    args = parser.parse_args()

    if not ANTHROPIC_API_KEY:
        print("エラー: ANTHROPIC_API_KEY が設定されていません。.env を確認してください。")
        sys.exit(1)

    if not os.path.exists(args.input):
        print(f"エラー: 入力ファイルが見つかりません: {args.input}")
        sys.exit(1)

    output_path = args.output or build_output_path(args.input)

    print(f"質問を読み込み中: {args.input}")
    questions = load_questions(args.input)
    if not questions:
        print("エラー: 質問が見つかりませんでした。A列の2行目以降に質問を入力してください。")
        sys.exit(1)
    print(f"{len(questions)} 件の質問を読み込みました。")

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    # 出力Excelを準備
    wb_out = openpyxl.Workbook()
    ws_out = wb_out.active
    ws_out.title = "結果"
    headers = ["質問"] + [f"{name}回答" for name in MODELS]
    ws_out.append(headers)

    total = len(questions)
    for i, question in enumerate(questions, start=1):
        print(f"\n[{i}/{total}] {question[:50]}{'...' if len(question) > 50 else ''}")
        row = [question]

        for model_name, model_id in MODELS.items():
            print(f"  → {model_name} に問い合わせ中...", end="", flush=True)
            answer = ask(client, model_id, question)
            row.append(answer)
            print(f" 完了 ({len(answer)} 文字)")
            time.sleep(0.5)  # レート制限対策

        ws_out.append(row)

    # 列幅を調整
    ws_out.column_dimensions["A"].width = 40
    for col_letter in ["B", "C", "D"]:
        ws_out.column_dimensions[col_letter].width = 60

    # セルの折り返し設定
    for row in ws_out.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = openpyxl.styles.Alignment(wrap_text=True, vertical="top")

    wb_out.save(output_path)
    print(f"\n完了。結果を保存しました: {output_path}")


if __name__ == "__main__":
    main()
