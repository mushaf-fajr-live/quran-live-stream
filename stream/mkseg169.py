import subprocess,os,time
# 16:9 (1920x1080) background segments, cut from 4K Commons sources.
# Every source/window below was checked frame by frame: no burned-in text, logos,
# timestamps, watermarks, buildings or people in the window used.
segs=[('/tmp/nat/athirapally.webm',2,40),   # Athirapally falls, wide (CC0)
      ('/tmp/nat/hills.webm',0,40),         # Mravaltskaro rainbow hills (CC BY 4.0)
      ('/tmp/nat/halfdome.webm',0,40),      # Half Dome at sunset (CC BY 4.0)
      ('/tmp/nat/crimea.webm',26,13.5),     # limestone cliffs and pines (CC BY 3.0)
      ('/tmp/nat/afterstorm.webm',8,14),    # coast and waves, Santa Barbara (CC BY 3.0)
      ('/tmp/nat/athirapally.webm',0,14.5), # Athirapally falls, close (CC0)
      ('/tmp/nat/belarus.webm',2,20),       # autumn forest aerial (CC BY 3.0)
      ('/tmp/nat/hills.webm',8,14),         # hills, second window (CC BY 4.0)
      ('/tmp/nat/halfdome.webm',3,11)]      # Half Dome, second window (CC BY 4.0)
def dur(p):
    try: return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]).strip())
    except Exception: return 0.0
os.makedirs('seg169',exist_ok=True)
t0=time.time()
for i,(f,ss,d) in enumerate(segs):
    out='seg169/b%d.mp4'%i
    if os.path.exists(out) and abs(dur(out)-d)<0.6: continue
    if os.path.exists(out): os.remove(out)
    if time.time()-t0>1500: print('budget at',i,flush=True); break
    cmd=['ffmpeg','-y','-v','error','-stream_loop','-1','-ss',str(ss),'-t',str(d),'-i',f,
         '-vf','scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,setsar=1',
         '-c:v','libx264','-preset','ultrafast','-b:v','3M','-pix_fmt','yuv420p','-g','60','-r','30',out]
    r=subprocess.run(cmd)
    print(i,'rc',r.returncode,'dur %.1f'%dur(out),'%.0fs'%(time.time()-t0),flush=True)
print('done',flush=True)
