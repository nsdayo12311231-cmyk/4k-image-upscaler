# コントリビューションガイド

このプロジェクトへの貢献をありがとうございます！

## 貢献方法

### 1. イシューの報告
- バグを見つけた場合は、詳細な説明と再現手順を含めてイシューを作成してください
- 新機能の提案も歓迎します

### 2. プルリクエスト
1. このリポジトリをフォークします
2. 新しいブランチを作成します：`git checkout -b feature/amazing-feature`
3. 変更をコミットします：`git commit -m 'Add amazing feature'`
4. ブランチにプッシュします：`git push origin feature/amazing-feature`
5. プルリクエストを作成します

### 3. 開発環境のセットアップ
```bash
git clone https://github.com/yourusername/4k-image-upscaler.git
cd 4k-image-upscaler
pip install -r requirements.txt
```

### 4. テスト
変更を加えた後は、必ずテストを実行してください：
```bash
python -m pytest tests/
```

## コーディング規約
- PEP 8に従ってください
- 関数とクラスにはdocstringを追加してください
- 変数名は分かりやすい名前にしてください

## ライセンス
このプロジェクトはMITライセンスの下で公開されています。
