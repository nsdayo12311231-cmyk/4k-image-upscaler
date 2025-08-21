#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
サンプル画像生成スクリプト
テスト用の様々なサイズ・形式の画像を生成します
"""

import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random
import argparse

def create_sample_image(width: int, height: int, filename: str, format_type: str = "PNG"):
    """
    サンプル画像を生成
    
    Args:
        width (int): 画像の幅
        height (int): 画像の高さ
        filename (str): ファイル名
        format_type (str): 画像形式
    """
    # 新しい画像を作成
    image = Image.new('RGB', (width, height), color='white')
    draw = ImageDraw.Draw(image)
    
    # グラデーション背景
    for y in range(height):
        r = int(255 * (1 - y / height))
        g = int(128 + 127 * (y / height))
        b = int(255 * (y / height))
        color = (r, g, b)
        draw.line([(0, y), (width, y)], fill=color)
    
    # 中央にテキスト
    try:
        # フォントサイズを画像サイズに応じて調整
        font_size = max(12, min(width, height) // 20)
        font = ImageFont.load_default()
    except:
        font = ImageFont.load_default()
    
    text = f"{width}x{height}"
    text_bbox = draw.textbbox((0, 0), text, font=font)
    text_width = text_bbox[2] - text_bbox[0]
    text_height = text_bbox[3] - text_bbox[1]
    
    x = (width - text_width) // 2
    y = (height - text_height) // 2
    
    # テキストの背景
    draw.rectangle([x-5, y-5, x+text_width+5, y+text_height+5], fill='black')
    draw.text((x, y), text, fill='white', font=font)
    
    # ランダムな図形を追加
    for _ in range(5):
        x1 = random.randint(0, width)
        y1 = random.randint(0, height)
        x2 = random.randint(0, width)
        y2 = random.randint(0, height)
        color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
        draw.ellipse([x1, y1, x2, y2], fill=color, outline='black')
    
    # 保存
    if format_type.upper() == "JPEG":
        filename = filename.replace('.png', '.jpg')
        image.save(filename, 'JPEG', quality=95)
    elif format_type.upper() == "WEBP":
        filename = filename.replace('.png', '.webp')
        image.save(filename, 'WEBP', quality=95)
    elif format_type.upper() == "TIFF":
        filename = filename.replace('.png', '.tiff')
        image.save(filename, 'TIFF', compression='tiff_lzw')
    else:
        image.save(filename, 'PNG')
    
    print(f"✅ 生成完了: {filename} ({width}x{height})")

def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description='テスト用サンプル画像を生成')
    parser.add_argument('--output', '-o', default='sample_images', help='出力ディレクトリ')
    parser.add_argument('--count', '-c', type=int, default=10, help='生成する画像数')
    
    args = parser.parse_args()
    
    # 出力ディレクトリ作成
    output_dir = Path(args.output)
    output_dir.mkdir(exist_ok=True)
    
    print(f"🎨 サンプル画像生成開始: {args.count}枚")
    print(f"📁 出力先: {output_dir}")
    
    # 様々なサイズの画像を生成
    sizes = [
        (800, 600),    # 4:3
        (1024, 768),   # 4:3
        (1280, 720),   # 16:9
        (1920, 1080),  # Full HD
        (2560, 1440),  # 2K
        (800, 800),    # 正方形
        (1200, 800),   # 3:2
        (1600, 900),   # 16:9
        (1440, 1080),  # 4:3
        (1280, 1024),  # 5:4
    ]
    
    formats = ['PNG', 'JPEG', 'WEBP', 'TIFF']
    
    for i in range(args.count):
        # サイズをランダムに選択
        width, height = random.choice(sizes)
        
        # ランダムな変形を加える
        if random.random() > 0.5:
            width = int(width * random.uniform(0.8, 1.2))
            height = int(height * random.uniform(0.8, 1.2))
        
        # 最小サイズ制限
        width = max(100, width)
        height = max(100, height)
        
        # ファイル名生成
        format_type = random.choice(formats)
        filename = output_dir / f"sample_{i+1:02d}_{width}x{height}.{format_type.lower()}"
        
        # 画像生成
        create_sample_image(width, height, str(filename), format_type)
    
    print(f"\n🎉 サンプル画像生成完了！")
    print(f"📊 生成された画像数: {args.count}")
    print(f"📁 保存先: {output_dir}")
    print(f"\n💡 使用方法:")
    print(f"   python src/batch_runner.py --input {output_dir}")

if __name__ == "__main__":
    main()
