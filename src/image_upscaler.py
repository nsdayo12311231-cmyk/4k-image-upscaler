#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
画像4K拡大ツール - コア処理関数
高画質な画像拡大処理を提供します
"""

import cv2
import numpy as np
from PIL import Image, ImageEnhance
import os
from pathlib import Path
from typing import Tuple, Optional
import logging

# ログ設定
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ImageUpscaler:
    """高画質画像拡大クラス"""
    
    def __init__(self, target_size: int = 3840, quality: int = 95):
        """
        初期化
        
        Args:
            target_size (int): 目標サイズ（長辺）
            quality (int): 出力品質（1-100）
        """
        self.target_size = target_size
        self.quality = quality
        
    def upscale_image(self, input_path: str, output_path: str) -> bool:
        """
        画像を4Kに拡大
        
        Args:
            input_path (str): 入力画像パス
            output_path (str): 出力画像パス
            
        Returns:
            bool: 処理成功時True
        """
        try:
            # 画像読み込み
            logger.info(f"画像読み込み中: {input_path}")
            image = self._load_image(input_path)
            if image is None:
                return False
                
            # 元のサイズを記録
            original_size = image.size
            logger.info(f"元サイズ: {original_size[0]}x{original_size[1]}")
            
            # 拡大処理
            upscaled_image = self._enhance_and_upscale(image)
            
            # 出力
            self._save_image(upscaled_image, output_path)
            
            # 結果ログ
            final_size = upscaled_image.size
            logger.info(f"拡大完了: {final_size[0]}x{final_size[1]}")
            logger.info(f"拡大率: {final_size[0]/original_size[0]:.2f}x")
            
            return True
            
        except Exception as e:
            logger.error(f"画像処理エラー: {str(e)}")
            return False
    
    def _load_image(self, image_path: str) -> Optional[Image.Image]:
        """
        画像を読み込み
        
        Args:
            image_path (str): 画像パス
            
        Returns:
            PIL.Image: 読み込んだ画像、失敗時None
        """
        try:
            # OpenCVで読み込み（高画質保持）
            cv_image = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
            if cv_image is None:
                logger.error(f"画像読み込み失敗: {image_path}")
                return None
                
            # BGR→RGB変換
            if len(cv_image.shape) == 3:
                cv_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
            
            # PIL形式に変換
            pil_image = Image.fromarray(cv_image)
            
            # 透過度がある場合はRGBA
            if cv_image.shape[2] == 4:
                pil_image = pil_image.convert('RGBA')
            else:
                pil_image = pil_image.convert('RGB')
                
            return pil_image
            
        except Exception as e:
            logger.error(f"画像読み込みエラー: {str(e)}")
            return None
    
    def _enhance_and_upscale(self, image: Image.Image) -> Image.Image:
        """
        画像の品質向上と拡大処理
        
        Args:
            image (PIL.Image): 入力画像
            
        Returns:
            PIL.Image: 処理済み画像
        """
        # 1. ノイズ除去（軽微）
        enhanced_image = self._reduce_noise(image)
        
        # 2. シャープネス向上
        enhanced_image = self._enhance_sharpness(enhanced_image)
        
        # 3. 高画質拡大
        upscaled_image = self._high_quality_upscale(enhanced_image)
        
        return upscaled_image
    
    def _reduce_noise(self, image: Image.Image) -> Image.Image:
        """
        軽微なノイズ除去
        
        Args:
            image (PIL.Image): 入力画像
            
        Returns:
            PIL.Image: ノイズ除去済み画像
        """
        # バイラテラルフィルタ（エッジ保持）
        if image.mode == 'RGB':
            # RGB→numpy配列
            img_array = np.array(image)
            
            # バイラテラルフィルタ適用
            filtered = cv2.bilateralFilter(img_array, 5, 50, 50)
            
            # numpy配列→PIL
            return Image.fromarray(filtered)
        else:
            return image
    
    def _enhance_sharpness(self, image: Image.Image) -> Image.Image:
        """
        シャープネス向上
        
        Args:
            image (PIL.Image): 入力画像
            
        Returns:
            PIL.Image: シャープネス向上済み画像
        """
        # アンシャープマスク
        enhancer = ImageEnhance.Sharpness(image)
        enhanced = enhancer.enhance(1.2)  # 適度なシャープネス
        
        return enhanced
    
    def _high_quality_upscale(self, image: Image.Image) -> Image.Image:
        """
        高画質拡大処理
        
        Args:
            image (PIL.Image): 入力画像
            
        Returns:
            PIL.Image: 拡大済み画像
        """
        # 現在のサイズ
        current_width, current_height = image.size
        
        # 長辺を基準に拡大率計算
        if current_width >= current_height:
            scale_factor = self.target_size / current_width
        else:
            scale_factor = self.target_size / current_height
        
        # 新しいサイズ計算
        new_width = int(current_width * scale_factor)
        new_height = int(current_height * scale_factor)
        
        # 高画質リサイズ（Lanczos）
        upscaled = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        return upscaled
    
    def _save_image(self, image: Image.Image, output_path: str):
        """
        画像を保存
        
        Args:
            image (PIL.Image): 保存する画像
            output_path (str): 出力パス
        """
        # 出力ディレクトリ作成
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # PNG形式で保存（高画質保持）
        image.save(output_path, 'PNG', optimize=True, quality=self.quality)
        logger.info(f"画像保存完了: {output_path}")


def main():
    """メイン関数（単一画像処理用）"""
    import argparse
    
    parser = argparse.ArgumentParser(description='画像を4Kに拡大')
    parser.add_argument('--input', '-i', required=True, help='入力画像パス')
    parser.add_argument('--output', '-o', default='output/', help='出力フォルダ')
    parser.add_argument('--target-size', '-s', type=int, default=3840, help='目標サイズ')
    parser.add_argument('--quality', '-q', type=int, default=95, help='出力品質')
    
    args = parser.parse_args()
    
    # 出力パス生成
    input_path = Path(args.input)
    output_dir = Path(args.output)
    output_path = output_dir / f"{input_path.stem}_4k.png"
    
    # 拡大処理実行
    upscaler = ImageUpscaler(args.target_size, args.quality)
    success = upscaler.upscale_image(str(input_path), str(output_path))
    
    if success:
        print(f"✅ 処理完了: {output_path}")
    else:
        print(f"❌ 処理失敗: {input_path}")
        exit(1)


if __name__ == "__main__":
    main()
