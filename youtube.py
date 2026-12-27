"""Run locally against your own server. OAuth secrets stay on this computer."""
import getpass, sys, hashlib, tempfile
from pathlib import Path
import httpx
base=sys.argv[1].rstrip('/')
url=httpx.URL(base)
if not (url.scheme=='https' or url.host=='127.0.0.1') or url.userinfo or url.path!='/':
    raise SystemExit('Use your HTTPS studio origin or http://127.0.0.1:8000')
client=httpx.Client(base_url=base,auth=('owner',getpass.getpass('Studio password: ')),timeout=120)
def approved():
    jobs=client.get('/status').raise_for_status().json()['jobs']
    return {j['id']:j for j in jobs if j['state']=='approved'}
jobs=approved()
for uid,j in jobs.items():print(uid,j['title'],'Kids:',j['kids'])
if not jobs:raise SystemExit('No approved cuts')
uid=input('Enter approved job ID: ')
j=jobs[uid]
with tempfile.TemporaryDirectory() as d:
    file=Path(d)/'cut.mp4'
    with client.stream('GET','/media/'+uid+'/cut.mp4') as r,file.open('wb') as f:
        r.raise_for_status()
        for chunk in r.iter_bytes():f.write(chunk)
    with file.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=j['sha']:raise SystemExit('File mismatch')
    print(j['title'],'Made for kids:',j['kids'],'AI disclosure: yes')
    if input('Type UPLOAD PRIVATE to continue: ')!='UPLOAD PRIVATE':raise SystemExit('Cancelled')
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    cred=InstalledAppFlow.from_client_secrets_file('client_secret.json',['https://www.googleapis.com/auth/youtube.upload']).run_local_server(port=0)
    api=build('youtube','v3',credentials=cred)
    if approved().get(uid)!=j:raise SystemExit('Approval changed')
    result=api.videos().insert(part='snippet,status',notifySubscribers=False,body={'snippet':{'title':j['title'],'description':'Original fictional story. AI-generated visuals and narration.','defaultAudioLanguage':'te','categoryId':'24'},'status':{'privacyStatus':'private','selfDeclaredMadeForKids':j['kids'],'containsSyntheticMedia':True}},media_body=MediaFileUpload(str(file),mimetype='video/mp4',resumable=True)).execute()
    print('Private video:',result['id'])
