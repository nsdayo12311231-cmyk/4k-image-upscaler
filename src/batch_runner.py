#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
画像4K拡大ツール - バッチ処理
最大500枚の画像を一括処理し、進捗とエラーを管理します
"""

import os
import csv
import time
from pathlib import Path
from typing import List, Dict, Tuple
import argparse
import logging
from tqdm import tqdm
import sys

# 相対インポート
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from image_upscaler import ImageUpscaler

# ログ設定
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BatchProcessor:
    """バッチ画像処理クラス"""
    
    def __init__(self, target_size: int = 3840, quality: int = 95, max_files: int = 500):
        """
        初期化
        
        Args:
            target_size (int): 目標サイズ（長辺）
            quality (int): 出力品質（1-100）
            max_files (int): 最大処理ファイル数
        """
        self.target_size = target_size
        self.quality = quality
        self.max_files = max_files
        self.upscaler = ImageUpscaler(target_size, quality)
        
        # 処理結果
        self.success_count = 0
        self.failed_count = 0
        self.failed_files = []
        
    def process_directory(self, input_dir: str, output_dir: str = "output") -> bool:
        """
        ディレクトリ内の画像を一括処理
        
        Args:
            input_dir (str): 入力ディレクトリ
            output_dir (str): 出力ディレクトリ
            
        Returns:
            bool: 全体処理成功時True
        """
        try:
            # 入力ディレクトリ確認
            input_path = Path(input_dir)
            if not input_path.exists() or not input_path.is_dir():
                logger.error(f"入力ディレクトリが存在しません: {input_dir}")
                return False
            
            # 対応画像ファイル検索
            image_files = self._find_image_files(input_path)
            
            if not image_files:
                logger.warning(f"処理対象の画像ファイルが見つかりません: {input_dir}")
                return False
            
            # ファイル数制限チェック
            if len(image_files) > self.max_files:
                logger.warning(f"ファイル数が上限を超えています: {len(image_files)} > {self.max_files}")
                logger.info(f"最初の{self.max_files}ファイルのみ処理します")
                image_files = image_files[:self.max_files]
            
            logger.info(f"処理開始: {len(image_files)}ファイル")
            logger.info(f"入力: {input_dir}")
            logger.info(f"出力: {output_dir}")
            
            # 出力ディレクトリ作成
            output_path = Path(output_dir)
            output_path.mkdir(exist_ok=True)
            
            # バッチ処理実行
            self._process_batch(image_files, input_path, output_path)
            
            # 結果サマリー
            self._print_summary()
            
            # エラーログ出力
            if self.failed_files:
                self._save_failed_log(output_path)
            
            return True
            
        except Exception as e:
            logger.error(f"バッチ処理エラー: {str(e)}")
            return False
    
    def _find_image_files(self, input_path: Path) -> List[Path]:
        """
        対応画像ファイルを検索
        
        Args:
            input_path (Path): 入力ディレクトリパス
            
        Returns:
            List[Path]: 画像ファイルパスのリスト
        """
        # 対応拡張子
        image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.tiff', '.tif'}
        
        image_files = []
        for ext in image_extensions:
            image_files.extend(input_path.glob(f"*{ext}"))
            image_files.extend(input_path.glob(f"*{ext.upper()}"))
        
        # 重複除去とソート
        image_files = list(set(image_files))
        image_files.sort()
        
        return image_files
    
    def _process_batch(self, image_files: List[Path], input_path: Path, output_path: Path):
        """
        バッチ処理実行
        
        Args:
            image_files (List[Path]): 処理対象ファイルリスト
            input_path (Path): 入力ディレクトリパス
            output_path (Path): 出力ディレクトリパス
        """
        # 進捗バー初期化
        pbar = tqdm(
            total=len(image_files),
            desc="画像処理中",
            unit="枚",
            ncols=80,
            bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}, {rate_fmt}]'
        )
        
        start_time = time.time()
        
        for image_file in image_files:
            try:
                # 相対パス計算
                relative_path = image_file.relative_to(input_path)
                
                # 出力パス生成
                output_file = output_path / f"{relative_path.stem}_4k.png"
                
                # 画像拡大処理
                success = self.upscaler.upscale_image(
                    str(image_file),
                    str(output_file)
                )
                
                if success:
                    self.success_count += 1
                    pbar.set_postfix({"状態": "✅", "成功": self.success_count})
                else:
                    self.failed_count += 1
                    self.failed_files.append({
                        'file': str(image_file),
                        'error': '処理失敗',
                        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
                    })
                    pbar.set_postfix({"状態": "❌", "失敗": self.failed_count})
                
            except Exception as e:
                self.failed_count += 1
                self.failed_files.append({
                    'file': str(image_file),
                    'error': str(e),
                    'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
                })
                pbar.set_postfix({"状態": "❌", "失敗": self.failed_count})
                logger.error(f"ファイル処理エラー {image_file}: {str(e)}")
            
            pbar.update(1)
        
        pbar.close()
        
        # 処理時間計算
        elapsed_time = time.time() - start_time
        logger.info(f"処理時間: {elapsed_time:.2f}秒")
        if self.success_count > 0:
            avg_time = elapsed_time / self.success_count
            logger.info(f"平均処理時間: {avg_time:.2f}秒/枚")
    
    def _print_summary(self):
        """処理結果サマリーを表示"""
        print("\n" + "="*60)
        print("📊 処理結果サマリー")
        print("="*60)
        print(f"✅ 成功: {self.success_count}ファイル")
        print(f"❌ 失敗: {self.failed_count}ファイル")
        print(f"📁 合計: {self.success_count + self.failed_count}ファイル")
        
        if self.failed_count > 0:
            print(f"\n⚠️  失敗したファイルは failed.csv に記録されています")
        
        print("="*60)
    
    def _save_failed_log(self, output_path: Path):
        """
        失敗ログをCSVファイルに保存
        
        Args:
            output_path (Path): 出力ディレクトリパス
        """
        failed_log_path = output_path / "failed.csv"
        
        try:
            with open(failed_log_path, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['file', 'error', 'timestamp']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for failed_file in self.failed_files:
                    writer.writerow(failed_file)
            
            logger.info(f"失敗ログ保存: {failed_log_path}")
            
        except Exception as e:
            logger.error(f"失敗ログ保存エラー: {str(e)}")


def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(
        description='画像を4Kに拡大（バッチ処理）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  python batch_runner.py --input ./images
  python batch_runner.py --input ./photos --output ./4k_output --target-size 4096
        """
    )
    
    parser.add_argument(
        '--input', '-i',
        required=True,
        help='入力画像ディレクトリパス'
    )
    
    parser.add_argument(
        '--output', '-o',
        default='output',
        help='出力ディレクトリ（デフォルト: output/）'
    )
    
    parser.add_argument(
        '--target-size', '-s',
        type=int,
        default=3840,
        help='目標サイズ（長辺、デフォルト: 3840）'
    )
    
    parser.add_argument(
        '--quality', '-q',
        type=int,
        default=95,
        help='出力品質（1-100、デフォルト: 95）'
    )
    
    parser.add_argument(
        '--max-files', '-m',
        type=int,
        default=500,
        help='最大処理ファイル数（デフォルト: 500）'
    )
    
    args = parser.parse_args()
    
    # バッチ処理実行
    processor = BatchProcessor(
        target_size=args.target_size,
        quality=args.quality,
        max_files=args.max_files
    )
    
    success = processor.process_directory(args.input, args.output)
    
    if success:
        print("\n🎉 バッチ処理が完了しました！")
        exit(0)
    else:
        print("\n💥 バッチ処理でエラーが発生しました")
        exit(1)


if __name__ == "__main__":
    main()
