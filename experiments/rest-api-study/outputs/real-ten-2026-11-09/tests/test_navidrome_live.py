import sys,secrets
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from lab_support import *
with Lab('navidrome',46907) as l:
 volume=l.volume('data');music=l.volume('music')
 init=l.run('storage-init','python:3.13-alpine',volumes={volume:{'bind':'/data','mode':'rw'},music:{'bind':'/music','mode':'rw'}},command=['python','-c','import os;os.chmod("/data",0o777);os.chmod("/music",0o777)']);assert init.wait()['StatusCode']==0
 app=l.run('app','deluan/navidrome:0.64.2',env={'ND_DATAFOLDER':'/data','ND_MUSICFOLDER':'/music','ND_ENABLEINSIGHTSCOLLECTOR':'false','ND_SCANNER_SCHEDULE':'0'},volumes={volume:{'bind':'/data','mode':'rw'},music:{'bind':'/music','mode':'ro'}},port=4533)
 l.ready('/ping');pw=secrets.token_urlsafe(24);s,r=l.http('POST','/auth/createAdmin',{'username':'coverage','password':pw});assert s==200 and r['isAdmin'],(s,r);l.verified('create_administrator')
 def sub(method,params=None,**kw):return l.http('POST','/rest/'+method+'.view',data={'u':'coverage','p':pw,'v':'1.16.1','c':'coverage','f':'json'}|(params or {}),**kw)
 queries={'media':'select id,title,path from media_file order by id','playlist':'select id,name,owner_id,song_count from playlist order by id','playlist_tracks':'select id,playlist_id,media_file_id from playlist_tracks order by id','annotation':'select user_id,item_id,item_type,starred,play_count from annotation order by user_id,item_id,item_type'}
 def snap(label):return l.snapshot(label,l.sql(volume,'navidrome.db',queries))
 b=snap('scan_before');assert not b['media']
 code='import wave,math,struct,hashlib; p="/music/research-tone.wav"; w=wave.open(p,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(b"".join(struct.pack("<h",int(10000*math.sin(2*math.pi*440*i/8000))) for i in range(8000))); w.close();print(hashlib.sha256(open(p,"rb").read()).hexdigest())'
 fixture=l.run('audio-input','python:3.13-alpine',volumes={music:{'bind':'/music','mode':'rw'}},command=['python','-c',code]);assert fixture.wait()['StatusCode']==0;filehash=fixture.logs().decode().strip();l.record('synthetic_audio_input',waveform='440Hz sine, 1 second, PCM16 mono 8kHz',sha256=filehash)
 s,r=sub('startScan');assert s==200 and r['subsonic-response']['status']=='ok',(s,r)
 for _ in range(90):
  a=l.sql(volume,'navidrome.db',queries)
  if len(a['media'])==1:break
  time.sleep(1)
 assert len(a['media'])==1;a=l.snapshot('scan_after',a);song=a['media'][0]['id'];l.verified('scan_real_audio_into_database','scan_before','scan_after')
 s,r=sub('createPlaylist',{'name':'Research playlist','songId':song});assert s==200 and r['subsonic-response']['status']=='ok',(s,r);pid=r['subsonic-response']['playlist']['id'];a=snap('playlist_after');assert len(a['playlist'])==1 and a['playlist'][0]['song_count']==1 and a['playlist_tracks'][0]['media_file_id']==song;l.verified('create_playlist_with_track','scan_after','playlist_after')
 s,r=sub('star',{'id':song});assert s==200 and r['subsonic-response']['status']=='ok',(s,r);a=snap('star_after');assert any(x['item_id']==song and x['starred']==1 for x in a['annotation']);l.verified('star_song','playlist_after','star_after')
 s,r=sub('download',{'id':song},binary_response=True);assert s==200 and r['sha256']==filehash,(s,r);l.verified('download_exact_original_audio',binary_sha256=filehash,limit='original file delivery, not transcoding or audio device playback')
 b=snap('invalid_before');s,r=sub('updatePlaylist',{'playlistId':'missing-playlist','name':'Must fail'});assert s==200 and r['subsonic-response']['status']=='failed',(s,r);assert snap('invalid_after')==b;l.verified('nonexistent_playlist_rejected','invalid_before','invalid_after')
 lock=l.lock(volume,'navidrome.db')
 try:
  s,r=sub('createPlaylist',{'name':'Recovery playlist'});assert s==200 and r['subsonic-response']['status']=='failed',(s,r);assert snap('locked_after')==b
 finally:l.unlock(lock)
 l.verified('database_lock_business_failure','invalid_after','locked_after')
 s,r=sub('createPlaylist',{'name':'Recovery playlist'});assert s==200 and r['subsonic-response']['status']=='ok',(s,r);a=snap('recovery_after');assert sum(p['name']=='Recovery playlist' for p in a['playlist'])==1;l.verified('database_lock_recovery','locked_after','recovery_after')
 app.restart(timeout=15);l.ready('/ping');s,r=sub('getPlaylist',{'id':pid});assert s==200 and r['subsonic-response']['playlist']['songCount']==1,(s,r);assert snap('restart_after')==a;l.verified('restart_persistence','recovery_after','restart_after')
 l.success(__file__,database='SQLite WAL, original 15000ms busy timeout',business='music scan/playlist/track/star/download',protocol='Subsonic HTTP API; status field checked separately from HTTP status')
