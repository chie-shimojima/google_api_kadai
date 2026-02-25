"""
Google Drive APIを使ってローカルファイルをGoogleドライブにアップロードするスクリプト
"""

import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import json

# Google Drive APIのスコープ（ファイルの読み書きが可能）
SCOPES = ['https://www.googleapis.com/auth/drive.file']

# 認証情報ファイルとトークンファイルのパス
CREDENTIALS_FILE = 'credentials.json'
TOKEN_FILE = 'token.json'

# アップロードするファイルのパス
UPLOAD_FILE_PATH = './upload/sample.csv'


def get_authenticated_service():
    """
    Google Drive APIの認証を行い、サービスオブジェクトを返す
    
    Returns:
        googleapiclient.discovery.Resource: Google Drive APIのサービスオブジェクト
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
                    'プロジェクト直下に配置してください。'
                )
            
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0)
        
        # 認証情報をtoken.jsonに保存
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
    
    # Google Drive APIのサービスオブジェクトを構築
    service = build('drive', 'v3', credentials=creds)
    return service


def upload_file(service, file_path):
    """
    ファイルをGoogleドライブにアップロードする
    
    Args:
        service: Google Drive APIのサービスオブジェクト
        file_path: アップロードするローカルファイルのパス
        
    Returns:
        str: アップロードされたファイルのfile_id
    """
    # ファイルが存在するか確認
    if not os.path.exists(file_path):
        raise FileNotFoundError(f'アップロードするファイルが見つかりません: {file_path}')
    
    # ファイル名を取得
    file_name = os.path.basename(file_path)
    
    # メタデータを設定（マイドライブ直下に保存）
    file_metadata = {
        'name': file_name
    }
    
    # ファイルをアップロードするためのメディアオブジェクトを作成
    media = MediaFileUpload(
        file_path,
        mimetype='text/csv',
        resumable=True
    )
    
    # ファイルをアップロード
    print(f'アップロード中: {file_name}...')
    file = service.files().create(
        body=file_metadata,
        media_body=media,
        fields='id'
    ).execute()
    
    file_id = file.get('id')
    print(f'アップロード完了: {file_name}')
    
    return file_id


def main():
    """
    メイン処理
    """
    try:
        # 認証を行い、サービスオブジェクトを取得
        print('Google Drive APIの認証中...')
        service = get_authenticated_service()
        print('認証完了')
        
        # ファイルをアップロード
        file_id = upload_file(service, UPLOAD_FILE_PATH)
        
        # file_idを出力
        print(f'file_id: {file_id}')
        
    except FileNotFoundError as e:
        print(f'エラー: {e}')
    except Exception as e:
        print(f'予期しないエラーが発生しました: {e}')
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

