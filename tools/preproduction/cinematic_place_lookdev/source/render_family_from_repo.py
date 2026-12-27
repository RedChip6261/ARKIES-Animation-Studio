"""Repository-portable launcher preserving exact recorded renderer bytes."""
import pathlib,sys,os,runpy
source=pathlib.Path(__file__).resolve().parent;preproduction=source.parents[1]
sys.path.insert(0,str(preproduction/'place_render_catalog/source'))
os.environ.setdefault('PLACE_METADATA',str(preproduction/'place_sheets/generated/metadata'))
runpy.run_path(str(source/'render_family.py'),run_name='__main__')
