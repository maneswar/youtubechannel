"""Offline integration tests. No provider/network access."""
import json,os,tempfile,secrets,base64
from unittest.mock import patch
from pathlib import Path
from fastapi.testclient import TestClient
from fastapi import HTTPException
import server as s
def must_block(body):
    try:s.act(body)
    except HTTPException:return
    raise AssertionError(body)
def test():
    with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,dict(OPENAI_API_KEY='stub',SARVAM_API_KEY='stub',RUNWAYML_API_SECRET='stub',MAX_VIDEO_SECONDS_DAY='40',MAX_VIDEO_SECONDS_MONTH='40',STUDIO_PASSWORD=secrets.token_hex(20),DAILY='no'),clear=True):
        s.root=Path(tmp)
        with TestClient(s.app) as c:
            assert c.get('/status').status_code==401
            c.auth=('owner',os.environ['STUDIO_PASSWORD'])
            assert c.get('/status').status_code==200
            assert c.post('/actions',json={}).status_code==403
        j=s.plan('short',True,'test')
        uid=j['id']
        p=s.root/uid
        a=dict(cmd='approve',id=uid,checked=True,kids=True,sha='wrong')
        must_block(a)
        lines=[dict(line='Test',speech='Test',shot='Move')]*4
        replies=[dict(title='test',hook='hook'),dict(safe=True,reason='test'),dict(chapters=['chapter']),dict(scenes=lines),dict(lines=lines)]
        replies[0].update(plot='story',characterBible='cast',ending='end')
        def reply(data):
            return dict(choices=[dict(finish_reason='stop',message=dict(content=json.dumps(data)))])
        retry=dict(cmd='retry_review',id=uid)
        with patch.object(s,'api',side_effect=[reply(replies[0]),reply(dict(safe=True))]) as api:
            try:s.prepare(j,p)
            except ValueError as exc:assert 'safety.reason' in str(exc)
            else:raise AssertionError('Missing safety reason')
            fmt=api.call_args.args[2]['response_format']['json_schema']
            assert fmt['strict'] and 'reason' in fmt['schema']['required']
        assert j['stage']==2 and not j['charges']
        j.update(state='held',reason='KeyError')
        del j['brief'] # legacy job
        s.save(j)
        j=s.act(retry)
        must_block(retry)
        assert j['kids'] and j['idea']=='test'
        with patch.object(s,'api',side_effect=list(map(reply,replies))),patch.object(s,'voice',return_value=b'sample'),patch.object(s,'duration',return_value=8):
            s.prepare(j,p)
        must_block(retry)
        with patch.object(s,'jobs',return_value=[dict(j,state='held',stage=2,scenes=[],reports={'2':'unsafe'})]):
            must_block(retry)
        assert j['state']=='voice review'
        must_block(a)
        cmd=dict(cmd='render',id=uid)
        with patch.dict(os.environ,MAX_VIDEO_SECONDS_MONTH='30'):must_block(cmd)
        j=s.act(cmd)
        must_block(cmd)
        def mock_motion(job,scene,file):s.reserve(job)
        def output(args,**kw):
            if args[0]=='ffprobe':return '{"streams":[{"width":1080,"height":1920},{"codec_type":"audio"}]}'
            Path(args[-1]).write_bytes(b'cut')
            return 'draft'
        with patch.object(s,'motion',mock_motion),patch.object(s.subprocess,'check_output',output),patch.object(s,'write',return_value={'pass':True,'reason':'pass'}):
            s.render(j,p)
        assert len(j['reports'])==10 and j['state']=='final review'
        try:s.reserve(j)
        except ValueError:pass
        else:raise AssertionError('Cap failed')
        must_block(a)
        a.update(sha=j['sha'])
        must_block(a|{'kids':False})
        assert s.act(a)['state']=='approved'
        s.act(dict(cmd='changes',id=uid,notes='Change ending'))
        must_block(a)
        with patch.object(s,'datetime') as dt,patch.dict(os.environ,DAILY='yes'):
            dt.now.return_value=(s.datetime_real.now(s.ist)+s.timedelta(days=1)).replace(hour=7)
            s.schedule();s.schedule()
            assert len(s.jobs())==3
            s.act(dict(cmd="daily",enabled=False))
            assert not s.daily_enabled()
            dt.now.return_value+=s.timedelta(days=1)
            s.plan("short",True,"already started")
            s.act(dict(cmd="daily",enabled=True))
            s.schedule()
            assert len(s.jobs())==5 and s.daily_enabled()
        entry=dict(cmd='import',kind='short',item=dict(title='Test import',kids=True,scenes=[dict(line='hello',shot='track',seconds=10)]*4))
        imported=s.act(entry)
        assert s.act(entry)['id']==imported['id']
        must_block(dict(entry,kind='episode'))
        with patch.object(s,'write',side_effect=[replies[1],replies[-1]]),patch.object(s,'voice',return_value=b'test'),patch.object(s,'duration',return_value=8):
            s.prepare(imported,s.root/imported['id'])
        assert imported['state']=='voice review' and imported['scenes'][0]['shot']=='track'
        print('PASS: login, CSRF header, 10 role handoffs, voice gate, caps, dimensions, approval, changes, scheduler deduplication')
if __name__=='__main__':
    s.datetime_real=s.datetime
    test()
