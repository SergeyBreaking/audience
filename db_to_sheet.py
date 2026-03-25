import gspread
from googleapiclient import discovery
from oauth2client.service_account import ServiceAccountCredentials
import httplib2
from lib.db import *


CREDENTIALS_FILE = 'contest-371809-a3ef9ec84b8b.json'
credentials = ServiceAccountCredentials.from_json_keyfile_name(CREDENTIALS_FILE,
                                                               ['https://www.googleapis.com/auth/spreadsheets',
                                                                'https://www.googleapis.com/auth/drive'])
httpAuth = credentials.authorize(httplib2.Http())
service = discovery.build('sheets', 'v4', http=httpAuth)

spreadsheetId = '149larxUW0dHKKdgoBuhisfsKBDvp2RetU6eRANc8QV8'
sheet_name = 'Вопросы'
spreadsheet = service.spreadsheets().get(spreadsheetId=spreadsheetId).execute()
sheetList = spreadsheet.get('sheets')

sheetTitle = ''
sheetId = 0
for sheet in sheetList:
    if sheet_name == sheet['properties']['title']:
        sheetId = sheet['properties']['sheetId']
        sheetTitle = sheet['properties']['title']

scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
creds = ServiceAccountCredentials.from_json_keyfile_name(CREDENTIALS_FILE, scope)
client = gspread.authorize(creds)
sheet_obj = client.open_by_key(spreadsheetId)
sheet = sheet_obj.get_worksheet_by_id(sheetId)
row_updates_arr = {
    "valueInputOption": "RAW",
    "data": []
}

with session_scope() as session:
    quests = MessagesModel.get_all()

    for index, row in enumerate(quests):
        user = session.query(UserModel).filter_by(user_id=str(row['user_id'])).first()
        user = UserModel.get_user_info(user)
        user_name = user['name']

        row_updates_arr['data'].append(
            {
                "range": str(sheetTitle) + "!A"+str(index+2)+":C"+str(index+2),
                "values": [
                    [index+1, user_name, row['message_text']],
                ]
            }
        )

print(row_updates_arr)

try:
    row_updates_arr = service.spreadsheets().values().batchUpdate(spreadsheetId=spreadsheetId, body=row_updates_arr).execute()
except Exception as error:
    print('ошибка запроса в таблицу')
    print(error)