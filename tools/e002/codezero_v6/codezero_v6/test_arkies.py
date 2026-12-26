import tempfile,pathlib,sys,json
from arkies import compile_shots
from engine import run
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d); (p/'renderer.py').write_text('import pathlib,sys\np=pathlib.Path\np(sys.argv[2]).write_bytes(p(sys.argv[1]).read_bytes()+p("rig").read_bytes())');(p/'rig').write_text('rig');shots=[]
 for i in range(4):
  s=f's{i}';(p/s).write_text(s);shots.append(dict(id=s,argv=[sys.executable,'renderer.py',s,s+'.out'],inputs=[s],outputs=[s+'.out']))
 m=compile_shots(dict(shots=shots,common_inputs=['rig','renderer.py'],renderer_identity='test'))
 a=run(m,p);b=run(m,p);(p/'s1').write_text('changed');c=run(m,p);expected=[(p/f's{i}.out').read_bytes() for i in range(4)];e=run(m,p,cold=True);assert expected==[(p/f's{i}.out').read_bytes() for i in range(4)];assert [a['executed'],b['executed'],c['executed']]==[4,0,1];(p/'rig').write_text('new rig');f=run(m,p);assert f['executed']==4;print(json.dumps(dict(cold=a,warm=b,one_shot_change=c,full_rebuild=e,shared_rig_change=f,equivalence=True),indent=2))
