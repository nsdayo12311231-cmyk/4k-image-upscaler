#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
画像4K拡大ツール - デモンストレーション
ツールの基本的な使用方法を実演します
"""

import os
import sys
from pathlib import Path
import subprocess

def run_command(cmd, description):
    """コマンドを実行して結果を表示"""
    print(f"\n🔧 {description}")
    print(f"コマンド: {' '.join(cmd)}")
    print("-" * 50)
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
        if result.stdout:
            print("出力:")
            print(result.stdout)
        if result.stderr:
            print("エラー:")
            print(result.stderr)
        print(f"終了コード: {result.returncode}")
        return result.returncode == 0
    except Exception as e:
        print(f"実行エラー: {e}")
        return False

def main():
    """メイン関数"""
    print("🚀 画像4K拡大ツール - デモンストレーション")
    print("=" * 60)
    
    # 現在のディレクトリ確認
    current_dir = Path.cwd()
    print(f"現在のディレクトリ: {current_dir}")
    
    # 必要なファイルの存在確認
    required_files = [
        "src/image_upscaler.py",
        "src/batch_runner.py",
        "src/utils.py",
        "requirements.txt"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
    
    if missing_files:
        print("❌ 必要なファイルが見つかりません:")
        for file_path in missing_files:
            print(f"   {file_path}")
        print("\nプロジェクトのセットアップを完了してください")
        return
    
    print("✅ 必要なファイルが確認できました")
    
    # サンプル画像生成
    print("\n🎨 サンプル画像を生成中...")
    sample_cmd = [sys.executable, "src/create_sample_images.py", "--count", "5", "--output", "demo_images"]
    
    if run_command(sample_cmd, "サンプル画像生成"):
        print("✅ サンプル画像生成完了")
    else:
        print("❌ サンプル画像生成失敗")
        return
    
    # 単一画像処理デモ
    if Path("demo_images").exists():
        sample_files = list(Path("demo_images").glob("*.png"))
        if sample_files:
            sample_file = sample_files[0]
            print(f"\n🖼️  単一画像処理デモ: {sample_file.name}")
            
            single_cmd = [
                sys.executable, "src/image_upscaler.py",
                "--input", str(sample_file),
                "--output", "demo_output",
                "--target-size", "200"
            ]
            
            if run_command(single_cmd, "単一画像4K拡大"):
                print("✅ 単一画像処理デモ完了")
            else:
                print("❌ 単一画像処理デモ失敗")
    
    # バッチ処理デモ
    print(f"\n📁 バッチ処理デモ: demo_imagesフォルダ内の画像を一括処理")
    
    batch_cmd = [
        sys.executable, "src/batch_runner.py",
        "--input", "demo_images",
        "--output", "demo_batch_output",
        "--target-size", "200",
        "--max-files", "10"
    ]
    
    if run_command(batch_cmd, "バッチ画像4K拡大"):
        print("✅ バッチ処理デモ完了")
    else:
        print("❌ バッチ処理デモ失敗")
    
    # 結果表示
    print("\n" + "=" * 60)
    print("📊 デモ実行結果")
    print("=" * 60)
    
    # 出力ディレクトリの確認
    output_dirs = ["demo_output", "demo_batch_output"]
    for output_dir in output_dirs:
        if Path(output_dir).exists():
            output_files = list(Path(output_dir).glob("*.png"))
            print(f"📁 {output_dir}: {len(output_files)}ファイル")
            for output_file in output_files[:3]:  # 最初の3ファイルのみ表示
                print(f"   {output_file.name}")
            if len(output_files) > 3:
                print(f"   ... 他{len(output_files) - 3}ファイル")
    
    print("\n🎉 デモンストレーション完了！")
    print("\n💡 実際の使用方法:")
    print("   # 単一画像処理")
    print("   python src/image_upscaler.py --input image.jpg --output output/")
    print("\n   # フォルダ一括処理")
    print("   python src/batch_runner.py --input ./images --output ./4k_output")
    print("\n   # テスト実行")
    print("   python test_tool.py")

if __name__ == "__main__":
    main()
