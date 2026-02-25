"""
Google Calendar APIを使ってMeet付き予定を作成するスクリプト

必要なpipインストールコマンド:
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
"""

import os
from datetime import datetime, timedelta
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Google Calendar APIのスコープ
SCOPES = ['https://www.googleapis.com/auth/calendar']

# 認証情報ファイルとトークンファイルのパス
CREDENTIALS_FILE = 'credentials.json'
TOKEN_FILE = 'token.json'

# イベントのタイトル
EVENT_TITLE = '課題用 Google Meet'


def get_authenticated_service():
    """
    Google Calendar APIの認証を行い、サービスオブジェクトを返す
    
    Returns:
        googleapiclient.discovery.Resource: Google Calendar APIのサービスオブジェクト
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
    
    # Google Calendar APIのサービスオブジェクトを構築
    service = build('calendar', 'v3', credentials=creds)
    return service


def create_meet_event(service, title):
    """
    Google CalendarにMeet付きイベントを作成する
    
    Args:
        service: Google Calendar APIのサービスオブジェクト
        title: イベントのタイトル
        
    Returns:
        tuple: (event_id, hangout_link) のタプル
    """
    # 現在時刻から5分後を開始時刻とする
    start_time = datetime.now() + timedelta(minutes=5)
    # 30分間の予定
    end_time = start_time + timedelta(minutes=30)
    
    # ISO 8601形式に変換（タイムゾーン付き）
    start_time_iso = start_time.isoformat()
    end_time_iso = end_time.isoformat()
    
    # イベントのメタデータを設定
    event = {
        'summary': title,
        'start': {
            'dateTime': start_time_iso,
            'timeZone': 'Asia/Tokyo',
        },
        'end': {
            'dateTime': end_time_iso,
            'timeZone': 'Asia/Tokyo',
        },
        'conferenceData': {
            'createRequest': {
                'requestId': f'meet-{start_time.strftime("%Y%m%d%H%M%S")}',
                'conferenceSolutionKey': {
                    'type': 'hangoutsMeet'
                }
            }
        }
    }
    
    # イベントを作成（conferenceDataVersionを1に設定してMeetリンクを生成）
    print(f'イベント作成中: {title}...')
    created_event = service.events().insert(
        calendarId='primary',
        body=event,
        conferenceDataVersion=1
    ).execute()
    
    event_id = created_event.get('id')
    
    # Meetリンクを取得
    hangout_link = created_event.get('hangoutLink')
    if not hangout_link:
        # hangoutLinkが直接取得できない場合はconferenceDataから取得
        conference_data = created_event.get('conferenceData', {})
        entry_points = conference_data.get('entryPoints', [])
        if entry_points:
            for entry_point in entry_points:
                if entry_point.get('entryPointType') == 'video':
                    hangout_link = entry_point.get('uri')
                    break
    
    print(f'イベント作成完了')
    
    return event_id, hangout_link


def main():
    """
    メイン処理
    """
    try:
        # 認証を行い、サービスオブジェクトを取得
        print('Google Calendar APIの認証中...')
        service = get_authenticated_service()
        print('認証完了')
        
        # Meet付きイベントを作成
        event_id, hangout_link = create_meet_event(service, EVENT_TITLE)
        
        # event_idとMeetリンクを出力
        print("\n作成完了！")
        print(f"event id: {event_id}")
        print(f"Meetリンク: {hangout_link}")
        
    except FileNotFoundError as e:
        print(f'エラー: {e}')
    except Exception as e:
        print(f'予期しないエラーが発生しました: {e}')
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

