"""
Google Docs APIを使って新しいドキュメントを作成し、テキストを挿入するスクリプト

必要なpipインストールコマンド:
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
"""

import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Google Docs APIとDrive APIのスコープ
# Drive APIはドキュメント作成に必要、Docs APIはテキスト挿入に必要
SCOPES = [
    'https://www.googleapis.com/auth/documents',
    'https://www.googleapis.com/auth/drive'
]

# 認証情報ファイルとトークンファイルのパス
CREDENTIALS_FILE = 'kadai3/credentials.json'
TOKEN_FILE = 'kadai3/token.json'

# ドキュメントのタイトル
DOCUMENT_TITLE = 'API課題 Docsテスト'

# 挿入するテキスト
INSERT_TEXT = 'こんにちは！Google Docs APIのテストです。'


def get_authenticated_service():
    """
    Google Docs APIとDrive APIの認証を行い、サービスオブジェクトを返す
    
    Returns:
        tuple: (docs_service, drive_service) のタプル
    """
    creds = None
    
    # token.jsonが存在する場合は読み込む
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
    
    # 有効な認証情報がない、またはトークンが期限切れの場合は認証フローを実行
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            # トークンをリフレッシュ
            creds.refresh(Request())
        else:
            # 初回認証フロー
            if not os.path.exists(CREDENTIALS_FILE):
                raise FileNotFoundError(
                    f'{CREDENTIALS_FILE} が見つかりません。'
                    'Google Cloud ConsoleからOAuth 2.0認証情報をダウンロードして'
                    'kadai3ディレクトリに配置してください。'
                )
            
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0)
        
        # 認証情報をtoken.jsonに保存
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
    
    # Google Docs APIとDrive APIのサービスオブジェクトを構築
    docs_service = build('docs', 'v1', credentials=creds)
    drive_service = build('drive', 'v3', credentials=creds)
    
    return docs_service, drive_service


def create_document(drive_service, title):
    """
    Google Docsで新しいドキュメントを作成する
    
    Args:
        drive_service: Google Drive APIのサービスオブジェクト
        title: ドキュメントのタイトル
        
    Returns:
        str: 作成されたドキュメントのdocumentId
    """
    # ドキュメントのメタデータを設定
    file_metadata = {
        'name': title,
        'mimeType': 'application/vnd.google-apps.document'
    }
    
    # ドキュメントを作成
    print(f'ドキュメント作成中: {title}...')
    file = drive_service.files().create(
        body=file_metadata,
        fields='id'
    ).execute()
    
    document_id = file.get('id')
    print(f'ドキュメント作成完了')
    
    return document_id


def insert_text(docs_service, document_id, text):
    """
    ドキュメントの先頭にテキストを挿入する
    
    Args:
        docs_service: Google Docs APIのサービスオブジェクト
        document_id: ドキュメントのID
        text: 挿入するテキスト
    """
    # ドキュメントの内容を取得して、挿入位置を特定
    document = docs_service.documents().get(documentId=document_id).execute()
    
    # ドキュメントの先頭（index=1）にテキストを挿入
    requests = [
        {
            'insertText': {
                'location': {
                    'index': 1
                },
                'text': text
            }
        }
    ]
    
    # テキストを挿入
    print(f'テキスト挿入中...')
    docs_service.documents().batchUpdate(
        documentId=document_id,
        body={'requests': requests}
    ).execute()
    print(f'テキスト挿入完了')


def main():
    """
    メイン処理
    """
    try:
        # 認証を行い、サービスオブジェクトを取得
        print('Google Docs APIの認証中...')
        docs_service, drive_service = get_authenticated_service()
        print('認証完了')
        
        # ドキュメントを作成
        document_id = create_document(drive_service, DOCUMENT_TITLE)
        
        # テキストを挿入
        insert_text(docs_service, document_id, INSERT_TEXT)
        
        # documentIdとURLを出力
        document_url = f"https://docs.google.com/document/d/{document_id}/edit"
        print("\n作成完了！")
        print(f"documentId: {document_id}")
        print(f"URL: {document_url}")


        
    except FileNotFoundError as e:
        print(f'エラー: {e}')
    except Exception as e:
        print(f'予期しないエラーが発生しました: {e}')
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

