"""Offline FFmpeg smoke test. Uses only synthetic test media."""
import subprocess as sp, tempfile, json, pathlib, sys
renderer=pathlib.Path(__file__).with_name('render.py').resolve()
with tempfile.TemporaryDirectory() as work:
 def run(*args):
  return sp.check_output(args,cwd=work,text=True)
 pathlib.Path(work,'test.json').write_text(json.dumps({'items':[{'scenes':[{'seconds':1}]}]*2}))
 run('ffmpeg','-v','error','-f','lavfi','-i','color=blue:s=320x240:d=1','001.mp4')
 for source in ['anullsrc=d=1','sine=frequency=440:duration=1']:
  run('ffmpeg','-v','error','-y','-f','lavfi','-i',source,'001.wav')
  for kind,size in [('short',(1080,1920)),('episode',(1920,1080))]:
   out=kind+source[:3]+'.mp4'
   log=run(sys.executable,renderer,'test.json',kind,'.',out)
   assert ('SILENT AUDIO' in log)==source.startswith('anull')
   info=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',out))['streams']
   assert (info[0]['width'],info[0]['height'])==size and info[1]['codec_type']=='audio'
   assert all(abs(float(x['duration'])-1)<.1 for x in info)
   print(kind,source,'OK',flush=True)
 # A short line must not leave seconds of silence before the next shot.
 run('ffmpeg','-v','error','-y','-f','lavfi','-i','sine=frequency=440:duration=0.3','001.wav')
 run(sys.executable,renderer,'test.json','short','.','tight.mp4')
 seconds=float(run('ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','tight.mp4'))
 assert .47 <= seconds <= .55, seconds
 print('Speech-led short OK',seconds)
