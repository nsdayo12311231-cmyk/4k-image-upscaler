# 画像4K拡大ツール

高画質な画像を4K解像度（長辺3840px以上）に拡大するPythonツールです。

## 🚀 機能

- 1枚の画像を高画質で4Kに拡大
- 最大500枚の一括処理
- 進捗バーとエラー表示
- 複数フォーマット対応（JPG, PNG, WebP, TIFF）
- 出力はPNG形式（高画質保持）

## 📦 インストール

### GitHubからクローン
```bash
git clone https://github.com/yourusername/4k-image-upscaler.git
cd 4k-image-upscaler
pip install -r requirements.txt
```

### PyPIからインストール（将来のリリース）
```bash
pip install 4k-image-upscaler
```

## 🎯 使用方法

### 単一画像の処理
```bash
python src/image_upscaler.py --input image.jpg --output output/
```

### フォルダ一括処理
```bash
python src/batch_runner.py --input ./images
```

### コマンドラインツール（インストール後）
```bash
4k-upscaler --input image.jpg --output output/
batch-upscaler --input ./images
```

### オプション
- `--input`: 入力画像またはフォルダパス
- `--output`: 出力フォルダ（デフォルト: output/）
- `--target-size`: 目標サイズ（デフォルト: 3840）
- `--quality`: 出力品質（デフォルト: 95）

## 📁 出力

- 処理済み画像: `output/` フォルダ
- エラーログ: `failed.csv`
- 処理ログ: コンソール出力

## 🔧 対応形式

- 入力: JPG, PNG, WebP, TIFF
- 出力: PNG（高画質保持）

## 💻 システム要件

- Python 3.8以上
- 推奨: GPU環境（高速処理）
- メモリ: 最低4GB、推奨8GB以上

## 🤝 コントリビューション

このプロジェクトへの貢献を歓迎します！詳しくは [CONTRIBUTING.md](CONTRIBUTING.md) をご覧ください。

## 📄 ライセンス

このプロジェクトは [MIT License](LICENSE) の下で公開されています。

## ⭐ スター

このプロジェクトが役立った場合は、GitHubでスターを付けてください！
