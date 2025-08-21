#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
画像4K拡大ツール - テストスクリプト
基本的な機能テストを実行します
"""

import os
import sys
from pathlib import Path
import tempfile
import shutil

# srcディレクトリをパスに追加
sys.path.append(str(Path(__file__).parent / "src"))

def test_single_image():
    """単一画像処理のテスト"""
    print("🧪 単一画像処理テスト開始")
    
    try:
        from image_upscaler import ImageUpscaler
        
        # テスト用の小さな画像を作成
        from PIL import Image, ImageDraw
        
        # テスト画像作成
        test_img = Image.new('RGB', (100, 100), color='blue')
        draw = ImageDraw.Draw(test_img)
        draw.rectangle([20, 20, 80, 80], fill='red')
        
        # 一時ファイルに保存
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
            test_img.save(tmp.name, 'PNG')
            test_input = tmp.name
        
        # 出力ディレクトリ作成
        test_output_dir = Path("test_output")
        test_output_dir.mkdir(exist_ok=True)
        test_output = test_output_dir / "test_4k.png"
        
        # 拡大処理実行
        upscaler = ImageUpscaler(target_size=200, quality=95)
        success = upscaler.upscale_image(test_input, str(test_output))
        
        # 結果確認
        if success and test_output.exists():
            print("✅ 単一画像処理テスト成功")
            
            # 出力画像のサイズ確認
            with Image.open(test_output) as output_img:
                width, height = output_img.size
                print(f"   出力サイズ: {width}x{height}")
                
            return True
        else:
            print("❌ 単一画像処理テスト失敗")
            return False
            
    except Exception as e:
        print(f"❌ 単一画像処理テストでエラー: {e}")
        return False
    finally:
        # 一時ファイル削除
        if 'test_input' in locals():
            os.unlink(test_input)

def test_batch_processing():
    """バッチ処理のテスト"""
    print("🧪 バッチ処理テスト開始")
    
    try:
        from batch_runner import BatchProcessor
        
        # テスト用の小さな画像を複数作成
        test_images_dir = Path("test_images")
        test_images_dir.mkdir(exist_ok=True)
        
        from PIL import Image, ImageDraw
        
        # 3枚のテスト画像を作成
        for i in range(3):
            test_img = Image.new('RGB', (50, 50), color=f'hsl({i*120}, 70%, 50%)')
            draw = ImageDraw.Draw(test_img)
            draw.text((10, 20), f"Test{i+1}", fill='white')
            
            test_file = test_images_dir / f"test_{i+1}.png"
            test_img.save(test_file, 'PNG')
        
        # バッチ処理実行
        processor = BatchProcessor(target_size=100, quality=95, max_files=5)
        success = processor.process_directory(str(test_images_dir), "test_batch_output")
        
        if success:
            print("✅ バッチ処理テスト成功")
            print(f"   成功: {processor.success_count}ファイル")
            print(f"   失敗: {processor.failed_count}ファイル")
            return True
        else:
            print("❌ バッチ処理テスト失敗")
            return False
            
    except Exception as e:
        print(f"❌ バッチ処理テストでエラー: {e}")
        return False

def test_utilities():
    """ユーティリティ関数のテスト"""
    print("🧪 ユーティリティ関数テスト開始")
    
    try:
        from utils import (
            calculate_upscale_dimensions,
            format_file_size,
            calculate_processing_time
        )
        
        # サイズ計算テスト
        new_width, new_height = calculate_upscale_dimensions(100, 50, 200)
        if new_width == 200 and new_height == 100:
            print("✅ サイズ計算テスト成功")
        else:
            print("❌ サイズ計算テスト失敗")
            return False
        
        # ファイルサイズフォーマットテスト
        formatted = format_file_size(1024 * 1024)
        if "MB" in formatted:
            print("✅ ファイルサイズフォーマットテスト成功")
        else:
            print("❌ ファイルサイズフォーマットテスト失敗")
            return False
        
        # 処理時間計算テスト
        time_str = calculate_processing_time(10, 2.0)
        if "秒" in time_str:
            print("✅ 処理時間計算テスト成功")
        else:
            print("❌ 処理時間計算テスト失敗")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ ユーティリティ関数テストでエラー: {e}")
        return False

def cleanup_test_files():
    """テストファイルのクリーンアップ"""
    print("🧹 テストファイルクリーンアップ中...")
    
    test_dirs = ["test_output", "test_images", "test_batch_output"]
    
    for dir_name in test_dirs:
        test_dir = Path(dir_name)
        if test_dir.exists():
            shutil.rmtree(test_dir)
            print(f"   削除: {dir_name}")

def main():
    """メインテスト実行"""
    print("🚀 画像4K拡大ツール - テスト実行")
    print("=" * 50)
    
    # テスト実行
    tests = [
        ("単一画像処理", test_single_image),
        ("バッチ処理", test_batch_processing),
        ("ユーティリティ関数", test_utilities),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}テスト実行中...")
        if test_func():
            passed += 1
        print()
    
    # 結果サマリー
    print("=" * 50)
    print("📊 テスト結果サマリー")
    print("=" * 50)
    print(f"✅ 成功: {passed}/{total}")
    print(f"❌ 失敗: {total - passed}/{total}")
    
    if passed == total:
        print("\n🎉 すべてのテストが成功しました！")
        print("✨ ツールは正常に動作します")
    else:
        print(f"\n⚠️  {total - passed}個のテストが失敗しました")
        print("🔧 問題を確認してください")
    
    # クリーンアップ
    cleanup_test_files()
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
