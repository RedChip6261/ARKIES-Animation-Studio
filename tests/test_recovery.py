"""Reel selection tests with small, local stand-ins for encoded bytes."""
import tempfile, sys, copy
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from render_studio import identity, save, digest
from recover import missing
from proof import select

class Reel(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.data={'html':'main','job':{'start':0,'end':16,'fps':24},'chunk':4,'crf':15}
        self.base=self.create(self.data)
        self.source=self.create(dict(self.data,html='pickup'))
        self.file=self.source/'part_0000000.mp4'
        self.file.write_bytes(b'clip')
        self.meta=self.file.with_suffix('.json')
        save(self.meta,dict(sha256=digest(self.file),rows=[{'frame48':f} for f in [0,2,4,6]]))
        self.choice={'recipe':self.source.name,'receipt':digest(self.meta),'video':digest(self.file)}
    def tearDown(self):
        self.tmp.cleanup()
    def create(self,data):
        p=self.root/identity(data)
        p.mkdir();save(p/'recipe.json',data)
        return p
    def take(self,frames=range(0,8,2)):
        return select(self.base,self.data,self.choice,0,frames)
    def test_substitute_only_selected_pictures(self):
        self.assertEqual(self.take()[0],self.file)
        todo=missing({'picks':{'0':self.choice}},self.base,self.data,8)
        self.assertEqual(todo,[(4,range(8,16,2))])
    def test_wrong_offset(self):
        with self.assertRaises(ValueError):self.take(range(2,10,2))
    def test_broken_clip(self):
        self.file.write_bytes(b'cut')
        with self.assertRaises(ValueError):self.take()
    def test_modified_receipt(self):
        self.meta.write_text('{}')
        with self.assertRaises(ValueError):self.take()
    def test_mismatched_recipe(self):
        self.choice['recipe']=self.create(dict(self.data,html='pick',crf=18)).name
        with self.assertRaises(ValueError):self.take()
    def test_bad_key(self):
        self.choice['recipe']='..'
        with self.assertRaises(ValueError):self.take()
    def test_partial_chunk(self):
        with self.assertRaises(ValueError):missing({'picks':{}},self.base,self.data,5)
if __name__=='__main__':unittest.main()
