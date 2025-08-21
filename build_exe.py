#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyInstaller実行ファイル作成スクリプト
画像4K拡大ツールをスタンドアロン実行ファイルに変換します
"""

import os
import subprocess
import sys
from pathlib import Path

def build_executable():
    """実行ファイルをビルド"""
    
    print("🔨 PyInstaller実行ファイル作成開始")
    
    # 必要なパッケージのインストール
    try:
        import PyInstaller
        print("✅ PyInstaller は既にインストールされています")
    except ImportError:
        print("📦 PyInstaller をインストール中...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
    
    # ビルドコマンド
    build_commands = [
        # 単一画像処理ツール
        [
            "pyinstaller",
            "--onefile",
            "--windowed",
            "--name=image_upscaler",
            "--add-data=src;src",
            "src/image_upscaler.py"
        ],
        
        # バッチ処理ツール
        [
            "pyinstaller",
            "--onefile",
            "--console",
            "--name=batch_runner",
            "--add-data=src;src",
            "src/batch_runner.py"
        ]
    ]
    
    # ビルド実行
    for i, cmd in enumerate(build_commands):
        print(f"\n🔨 ビルド {i+1}/2: {' '.join(cmd[3:])}")
        try:
            subprocess.run(cmd, check=True)
            print(f"✅ ビルド成功: {cmd[3]}")
        except subprocess.CalledProcessError as e:
            print(f"❌ ビルド失敗: {e}")
            return False
    
    print("\n🎉 実行ファイル作成完了！")
    print("📁 出力先: dist/ フォルダ")
    print("\n💡 使用方法:")
    print("   ./dist/image_upscaler.exe --input image.jpg")
    print("   ./dist/batch_runner.exe --input ./images")
    
    return True

def main():
    """メイン関数"""
    print("画像4K拡大ツール - 実行ファイル作成")
    print("=" * 50)
    
    # 現在のディレクトリ確認
    current_dir = Path.cwd()
    print(f"現在のディレクトリ: {current_dir}")
    
    # srcディレクトリの存在確認
    if not (current_dir / "src").exists():
        print("❌ srcディレクトリが見つかりません")
        print("このスクリプトはプロジェクトルートで実行してください")
        return
    
    # ビルド実行
    success = build_executable()
    
    if success:
        print("\n✨ ビルドが正常に完了しました！")
    else:
        print("\n💥 ビルドでエラーが発生しました")

if __name__ == "__main__":
    main()
