#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
画像4K拡大ツール - ユーティリティ関数
画像処理に必要なヘルパー関数を提供します
"""

import os
import hashlib
from pathlib import Path
from typing import Tuple, Optional, List
from PIL import Image
import logging

logger = logging.getLogger(__name__)

def get_image_info(image_path: str) -> Optional[dict]:
    """
    画像ファイルの基本情報を取得
    
    Args:
        image_path (str): 画像ファイルパス
        
    Returns:
        dict: 画像情報（サイズ、フォーマット、ファイルサイズなど）
    """
    try:
        with Image.open(image_path) as img:
            # 基本情報
            info = {
                'path': image_path,
                'format': img.format,
                'mode': img.mode,
                'size': img.size,
                'width': img.width,
                'height': img.height,
                'file_size': os.path.getsize(image_path),
                'file_size_mb': round(os.path.getsize(image_path) / (1024 * 1024), 2)
            }
            
            # アスペクト比
            if img.width > 0 and img.height > 0:
                info['aspect_ratio'] = round(img.width / img.height, 3)
            
            # 長辺・短辺
            info['longest_side'] = max(img.width, img.height)
            info['shortest_side'] = min(img.width, img.height)
            
            return info
            
    except Exception as e:
        logger.error(f"画像情報取得エラー {image_path}: {str(e)}")
        return None

def calculate_upscale_dimensions(
    original_width: int,
    original_height: int,
    target_size: int
) -> Tuple[int, int]:
    """
    拡大後のサイズを計算（アスペクト比維持）
    
    Args:
        original_width (int): 元の幅
        original_height (int): 元の高さ
        target_size (int): 目標サイズ（長辺）
        
    Returns:
        Tuple[int, int]: 新しい幅と高さ
    """
    # 長辺を基準に拡大率計算
    if original_width >= original_height:
        scale_factor = target_size / original_width
    else:
        scale_factor = target_size / original_height
    
    # 新しいサイズ計算
    new_width = int(original_width * scale_factor)
    new_height = int(original_height * scale_factor)
    
    return new_width, new_height

def estimate_output_size(input_path: str, target_size: int) -> Optional[dict]:
    """
    出力ファイルサイズを推定
    
    Args:
        input_path (str): 入力画像パス
        target_size (int): 目標サイズ
        
    Returns:
        dict: 推定情報
    """
    try:
        info = get_image_info(input_path)
        if not info:
            return None
        
        # 拡大後のサイズ計算
        new_width, new_height = calculate_upscale_dimensions(
            info['width'], info['height'], target_size
        )
        
        # ファイルサイズ推定（PNG形式、圧縮率考慮）
        pixels = new_width * new_height
        estimated_size_mb = pixels * 4 / (1024 * 1024) * 0.8  # 4バイト/ピクセル、20%圧縮
        
        return {
            'original_size': info['size'],
            'new_size': (new_width, new_height),
            'scale_factor': round(target_size / info['longest_side'], 2),
            'estimated_size_mb': round(estimated_size_mb, 2),
            'pixel_count': pixels
        }
        
    except Exception as e:
        logger.error(f"サイズ推定エラー: {str(e)}")
        return None

def validate_image_file(file_path: str) -> bool:
    """
    画像ファイルの妥当性をチェック
    
    Args:
        file_path (str): ファイルパス
        
    Returns:
        bool: 妥当な画像ファイルの場合True
    """
    try:
        # ファイル存在チェック
        if not os.path.exists(file_path):
            return False
        
        # ファイルサイズチェック（最小1KB、最大100MB）
        file_size = os.path.getsize(file_path)
        if file_size < 1024 or file_size > 100 * 1024 * 1024:
            return False
        
        # 画像形式チェック
        with Image.open(file_path) as img:
            # 基本的な画像形式チェック
            if img.format not in ['JPEG', 'PNG', 'WEBP', 'TIFF']:
                return False
            
            # サイズチェック（最小10x10、最大10000x10000）
            if img.width < 10 or img.height < 10:
                return False
            if img.width > 10000 or img.height > 10000:
                return False
        
        return True
        
    except Exception:
        return False

def get_supported_formats() -> List[str]:
    """
    対応画像形式のリストを取得
    
    Returns:
        List[str]: 対応拡張子のリスト
    """
    return ['.jpg', '.jpeg', '.png', '.webp', '.tiff', '.tif']

def create_output_filename(input_path: str, suffix: str = "_4k") -> str:
    """
    出力ファイル名を生成
    
    Args:
        input_path (str): 入力ファイルパス
        suffix (str): ファイル名に追加するサフィックス
        
    Returns:
        str: 出力ファイル名
    """
    input_path_obj = Path(input_path)
    return f"{input_path_obj.stem}{suffix}.png"

def format_file_size(size_bytes: int) -> str:
    """
    ファイルサイズを人間が読みやすい形式に変換
    
    Args:
        size_bytes (int): バイト数
        
    Returns:
        str: フォーマット済みサイズ文字列
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"

def calculate_processing_time(file_count: int, avg_time_per_file: float = 2.0) -> str:
    """
    推定処理時間を計算
    
    Args:
        file_count (int): ファイル数
        avg_time_per_file (float): 1ファイルあたりの平均処理時間（秒）
        
    Returns:
        str: 推定処理時間文字列
    """
    total_seconds = file_count * avg_time_per_file
    
    if total_seconds < 60:
        return f"{total_seconds:.0f}秒"
    elif total_seconds < 3600:
        minutes = total_seconds / 60
        return f"{minutes:.1f}分"
    else:
        hours = total_seconds / 3600
        return f"{hours:.1f}時間"
