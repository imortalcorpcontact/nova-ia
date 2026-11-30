import unittest
import torch
from model.transformer import NovaTransformer
class TestModel(unittest.TestCase):
    def test_shapes_and_loss(self):
        m=NovaTransformer(vocab_size=256,block_size=16,n_layer=1,n_head=2,n_embd=16,dropout=0)
        x=torch.randint(0,256,(2,8)); logits,loss=m(x,x)
        self.assertEqual(logits.shape,(2,8,256)); self.assertTrue(torch.isfinite(loss))
if __name__=="__main__": unittest.main()
