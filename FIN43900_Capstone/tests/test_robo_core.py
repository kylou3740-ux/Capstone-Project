import unittest
import pandas as pd
from robo_advisor.robo_core import metrics,client_allocation,largest_stock_share
class RoboTests(unittest.TestCase):
 def setUp(self):
  idx=pd.date_range('1990-01-31',periods=48,freq='ME')
  self.r=pd.DataFrame({'stocks':[.01]*48,'bonds':[.002]*48,'cash':[.001]*48},index=idx)
 def test_metrics_known_constant(self):
  x=metrics(self.r,{'stocks':.6,'bonds':.4,'cash':0},100000)
  self.assertEqual(x['months'],48); self.assertAlmostEqual(x['cagr'],(.01*.6+.002*.4+1)**12-1)
 def test_weights_sum(self):
  s,b,c,_=client_allocation(30,15,10,True,.2,'Stay invested')
  self.assertAlmostEqual(s+b+c,1)
 def test_loss_grid(self):
  down=self.r.copy(); down.loc[:,'stocks']=-.03; down.loc[:,'bonds']=-.02; down.loc[:,'cash']=0
  self.assertIsNone(largest_stock_share(down,.01,0))
if __name__=='__main__': unittest.main()
