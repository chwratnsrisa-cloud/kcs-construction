import subprocess,json,re,sys
F=[('short_V.mp4','docs/video/aomt-short-vrt.mp4','Short VRT 9:16'),('short_D.mp4','docs/video/aomt-short-docn.mp4','Short DOCN 9:16'),
   ('short_A.mp4','docs/video/aomt-short-alab.mp4','Short ALAB 9:16'),('short_S.mp4','docs/video/aomt-short-asts.mp4','Short ASTS 9:16'),
   ('short_C.mp4','docs/video/aomt-short-crdo.mp4','Short CRDO 9:16'),('main_169.mp4','docs/video/aomt-article-main-169.mp4','คลิปเต็ม 16:9 (1920×1080)')]
if len(sys.argv)>1: F=[f for f in F if f[0] in sys.argv[1:]]
old=json.load(open('qc9.json'))['files'] if __import__('os').path.exists('qc9.json') else {}
for src,dst,lab in F:
  pr=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,sample_rate:format=duration','-of','json',src],capture_output=True,text=True).stdout)
  v=[s for s in pr['streams'] if s.get('width')][0];a=[s for s in pr['streams'] if s.get('sample_rate')][0];dur=float(pr['format']['duration'])
  e=subprocess.run(['ffmpeg','-i',src,'-vf','blackdetect=d=0.3','-af','ebur128=peak=true,silencedetect=n=-45dB:d=1','-f','null','-'],capture_output=True,text=True).stderr
  I=re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1];P=re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1]
  bl=len(re.findall('black_start',e));si=[(float(a_),float(b_)) for a_,b_ in zip(re.findall(r'silence_start: ([\d.]+)',e),re.findall(r'silence_end: ([\d.]+)',e))]
  sil=', '.join(f'{x:.1f}–{y:.1f}' for x,y in si) or 'ไม่มี'
  old[src]=dict(path=dst,label=lab,dur=dur,video=f"{v['codec_name']} {v['width']}×{v['height']} {v['r_frame_rate'].split('/')[0]}fps · {a['codec_name']} {a['sample_rate']}Hz",
     lufs=I,peak=P,black='ไม่มี' if bl==0 else f'{bl} ช่วง',silence=sil,status='Rendered + QC (เครื่องมือวัด)')
  print(lab,round(dur,1),I,P,bl,sil)
json.dump(dict(files=old,notes=[]),open('qc9.json','w'),ensure_ascii=False,indent=1)
