import unittest, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
loader = unittest.TestLoader()
suite = loader.discover(".", pattern="test_*.py")
runner = unittest.TextTestRunner(verbosity=2)
result = runner.run(suite)
exit(0 if result.wasSuccessful() else 1)
