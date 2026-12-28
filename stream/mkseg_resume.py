import subprocess,os,time,sys
segs=[('/tmp/nat/athirapally.webm',2,40),('/tmp/nat/forestdyn.webm',40,40),('/tmp/nat/harbor.webm',30,40),
      ('/tmp/nat/belarus.webm',10,40),('/tmp/nat/halfdome.webm',0,40),('/tmp/nat/hills.webm',0,40),
      ('/tmp/nat/forestdyn.webm',120,40),('/tmp/nat/athirapally.webm',0,14.5),('/tmp/nat/harbor.webm',200,11)]
def dur(p):
    try: return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]).strip())
    except Exception: return 0.0
t0=time.time()
for i,(f,ss,d) in enumerate(segs):
    out='seg1080/b%d.mp4'%i
    if os.path.exists(out) and abs(dur(out)-d)<0.6:
        continue
    if os.path.exists(out): os.remove(out)
    if time.time()-t0>100: print('time budget reached at',i,flush=True); break
    cmd=['ffmpeg','-y','-v','error','-stream_loop','-1','-ss',str(ss),'-t',str(d),'-i',f,
         '-vf','scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1',
         '-c:v','libx264','-preset','ultrafast','-b:v','3M','-pix_fmt','yuv420p','-g','60','-r','30',out]
    r=subprocess.run(cmd)
    print(i,'rc',r.returncode,'dur %.1f'%dur(out),'%.0fs'%(time.time()-t0),flush=True)
print('done pass',flush=True)
