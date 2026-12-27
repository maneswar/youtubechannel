"""python render.py daily.json short|episode media_folder output.mp4"""
import json,sys,subprocess as sp,tempfile,pathlib
P=pathlib.Path
package,kind,folder,output=sys.argv[1:]
if kind not in ('short','episode'): raise SystemExit('Use short or episode')
short=kind=='short'
scenes=json.loads(P(package).read_text(encoding='utf8'))['items'][0 if short else 1]['scenes']
size='1080:1920' if short else '1920:1080'
def run(*args):
 sp.run(['ffmpeg','-v','error','-nostdin','-n',*args],check=True)
def duration(p):
 return float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
with tempfile.TemporaryDirectory() as d:
 parts=[]
 for i,r in enumerate(scenes,1):
  name=P(folder)/f'{i:03d}'
  v=name.with_suffix('.mp4')
  a=name.with_suffix('.wav')
  t=int(r['seconds'])
  if t<=0 or duration(v)<t-.04 or duration(a)>t+.02:raise ValueError(f'Adjust timing for shot {i}')
  part=P(d)/f'{i}.mkv'
  run('-i',v,'-i',a,'-map','0:v:0','-map','1:a:0','-t',str(t),'-vf',f'scale={size}:force_original_aspect_ratio=increase,crop={size},setsar=1,fps=30,format=yuv420p','-af','apad','-ar','48000','-ac','2','-c:v','libx264','-preset','fast','-crf','18','-c:a','pcm_s16le',part)
  parts.append("file '"+part.name+"'")
 manifest=P(d)/'list.txt'
 manifest.write_text('\n'.join(parts))
 # Silent tracks have no finite integrated loudness. Preserve silence explicitly.
 analysis=sp.run(['ffmpeg','-nostdin','-f','concat','-i',manifest,'-vn','-af','volumedetect','-f','null','-'],capture_output=True,text=True,check=True)
 silent=any(tag in analysis.stderr for tag in ('max_volume: -91.0 dB','max_volume: -inf dB'))
 if silent: print('SILENT AUDIO: hold for sound review')
 audio_filter='anull' if silent else 'loudnorm=I=-16:TP=-1.5:LRA=9'
 run('-f','concat','-i',manifest,'-c:v','copy','-af',audio_filter,'-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',output)
 if abs(duration(output)-sum(r['seconds'] for r in scenes))>=2:raise ValueError('Timing drift. Hold for revision.')
 print('Draft only. Review from beginning to end before approval.')
