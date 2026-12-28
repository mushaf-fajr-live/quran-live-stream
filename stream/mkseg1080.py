import subprocess,sys,time
segs=[('/tmp/nat/athirapally.webm',2,40),('/tmp/nat/forestdyn.webm',40,40),('/tmp/nat/harbor.webm',30,40),
      ('/tmp/nat/belarus.webm',10,40),('/tmp/nat/halfdome.webm',0,40),('/tmp/nat/hills.webm',0,40),
      ('/tmp/nat/hofwald.webm',0,40),('/tmp/nat/athirapally.webm',0,14.5),('/tmp/nat/harbor.webm',200,11)]
a,b=int(sys.argv[1]),int(sys.argv[2])
for i in range(a,b):
    f,ss,d=segs[i]; out='seg1080/b%d.mp4'%i; t0=time.time()
    cmd=['ffmpeg','-y','-v','error','-stream_loop','-1','-ss',str(ss),'-t',str(d),'-i',f,
         '-vf','scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1',
         '-c:v','libx264','-preset','ultrafast','-b:v','3M','-pix_fmt','yuv420p','-g','60','-r','30',out]
    r=subprocess.run(cmd)
    print(i,'rc',r.returncode,'%.0fs'%(time.time()-t0),flush=True)
